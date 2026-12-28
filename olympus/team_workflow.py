"""Olympus team intake contracts. Native Kanban owns execution state, not this module.

All prepared cards start blocked. A valid document is not authenticated authority.
"""
import hashlib
import json
import subprocess


PROFILES = frozenset('olympus-' + name for name in (
    'zeus', 'hermes', 'apollo', 'athena', 'hestia', 'hephaestus', 'prometheus', 'aphrodite'))


def _text(value, limit=16000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or '\x00' in value:
        raise ValueError('A bounded nonempty text value is required')
    value.encode('utf-8')
    return value


def prepare_intake(event):
    """Capture only explicitly enrolled new requests; event identity survives replay."""
    fields = {'destination','event_id','origin','selected_profile','request','context','references'}
    if not isinstance(event, dict) or set(event) != fields or event['destination'] != 'olympus':
        raise ValueError('Explicit new Olympus intake required; never re-intake work items')
    for key in ('event_id','origin','request'):
        _text(event[key])
    if event['selected_profile'] not in PROFILES | {'default'}:
        raise ValueError('Unknown selected profile')
    for key in ('context','references'):
        if not isinstance(event[key], list) or len(event[key]) > 64:
            raise ValueError('Bounded context and reference lists required')
        for item in event[key]:
            _text(item)
    digest = hashlib.sha256((event['origin']+'\0'+event['event_id']).encode()).hexdigest()
    initiative = 'oly-' + digest[:24]
    body = {'schema':'olympus-team/1', 'initiative_id':initiative,
            'stage':'admission', 'intake':json.loads(json.dumps(event)),
            'instruction':'Zeus: assess admission only. No specialist execution. Use docs/team/RUNBOOKS.md.'}
    return {'title':'Olympus admission '+initiative, 'assignee':'olympus-zeus',
            'initial_status':'blocked', 'parents':[], 'body':body,
            'idempotency_key':'olympus-team:'+digest+':admission'}


def prepare_handoff(task):
    """Explicit completed-admission-to-Hermes trigger, not auxiliary decomposition.

    Caller must read task from the authenticated Olympus native board. JSON alone
    is not evidence of Zeus identity or user authority. No dispatch is performed.
    """
    if (task.get('assignee') != 'olympus-zeus' or task.get('status') != 'done'):
        raise ValueError('A completed Zeus admission card is required')
    body, brief = json.loads(task['body']), json.loads(task['result'])
    if body.get('schema') != 'olympus-team/1' or body.get('stage') != 'admission':
        raise ValueError('Only an admission may trigger orchestration')
    intake = prepare_intake(body['intake'])
    if body != intake['body']:
        raise ValueError('Admission intake differs from its original envelope')
    fields = {'status','purpose','outcome','scope','out_of_scope','facts','assumptions',
              'questions','constraints','authority','reasons','deliverable','acceptance',
              'continuity','delivery_mode','destination','project_creation_reason'}
    if not isinstance(brief, dict) or set(brief) != fields or brief['status'] != 'admitted':
        raise ValueError('An explicit complete admitted brief is required')
    for key in ('purpose','outcome','authority','deliverable','continuity','destination'):
        _text(brief[key])
    for key in ('scope','out_of_scope','facts','assumptions','questions','constraints','reasons','acceptance'):
        if not isinstance(brief[key], list) or len(brief[key]) > 64:
            raise ValueError('Invalid admission list')
        for value in brief[key]:
            _text(value)
    if not brief['scope'] or not brief['acceptance'] or not brief['reasons'] or brief['questions']:
        raise ValueError('Unsettled admission or missing criteria')
    if brief['delivery_mode'] not in {'direct_response','file_in_olympus','existing_project','new_project'}:
        raise ValueError('Unsupported delivery mode')
    if brief['delivery_mode'] == 'new_project':
        _text(brief['project_creation_reason'])
    elif brief['project_creation_reason'] is not None:
        raise ValueError('Unexpected project creation reason')
    return {'title':'Olympus collaboration plan '+body['initiative_id'],
            'assignee':'olympus-hermes','initial_status':'blocked',
            'parents':[_text(task['id'],128)],
            'body':{'schema':'olympus-team/1','initiative_id':body['initiative_id'],
                    'stage':'orchestration','intake':body['intake'],'admission':brief,
                    'admission_card':task['id'],
                    'instruction':'Hermes: construct the smallest sufficient work graph; do not execute specialist work.'},
            'idempotency_key':intake['idempotency_key'].removesuffix(':admission')+':orchestration'}


class NativeTeam:
    """Supported CLI only, fixed Olympus board, no workers/DB access/retries.

    This is an operator interface, not an authenticated service. Do not expose it
    to untrusted callers. Native board permissions still control other clients.
    """

    def __init__(self, *, runner=subprocess.run):
        self.runner = runner

    def _call(self, verb, *args, body=None):
        argv = ['/opt/hermes/bin/hermes','kanban','--board','olympus',verb,'--json',*args]
        result = self.runner(argv,input=body,capture_output=True,text=True,timeout=30,check=False)
        if result.returncode != 0:
            raise RuntimeError('Native Olympus operation failed; no automatic retry')
        return json.loads(result.stdout)

    def show(self, task_id):
        _text(task_id,128)
        if not task_id.startswith('t_') or not all(c.isalnum() or c=='_' for c in task_id):
            raise ValueError('Native task ID required')
        result = self._call('show',task_id)
        if result['task']['id'] != task_id:
            raise RuntimeError('Native readback identity differs')
        return result

    def handoff(self, admission_card):
        return self.post(prepare_handoff(self.show(admission_card)['task']))

    def complete_from_receipt(self, task_id, evidence):
        """Persist this operator's genuine native turn; never force a live claim.

        Evidence comes from NativeInvoker, not from user-supplied JSON. This is
        not an authentication endpoint for arbitrary receipt assertions.
        """
        from .team_runtime import _profile_json
        profile=evidence.get('profile')
        from .delegation import DOMAINS, card, validate_output
        if profile not in PROFILES:
            raise ValueError('Unknown profile')
        value=_profile_json(evidence,profile)
        current=self.show(task_id)
        task=current['task']
        body=json.loads(task['body'])
        expected='admission' if profile=='olympus-zeus' else 'orchestration'
        if profile in DOMAINS:
            expected='contribution:'+profile
            if body.get('stage') != expected:
                raise ValueError('Wrong specialist stage')
            plan=self.show(body['planning_card'])['task']
            authorized=card(plan,profile)
            if (body!=authorized['body'] or current['parents']!=authorized['parents']
                    or current['runs']):
                raise ValueError('Unverified specialist assignment')
            validate_output(value)
        if (task['assignee']!=profile or body.get('schema')!='olympus-team/1'
                or body.get('stage')!=expected):
            raise ValueError('Native card and profile evidence differ')
        if task['status']=='done':
            if json.loads(task['result'])!=value:
                raise ValueError('Completed card conflicts with retained receipt')
            return task
        if task['status']!='blocked':
            raise ValueError('Only an unclaimed blocked operator card may receive a result')
        metadata={'profile':profile,'session_id':_text(evidence['session_id'],128),
                  'admission_id':_text(evidence['admission_id'],128),
                  'response_sha256':hashlib.sha256(evidence['receipt']['result']['final_response'].encode()).hexdigest()}
        result=self.runner(['/opt/hermes/bin/hermes','kanban','--board','olympus','complete',task_id,
                            '--result',json.dumps(value,ensure_ascii=False),
                            '--summary','Genuine native profile turn; session and admission receipt retained.',
                            '--metadata',json.dumps(metadata)],
                           capture_output=True,text=True,timeout=30,check=False)
        if result.returncode:
            raise RuntimeError('Native result import failed; reconcile without retry')
        readback=self.show(task_id)['task']
        if readback['status']!='done' or json.loads(readback['result'])!=value:
            raise RuntimeError('Native result readback differs; no retry')
        return readback

    def post(self, plan):
        stage = plan['body'].get('stage')
        if stage == 'admission':
            expected = prepare_intake(plan['body']['intake'])
        elif stage == 'orchestration':
            expected = prepare_handoff(self.show(plan['body']['admission_card'])['task'])
        elif isinstance(stage,str) and stage.startswith('contribution:'):
            from .delegation import card
            parent=self.show(plan['body']['planning_card'])['task']
            expected=card(parent,plan['assignee'])
        else:
            raise ValueError('Unsupported native posting stage')
        if plan != expected:
            raise ValueError('Prepared card changed or is not an authorized stage')
        serialized = json.dumps(plan['body'],ensure_ascii=False,allow_nan=False)
        if len(serialized.encode()) > 64000:
            raise ValueError('Native context envelope exceeds 64KB')
        # Include archived records: native idempotency keys alone exclude them.
        for task in self._call('list','--archived'):
            try:
                body = json.loads(task.get('body') or '')
            except (ValueError,TypeError):
                continue
            if (isinstance(body,dict) and body.get('schema')=='olympus-team/1'
                    and body.get('initiative_id')==plan['body']['initiative_id']
                    and body.get('stage')==stage):
                if body != plan['body'] or task['assignee'] != plan['assignee']:
                    raise ValueError('Retransmission conflicts with original context')
                return self.show(task['id'])['task']
        args = ['--body-file','-','--assignee',plan['assignee'],
                '--initial-status','blocked','--workspace','scratch',
                '--max-runtime','120','--max-retries','1',
                '--completion-contract','local-only',
                '--idempotency-key',plan['idempotency_key']]
        for parent in plan['parents']:
            args += ['--parent',parent]
        created = self._call('create',*args,'--',plan['title'],body=serialized)
        readback = self.show(created['id'])
        task = readback['task']
        if (json.loads(task['body']) != plan['body'] or task['assignee'] != plan['assignee']
                or task['status'] != 'blocked' or readback['runs']
                or set(readback['parents']) != set(plan['parents'])
                or task['max_retries'] != 1 or task['max_runtime_seconds'] != 120
                or task['model_override'] is not None or task['provider_override'] is not None):
            raise RuntimeError('Native card verification failed; reconcile before retry')
        return task


def promotion_due(records, *, capability, version, god, today, window_days=30):
    """Evaluate reviewed distinct uses only; never installs, publishes or writes memory."""
    from datetime import date
    if god not in PROFILES or type(window_days) is not int or not 1 <= window_days <= 365:
        raise ValueError('Invalid promotion owner or frequency window')
    end = date.fromisoformat(today)
    uses = set()
    for record in records:
        if (record.get('capability_id') != capability or record.get('version') != version
                or record.get('god') != god or record.get('succeeded') is not True
                or record.get('parent_reviewed') is not True):
            continue
        age = (end-date.fromisoformat(record['date'])).days
        if 0 <= age < window_days:
            # Stable use IDs identify real reviewed uses, not retries/mentions.
            uses.add((_text(record['initiative_id'],128),_text(record['use_id'],128)))
    return len(uses) >= 3


def main():
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser(description='Olympus operator intake; creates blocked cards only')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--intake-file',type=Path)
    group.add_argument('--handoff',metavar='COMPLETED_ZEUS_CARD')
    parser.add_argument('--post',action='store_true',help='Post and read back on Olympus board; never dispatch')
    args = parser.parse_args()
    native = NativeTeam()
    plan = (prepare_intake(json.loads(args.intake_file.read_text())) if args.intake_file
            else prepare_handoff(native.show(args.handoff)['task']))
    result = native.post(plan) if args.post else plan
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
