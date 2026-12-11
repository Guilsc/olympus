"""Olympus native runtime requests. No replacement provider or model routing."""
from .team_workflow import PROFILES, _text
import asyncio
from contextlib import asynccontextmanager
import hashlib
import json
import os
from pathlib import Path
import time


def session_request(profile, request_id, *, seconds=45):
    if profile not in PROFILES or type(seconds) is not int or not 1 <= seconds <= 120:
        raise ValueError('A canonical Olympus profile and bounded budget are required')
    _text(request_id,128)
    return {'request_id':request_id,'source':'tool',
            'cwd':'/opt/workspace/olympus','cwd_explicit':True,
            'title':'Olympus runtime '+request_id,
            'toolsets':[],'max_turns':1,'run_budget':seconds}


def included_usage_allowed(payload):
    """Current official Codex allowance only; never infer that credit/payg usage is free."""
    limit,credits=payload.get('rate_limit') or {},payload.get('credits') or {}
    spend=payload.get('spend_control') or {}
    return (limit.get('allowed') is True and limit.get('limit_reached') is False
            and credits.get('has_credits') is False and credits.get('unlimited') is False
            and spend.get('reached') is False)


def verify_current_route(profile):
    """Non-generating native account read; fail closed without changing credentials.

    This certifies only this finite, explicitly titled, tool-free turn. It does
    not certify arbitrary auxiliary calls or authorize helpers/paid fallbacks.
    """
    if profile not in PROFILES:
        raise ValueError('Unknown Olympus profile')
    from agent.runtime_scope import bind_profile_scope
    from agent.codex_headers import is_official_codex_base_url
    from agent.account_usage import _codex_backend_urls, _codex_headers
    from agent.usage_pricing import resolve_billing_route
    from hermes_cli.auth_codex import resolve_codex_runtime_credentials
    from ruamel.yaml import YAML
    import httpx
    from datetime import datetime, timezone
    home=Path('/rescue/profiles')/profile
    config=YAML(typ='safe').load((home/'config.yaml').read_text())
    model=config['model']
    if (model.get('provider')!='openai-codex' or config.get('fallback_providers')
            or config.get('fallback_model') or config.get('auxiliary',{}).get('free_only') is not True):
        raise PermissionError('Existing route does not meet the bounded included-usage policy')
    with bind_profile_scope(home,hydrate_secrets=False):
        credentials=resolve_codex_runtime_credentials(read_only=True,refresh_if_expiring=False)
        base=credentials.get('base_url','')
        if not is_official_codex_base_url(base):
            raise PermissionError('Official included Codex origin not verified')
        route=resolve_billing_route(model['default'],model['provider'],base)
        if route.billing_mode!='subscription_included':
            raise PermissionError('Included billing route not verified')
        with httpx.Client(timeout=10,follow_redirects=False) as client:
            response=client.get(_codex_backend_urls(base)[0],headers=_codex_headers(credentials['api_key'],None))
            if response.status_code!=200 or not included_usage_allowed(response.json()):
                raise PermissionError('Included quota unavailable or credit/spend eligibility uncertain')
    return {'profile':profile,'requested_provider':model['provider'],'requested_model':model['default'],
            'billing_mode':route.billing_mode,'included_quota_usable':True,
            'main_fallbacks_empty':True,'auxiliary_free_only':True,
            'scope':'finite explicitly titled tool-free turn; not global auxiliary certification',
            'checked_at':datetime.now(timezone.utc).isoformat()}


def execution_cards(planning_task):
    """First runtime lane: one bounded text contribution, native lifecycle only.

    Broader tool-bearing or parallel graphs are refused, not implicitly granted.
    The caller must read this completed plan from the authenticated Olympus board.
    """
    if planning_task.get('assignee')!='olympus-hermes' or planning_task.get('status')!='done':
        raise ValueError('A completed genuine Hermes planning card is required')
    body=json.loads(planning_task['body'])
    plan=json.loads(planning_task['result'])
    specialists=PROFILES-{'olympus-zeus','olympus-hermes'}
    if (body.get('schema')!='olympus-team/1' or body.get('stage')!='orchestration'
            or body.get('admission',{}).get('status')!='admitted'
            or set(plan)!={'outcome_owner','rationale','tasks'}
            or plan['outcome_owner'] not in specialists or len(plan['tasks'])!=1):
        raise ValueError('This runtime lane requires admitted single-specialist text scope')
    task=plan['tasks'][0]
    fields={'key','assignee','realm','goal','inputs','acceptance','reviewer','dependencies'}
    if (set(task)!=fields or task['assignee']!=plan['outcome_owner']
            or task['assignee'] not in specialists or task['reviewer']!='olympus-hermes'
            or task['dependencies']!=[] or not isinstance(task['acceptance'],list)
            or not task['acceptance']):
        raise ValueError('Invalid bounded realm assignment')
    for key in ('key','realm','goal'):
        _text(task[key])
    card_body={'schema':'olympus-team/1','stage':'execution','initiative_id':body['initiative_id'],
               'intake':body['intake'],'admission':body['admission'],'assignment':task,
               'planning_card':planning_task['id'],'allowed_capabilities':['native_kanban_lifecycle'],
               'instruction':('Perform only your assigned bounded text contribution, preserving realm ownership. '
                   'No external tools, research, files, helpers, publication or transactions. '
                   'Record the actual deliverable and your realm acceptance in a JSON handoff summary. '
                   'Then call kanban_request_review on this exact card, reviewer olympus-hermes, '
                   'with summary containing the deliverable, acceptance checks and limitations. '
                   'Do not mark done yourself; Hermes reviews coordination/evidence, not specialist ownership. '
                   'If lifecycle tools are unavailable, return BLOCKED without claiming a transition. '
                   'No retry/fallback. This is live acceptance of the assigned profile, not an operator-written result.')}
    key=hashlib.sha256((body['initiative_id']+'\0'+task['key']).encode()).hexdigest()
    return [{'title':'Olympus contribution '+task['key'],'assignee':task['assignee'],
             'parents':[planning_task['id']],'initial_status':'blocked',
             'body':card_body,'idempotency_key':'olympus-runtime:'+key}]


async def admit_and_plan(event,journal_dir,*,native=None,invoker=None):
    """Explicit operator/chat bridge, not a global interceptor or dispatcher.

    Only genuine native receipts are persisted. Unsettled admissions stop here;
    this first execution lane accepts direct-response, single-specialist text.
    Execution remains separately blocked: no automatic board-wide dispatch.
    """
    from .team_workflow import NativeTeam,prepare_intake,prepare_handoff
    native=native if native is not None else NativeTeam()
    invoker=invoker if invoker is not None else NativeInvoker(journal_dir)
    spec=prepare_intake(event)
    admission=await asyncio.to_thread(native.post,spec)
    if admission['status']!='blocked':
        return {'status':'existing_admission_requires_reconciliation',
                'admission_card':admission['id'],'execution_enabled':False}
    fields=json.loads((Path(__file__).parents[1]/'docs/team/templates.json').read_text())['admission']
    prompt=('You are the existing Olympus Zeus governor. Assess admission only; do not execute '
            'or select a specialist. Return exactly one JSON brief using these fields: '+json.dumps(fields)+
            '. Do not invent authority or answers. This runtime lane supports bounded text only; '
            'other outcomes may be admitted but will not execute here. INPUT_JSON:\n'+
            json.dumps({'intake':event},ensure_ascii=False))
    evidence=await invoker.invoke('olympus-zeus',spec['body']['initiative_id']+':admission',prompt)
    brief=_profile_json(evidence,'olympus-zeus')
    if brief.get('status')!='admitted':
        return {'status':brief.get('status'),'admission_card':admission['id'],
                'brief':brief,'execution_enabled':False}
    candidate=dict(admission,status='done',result=json.dumps(brief))
    prepare_handoff(candidate)  # Validate the entire brief before any state change.
    await asyncio.to_thread(native.complete_from_receipt,admission['id'],evidence)
    if brief['delivery_mode']!='direct_response':
        return {'status':'delivery_requires_operator','admission_card':admission['id'],
                'brief':brief,'execution_enabled':False}
    planning=await asyncio.to_thread(native.handoff,admission['id'])
    prompt=('You are the existing Olympus Hermes orchestrator, not default Hermes. Plan only; '
            'do not produce the specialist deliverable. Return JSON with exactly outcome_owner '
            '(a canonical specialist profile), rationale, tasks. Select the smallest sufficient team. '
            'This lane permits exactly one bounded text contribution, no external tools, helpers, '
            'files, publication or transactions beyond native task lifecycle. Each task has exactly '
            'key, assignee, realm, goal, inputs, acceptance (nonempty list), reviewer '
            '(olympus-hermes for coordination/evidence, not realm ownership), dependencies (empty list). '
            'Preserve all original facts and constraints. If this scope is unsuitable, return '
            'a blocked decision instead of broadening it. INPUT_JSON:\n'+
            json.dumps({'intake':event,'admission':brief},ensure_ascii=False))
    evidence=await invoker.invoke('olympus-hermes',spec['body']['initiative_id']+':planning',prompt)
    collaboration=_profile_json(evidence,'olympus-hermes')
    execution=execution_cards(dict(planning,status='done',result=json.dumps(collaboration)))[0]
    await asyncio.to_thread(native.complete_from_receipt,planning['id'],evidence)
    return {'status':'planned_execution_blocked','admission_card':admission['id'],
            'planning_card':planning['id'],'execution_spec':execution,'execution_enabled':False}


def _profile_json(evidence,profile):
    result=evidence.get('receipt',{}).get('result') or {}
    if (evidence.get('profile')!=profile or evidence['receipt'].get('status')!='terminal'
            or result.get('completed') is not True or result.get('failed')
            or result.get('api_calls')!=1):
        raise RuntimeError('Successful single-call native profile evidence required; no retry')
    value=json.loads(result['final_response'])
    if not isinstance(value,dict):
        raise ValueError('Native profile must return a JSON object')
    return value


@asynccontextmanager
async def native_connection(profile):
    """Existing authenticated native owner only; never start/recreate a gateway."""
    if profile not in PROFILES:
        raise ValueError('Unknown Olympus profile')
    from agent.runtime_scope import bind_profile_scope
    from hermes_cli.gateway_runtime import discover_gateway_endpoint
    from hermes_cli.gateway_client import connect_gateway
    home=Path('/rescue/profiles')/profile
    with bind_profile_scope(home,hydrate_secrets=False):
        discovery=await asyncio.to_thread(discover_gateway_endpoint,home)
        if discovery.state!='ready':
            raise RuntimeError('Existing native profile owner is not ready; no autostart')
        async with connect_gateway(endpoint=discovery.endpoint) as client:
            yield client


class NativeInvoker:
    """One finite, tool-free profile turn per stage; durable at-most-once journal.

    The native owner authenticates profile/session execution. This operator API
    does not accept models, credentials, extra tools or an arbitrary home path.
    Every new turn performs a read-only included-usage preflight before creation.
    """

    def __init__(self,journal_dir,*,connector=native_connection,cost_check=verify_current_route):
        self.journal_dir=Path(journal_dir)
        self.connector=connector
        self.cost_check=cost_check

    def _save(self,path,record):
        temporary=path.with_suffix('.pending')
        with temporary.open('w',encoding='utf-8') as output:
            json.dump(record,output,ensure_ascii=False,allow_nan=False)
            output.flush()
            os.fsync(output.fileno())
        temporary.chmod(0o600)
        os.replace(temporary,path)

    async def invoke(self,profile,stage,text,*,seconds=45,cancel_after=None):
        request=session_request(profile,stage,seconds=seconds)
        _text(text,64000)
        if cancel_after is not None and not 0 <= cancel_after < seconds:
            raise ValueError('Cancellation test must be inside the run budget')
        fingerprint=hashlib.sha256((profile+'\0'+text).encode()).hexdigest()
        filename=hashlib.sha256(stage.encode()).hexdigest()+'.json'
        self.journal_dir.mkdir(mode=0o700,parents=True,exist_ok=True)
        path=self.journal_dir/filename
        record={'stage':stage,'profile':profile,'fingerprint':fingerprint,'state':'reserved'}
        try:
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        except FileExistsError:
            previous=json.loads(path.read_text())
            if previous.get('fingerprint')!=fingerprint:
                raise ValueError('Stage replay conflicts with original scope')
            if previous.get('state')=='terminal':
                return previous['evidence']
            raise RuntimeError('Stage already attempted; reconcile retained native receipt, no automatic retry')
        with os.fdopen(fd,'w') as output:
            json.dump(record,output)
            output.flush()
            os.fsync(output.fileno())
        started=time.monotonic()
        deadline=asyncio.get_running_loop().time()+seconds
        session=admission=None
        record['phase']='cost_preflight'
        self._save(path,record)
        try:
            # Bound setup and every RPC, not merely time between receipt polls.
            async with asyncio.timeout_at(deadline):
                cost=await asyncio.to_thread(self.cost_check,profile)
                record['phase']='connect'
                self._save(path,record)
                async with self.connector(profile) as client:
                    try:
                        record['phase']='create_pending'
                        self._save(path,record)
                        snapshot=await client.rpc('session.create',**request)
                        session=snapshot['stored_session_id']
                        record.update(state='created',session_id=session,phase='submit_pending')
                        self._save(path,record)
                        receipt=await client.rpc('prompt.submit',session_id=session,
                                                 submission_id=stage,text=text,finite=True)
                        admission=receipt['admission_id']
                        record.update(state='submitted',admission_id=admission,phase='receipt')
                        self._save(path,record)
                        cancelled=False
                        while receipt.get('status') not in {'terminal','unknown'}:
                            if not cancelled and cancel_after is not None and time.monotonic()-started>=cancel_after:
                                await client.rpc('prompt.cancel',session_id=session,admission_id=admission)
                                cancelled=True
                            await asyncio.sleep(.2)
                            receipt=await client.rpc('prompt.receipt',session_id=session,
                                                     admission_id=admission,include_result=True)
                        if receipt.get('status')!='terminal':
                            raise RuntimeError('Native outcome unknown; no retry')
                        if 'result' not in receipt:
                            receipt=await client.rpc('prompt.receipt',session_id=session,
                                                     admission_id=admission,include_result=True)
                        evidence={'profile':profile,'session_id':session,'admission_id':admission,
                                  'receipt':receipt,'cancel_requested':cancelled,
                                  'elapsed_seconds':round(time.monotonic()-started,3),
                                  'toolset_limit':[],'native_run_budget_seconds':seconds,'cost_preflight':cost}
                        record.update(state='terminal',evidence=evidence,phase='settled')
                        self._save(path,record)
                        return evidence
                    except BaseException:
                        if session:
                            # Cancellation has its own finite cleanup allowance; never resubmit.
                            try:
                                async with asyncio.timeout(20):
                                    if admission is None and record['phase']=='submit_pending':
                                        latest=await client.rpc('prompt.receipt',session_id=session)
                                        admission=latest.get('admission_id')
                                        record['admission_id']=admission
                                    if admission:
                                        await client.rpc('prompt.cancel',session_id=session,admission_id=admission)
                                        while True:
                                            settled=await client.rpc('prompt.receipt',session_id=session,
                                                                     admission_id=admission,include_result=True)
                                            record['cleanup_receipt']=settled
                                            self._save(path,record)
                                            if settled.get('status')=='terminal':
                                                break
                                            if settled.get('status')=='unknown':
                                                raise RuntimeError('Cancellation outcome unknown')
                                            await asyncio.sleep(.2)
                                    else:
                                        record['cleanup_unverified']=True
                            except BaseException:
                                record['cleanup_unverified']=True
                        raise
        except BaseException as exc:
            record.update(state='failed',error_type=type(exc).__name__,
                          elapsed_seconds=round(time.monotonic()-started,3))
            # Logical settlement is not proof of physical worker/process cleanup.
            record['physical_cleanup_verified']=False
            self._save(path,record)
            raise


def main():
    import argparse
    parser=argparse.ArgumentParser(description='Explicit Olympus native admission/planning; no dispatcher activation')
    parser.add_argument('--intake-file',type=Path,required=True)
    parser.add_argument('--invoke',action='store_true',help='Authorize the bounded native profile turns for this intake')
    args=parser.parse_args()
    if not args.invoke:
        parser.error('Native profile calls require explicit --invoke authorization')
    event=json.loads(args.intake_file.read_text())
    journal=Path('/rescue/profiles/olympus-hermes/plugin-data/olympus-team-runtime/turns')
    result=asyncio.run(admit_and_plan(event,journal))
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
