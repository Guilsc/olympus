import asyncio
import json
import unittest
from olympus.delegation import DOMAINS, HERMES, ZEUS, roster, validate_output
from olympus.team_runtime import admit_and_plan
from olympus.team_workflow import NativeTeam, prepare_handoff

LEAD = 'olympus-apollo'
PEER = 'olympus-athena'


def plan(*members):
    return dict(lead=LEAD, domains={p: dict(reason='reviewed ' + p,
                assignment='work ' + p if p in members else None) for p in DOMAINS})


class TeamTests(unittest.TestCase):
    def test_refuse_governors_and_empty(self):
        for lead in (HERMES, ZEUS, 'unknown'):
            with self.assertRaises(ValueError):
                roster(dict(plan(LEAD), lead=lead))
        with self.assertRaises(ValueError):
            roster(plan())

    def test_all_domains(self):
        data = plan(LEAD)
        del data['domains'][PEER]
        with self.assertRaises(ValueError):
            roster(data)
        self.assertEqual(set(roster(plan(*DOMAINS))), DOMAINS)
        with self.assertRaises(ValueError):
            validate_output(dict(output='', checks='ok', limitations='none'))

    def simulate(self, members, duplicate=False, mode='direct_response'):
        from test_team_workflow import TeamWorkflowTests
        admitted, brief = TeamWorkflowTests().admission()
        brief.update(delivery_mode=mode, destination='originating chat')
        event = json.loads(admitted['body'])['intake']
        calls = []
        store = {}

        class Board:
            def post(self, spec):
                ident = 't_' + str(len(store))
                task = dict(id=ident, status='blocked', assignee=spec['assignee'],
                            body=json.dumps(spec['body']))
                store[ident] = task
                return task

            def handoff(self, ident):
                return self.post(prepare_handoff(store[ident]))

            def complete_from_receipt(self, ident, evidence):
                task = store[ident]
                assert task['assignee'] == evidence['profile']
                task.update(status='done', result=evidence['receipt']['result']['final_response'])
                return task

        class Invoker:
            async def invoke(self, profile, stage, prompt, **kwargs):
                calls.append(profile)
                if profile == ZEUS:
                    value = brief
                elif profile == HERMES:
                    value = plan(*members)
                else:
                    if profile == LEAD and PEER in members:
                        assert 'result from ' + PEER in prompt
                    value = dict(output='result from ' + profile, checks='ok', limitations='none')
                return dict(profile=profile, session_id='same' if duplicate else profile,
                            admission_id=stage, receipt=dict(status='terminal', result=dict(
                            completed=True, api_calls=1, final_response=json.dumps(value))))

        result = asyncio.run(admit_and_plan(event, None, native=Board(), invoker=Invoker(), delegate=True))
        self.assertEqual(calls, [ZEUS, HERMES] + members)
        self.assertEqual(result['preview'], 'result from ' + LEAD)
        self.assertEqual(result['status'], 'awaiting_user_approval')
        self.assertFalse(result['finalized'])
        self.assertEqual(set(result['specialist_cards']), set(members))

    def test_single(self):
        self.simulate([LEAD])

    def test_minor_contribution(self):
        self.simulate([PEER, LEAD])

    def test_file_preview(self):
        self.simulate([PEER, LEAD], mode='file_in_olympus')

    def test_reused_receipt(self):
        with self.assertRaisesRegex(ValueError, 'cannot cover'):
            self.simulate([LEAD], True)

    def test_cost_refusal_before_any_new_card(self):
        from test_team_workflow import TeamWorkflowTests
        from olympus.team_runtime import NativeInvoker
        from pathlib import Path
        from unittest.mock import Mock
        admitted, _ = TeamWorkflowTests().admission()
        event = json.loads(admitted['body'])['intake']
        board = Mock()
        guard = Mock(side_effect=PermissionError('quota'))
        invoker = NativeInvoker(Path('.'), cost_check=guard)
        with self.assertRaisesRegex(PermissionError, 'quota'):
            asyncio.run(admit_and_plan(event, None, native=board, invoker=invoker, delegate=True))
        board.post.assert_not_called()
        guard.assert_called_once_with(ZEUS)

    def test_429_is_not_delivery(self):
        from olympus.team_runtime import _profile_json, QuotaWait
        evidence = dict(profile=ZEUS, receipt=dict(status='terminal', result=dict(
            failed=True, api_calls=0, error='quota exhausted (429); retry after 3374s.')))
        with self.assertRaises(QuotaWait) as wait:
            _profile_json(evidence, ZEUS)
        self.assertEqual(wait.exception.seconds, 3374)
        evidence['receipt']['result']['api_calls'] = 1
        with self.assertRaises(RuntimeError):
            _profile_json(evidence, ZEUS)
