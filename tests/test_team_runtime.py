import unittest
import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
import tempfile


class RuntimeTests(unittest.TestCase):
    def test_native_request_keeps_profile_route_and_removes_helper_authority(self):
        from olympus.team_runtime import session_request, included_usage_allowed
        request = session_request('olympus-zeus','run-1',seconds=45)
        self.assertEqual(request['toolsets'],[])
        self.assertEqual(request['run_budget'],45)
        self.assertEqual(request['max_turns'],1)
        self.assertIn('title',request)
        for key in ('model','provider','base_url','api_key','ignore_rules','ignore_user_config','yolo'):
            self.assertNotIn(key,request)
        with self.assertRaises(ValueError):
            session_request('default','run-1')
        with self.assertRaises(ValueError):
            session_request('olympus-zeus','run-1',seconds=999)
        account={'rate_limit':{'allowed':True,'limit_reached':False},
                 'credits':{'has_credits':False,'unlimited':False},
                 'spend_control':{'reached':False}}
        self.assertTrue(included_usage_allowed(account))
        account['credits']['has_credits']=True
        self.assertFalse(included_usage_allowed(account))


    def test_native_invocation_is_finite_and_replay_does_not_submit_again(self):
        from olympus.team_runtime import NativeInvoker
        calls=[]
        class Client:
            async def rpc(self,method,**kwargs):
                calls.append((method,kwargs))
                if method=='session.create':
                    return {'stored_session_id':'session-1','info':{'model':'existing-route'}}
                if method=='prompt.submit':
                    return {'admission_id':'admission-1','status':'started'}
                if method=='prompt.receipt':
                    return {'status':'terminal','admission_id':'admission-1',
                            'result':{'completed':True,'final_response':'genuine result',
                                      'api_calls':1},'usage':{'total_tokens':20}}
                raise AssertionError(method)
        @asynccontextmanager
        async def connect(profile):
            yield Client()
        with tempfile.TemporaryDirectory() as temporary:
            runner=NativeInvoker(Path(temporary),connector=connect,cost_check=lambda profile:{'test_only':True})
            first=asyncio.run(runner.invoke('olympus-zeus','stage-1','bounded scope'))
            second=asyncio.run(runner.invoke('olympus-zeus','stage-1','bounded scope'))
            self.assertEqual(first,second)
            self.assertEqual(sum(m=='prompt.submit' for m,_ in calls),1)
            submit=next(p for m,p in calls if m=='prompt.submit')
            self.assertTrue(submit['finite'])
            self.assertNotIn('unattended',submit)
            create=next(p for m,p in calls if m=='session.create')
            self.assertNotIn('single_attempt',create)
            with self.assertRaises(ValueError):
                asyncio.run(runner.invoke('olympus-zeus','stage-1','bounded scope',single_attempt=True))
            asyncio.run(runner.invoke('olympus-zeus','file-stage','bounded scope',single_attempt=True))
            create=[p for m,p in calls if m=='session.create'][-1]
            self.assertIs(create['single_attempt'],True)
            with self.assertRaises(ValueError):
                asyncio.run(runner.invoke('olympus-zeus','stage-1','different scope'))


    def test_executable_card_is_bound_to_completed_hermes_plan_and_realm_owner(self):
        from olympus.team_runtime import execution_cards
        import json
        assignment={'key':'note','assignee':'olympus-aphrodite','realm':'creative/design/content',
                    'goal':'Produce the requested note','inputs':{'facts':['source facts']},
                    'acceptance':['Two sentences'],'reviewer':'olympus-hermes','dependencies':[]}
        plan={'outcome_owner':'olympus-aphrodite','rationale':'Writing outcome','tasks':[assignment]}
        parent={'id':'t_plan','assignee':'olympus-hermes','status':'done',
                'body':json.dumps({'schema':'olympus-team/1','stage':'orchestration',
                                   'initiative_id':'oly-test','intake':{'request':'original'},
                                   'admission':{'status':'admitted'}}),'result':json.dumps(plan)}
        cards=execution_cards(parent)
        self.assertEqual(len(cards),1)
        self.assertEqual(cards[0]['assignee'],'olympus-aphrodite')
        self.assertEqual(cards[0]['parents'],['t_plan'])
        self.assertEqual(cards[0]['body']['allowed_capabilities'],['native_kanban_lifecycle'])
        self.assertEqual(cards[0]['body']['intake'],{'request':'original'})
        with self.assertRaises(ValueError):
            execution_cards(dict(parent,status='blocked'))
        plan['tasks'][0]['assignee']='olympus-zeus'
        with self.assertRaises(ValueError):
            execution_cards(dict(parent,result=json.dumps(plan)))


    def test_cancel_targets_the_exact_native_admission_without_resubmission(self):
        from olympus.team_runtime import NativeInvoker
        calls=[]
        class Client:
            async def rpc(self,method,**kwargs):
                calls.append((method,kwargs))
                if method=='session.create':return {'stored_session_id':'owned-session'}
                if method=='prompt.submit':return {'admission_id':'owned-admission','status':'started'}
                if method=='prompt.cancel':return {'status':'terminal'}
                if method=='prompt.receipt':return {'status':'terminal','result':{'completed':False,'interrupted':True,'final_response':''}}
                raise AssertionError(method)
        @asynccontextmanager
        async def connect(profile):yield Client()
        with tempfile.TemporaryDirectory() as temporary:
            evidence=asyncio.run(NativeInvoker(Path(temporary),connector=connect,cost_check=lambda profile:{'test_only':True}).invoke(
                'olympus-aphrodite','cancel-case','bounded cancellation',seconds=5,cancel_after=0))
            self.assertTrue(evidence['cancel_requested'])
            cancel=next(p for m,p in calls if m=='prompt.cancel')
            self.assertEqual(cancel,{'session_id':'owned-session','admission_id':'owned-admission'})
            self.assertEqual(sum(m=='prompt.submit' for m,_ in calls),1)


    def test_intake_controller_orders_profile_turns_and_preserves_original_context(self):
        from olympus.team_runtime import admit_and_plan
        from olympus.team_workflow import prepare_handoff
        from test_team_workflow import TeamWorkflowTests
        import json
        admitted,brief=TeamWorkflowTests().admission()
        brief=dict(brief,delivery_mode='direct_response',destination='originating chat')
        event=json.loads(admitted['body'])['intake']
        assignment={'key':'note','assignee':'olympus-aphrodite','realm':'creative/design/content',
                    'goal':'Write the requested note','inputs':{'original':event},
                    'acceptance':['Bounded text'],'reviewer':'olympus-hermes','dependencies':[]}
        collaboration={'outcome_owner':'olympus-aphrodite','rationale':'Writing','tasks':[assignment]}
        calls=[]
        class Board:
            def __init__(self):self.tasks={}
            def post(self,spec):
                key='t_'+spec['body']['stage']
                return self.tasks.setdefault(key,dict(id=key,assignee=spec['assignee'],
                    status='blocked',body=json.dumps(spec['body'])))
            def show(self,key):return {'task':self.tasks[key]}
            def complete_from_receipt(self,key,evidence):
                calls.append(('complete',self.tasks[key]['assignee']))
                self.tasks[key].update(status='done',result=evidence['receipt']['result']['final_response'])
                return self.tasks[key]
            def handoff(self,key):return self.post(prepare_handoff(self.tasks[key]))
        class Invoker:
            async def invoke(self,profile,stage,text,**kwargs):
                calls.append(('invoke',profile))
                self_prompt=json.loads(text.split('INPUT_JSON:\n',1)[1])
                assert self_prompt['intake']==event
                payload=brief if profile=='olympus-zeus' else collaboration
                return {'profile':profile,'session_id':'native-session','admission_id':stage,
                        'receipt':{'status':'terminal','result':{'completed':True,
                            'api_calls':1,'final_response':json.dumps(payload)}}}
        with tempfile.TemporaryDirectory() as temporary:
            board=Board()
            result=asyncio.run(admit_and_plan(event,Path(temporary),native=board,invoker=Invoker()))
            replay=asyncio.run(admit_and_plan(event,Path(temporary),native=board,invoker=Invoker()))
            self.assertEqual(replay['status'],'existing_admission_requires_reconciliation')
        self.assertEqual(calls,[('invoke','olympus-zeus'),('complete','olympus-zeus'),
                                ('invoke','olympus-hermes'),('complete','olympus-hermes')])
        self.assertEqual(result['execution_spec']['body']['intake'],event)
        self.assertEqual(result['execution_spec']['initial_status'],'blocked')
        self.assertEqual(len(board.tasks),2)


    def test_setup_timeout_is_bounded_and_journaled_without_submission(self):
        from olympus.team_runtime import NativeInvoker
        import json
        calls=[]
        class Client:
            async def rpc(self,method,**kwargs):
                calls.append(method)
                if method=='session.create':
                    await asyncio.sleep(10)
                raise AssertionError(method)
        @asynccontextmanager
        async def connect(profile):yield Client()
        with tempfile.TemporaryDirectory() as temporary:
            runner=NativeInvoker(Path(temporary),connector=connect,cost_check=lambda _: {})
            with self.assertRaises(TimeoutError):
                asyncio.run(runner.invoke('olympus-hermes','setup-timeout','bounded review',seconds=1))
            record=json.loads(next(Path(temporary).glob('*.json')).read_text())
            self.assertEqual(record['state'],'failed')
            self.assertEqual(record['error_type'],'TimeoutError')
            self.assertNotIn('prompt.submit',calls)

    def test_connector_failure_is_durable_and_cannot_reenter(self):
        from olympus.team_runtime import NativeInvoker
        import json
        @asynccontextmanager
        async def connect(profile):
            raise OSError('offline')
            yield
        with tempfile.TemporaryDirectory() as temporary:
            runner=NativeInvoker(Path(temporary),connector=connect,cost_check=lambda _: {})
            with self.assertRaises(OSError):
                asyncio.run(runner.invoke('olympus-hermes','offline','bounded review'))
            record=json.loads(next(Path(temporary).glob('*.json')).read_text())
            self.assertEqual(record['state'],'failed')
            with self.assertRaises(RuntimeError):
                asyncio.run(runner.invoke('olympus-hermes','offline','bounded review'))

    def test_receipt_timeout_cancels_exact_execution_and_retains_settlement(self):
        from olympus.team_runtime import NativeInvoker
        import json
        calls=[]
        class Client:
            cancelled=False
            async def rpc(self,method,**kwargs):
                calls.append((method,kwargs))
                if method=='session.create':return {'stored_session_id':'owned'}
                if method=='prompt.submit':return {'admission_id':'exact','status':'started'}
                if method=='prompt.cancel':
                    self.cancelled=True
                    return {'status':'terminal'}
                if method=='prompt.receipt':
                    if self.cancelled:return {'status':'terminal','admission_id':'exact','result':{'completed':False,'interrupted':True}}
                    await asyncio.sleep(10)
                raise AssertionError(method)
        @asynccontextmanager
        async def connect(profile):yield Client()
        with tempfile.TemporaryDirectory() as temporary:
            runner=NativeInvoker(Path(temporary),connector=connect,cost_check=lambda _: {})
            with self.assertRaises(TimeoutError):
                asyncio.run(runner.invoke('olympus-hermes','receipt-timeout','bounded review',seconds=1))
            record=json.loads(next(Path(temporary).glob('*.json')).read_text())
            self.assertEqual(record['cleanup_receipt']['status'],'terminal')
            cancel=next(p for m,p in calls if m=='prompt.cancel')
            self.assertEqual(cancel,{'session_id':'owned','admission_id':'exact'})
            self.assertEqual(sum(m=='prompt.submit' for m,_ in calls),1)

    def test_runtime_cli_requires_explicit_invocation(self):
        import subprocess,sys
        result=subprocess.run([sys.executable,'-B','-m','olympus.team_runtime',
                               '--intake-file','not-opened-without-authorization.json'],
                              capture_output=True,text=True,timeout=10)
        self.assertEqual(result.returncode,2)
        self.assertIn('explicit --invoke',result.stderr)


    def test_unverified_cost_route_is_refused_before_native_session_creation(self):
        from olympus.team_runtime import NativeInvoker
        calls=[]
        @asynccontextmanager
        async def connect(profile):
            calls.append(profile)
            raise AssertionError('Native owner must not be contacted')
            yield
        def reject(profile):
            raise PermissionError('Included route unavailable')
        with tempfile.TemporaryDirectory() as temporary:
            runner=NativeInvoker(Path(temporary),connector=connect,cost_check=reject)
            with self.assertRaises(PermissionError):
                asyncio.run(runner.invoke('olympus-zeus','rejected-route','Bounded request'))
        self.assertEqual(calls,[])


if __name__=='__main__':
    unittest.main()
