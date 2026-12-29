from importlib.util import find_spec
import tempfile,unittest,json,hashlib
from pathlib import Path
from unittest.mock import patch
from olympus import existing as ex,council
from olympus.chat_router import finalize,display

class Existing(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=self.root=Path(tmp.name)
        self.base=root/'portfolio'
        self.base.mkdir()
        self.file=self.base/'index.py'
        self.file.write_text('x = 1\n')
        (self.base/'.env').write_text('skip')
        (self.base/'credentials.json').write_text('{}')
        self.enterContext(patch.object(ex,'WORK',root))
        self.r=dict(initiative_id='oly-'+'b'*24,request='Atualize portfolio',
             delivery_mode='existing_project',status='awaiting_user_approval',
             project_context=ex.inspect_project('Atualize portfolio'),lead='olympus-hephaestus',
             checks='ok',limitations='Teste',preview='@@FILE index.py\nx = 2\n@@FILE docs/a.md\nTexto\n')
        self.r['version']=ex.digest(self.r['preview'].encode())[:12]
    def test_review_then_apply(self):
        self.assertEqual(list(self.r['project_context']['files']),['index.py'])
        self.assertIn('Atualizar',display(self.r))
        self.assertEqual(self.file.read_text(),'x = 1\n')
        finalize(self.r,self.root)
        finalize(self.r,self.root)
        self.assertEqual(self.file.read_text(),'x = 2\n')
        self.assertTrue((self.base/'docs/a.md').exists())
    def test_conflict(self):
        self.file.write_text('y=4')
        with self.assertRaises(ValueError):finalize(self.r,self.root)
        self.assertFalse((self.base/'docs').exists())
    def test_symlink(self):
        (self.base/'docs').symlink_to(self.root)
        with self.assertRaises(ValueError):finalize(self.r,self.root)
    def test_unknown(self):
        with self.assertRaises(ValueError):ex.locate('sem nome')
    def test_rollback(self):
        (self.base/'docs').write_text('file')
        with self.assertRaises(OSError):finalize(self.r,self.root)
        self.assertEqual(self.file.read_text(),'x = 1\n')
    @unittest.skipUnless(find_spec("hermes_cli"), "Requires the Hermes runtime")
    def test_end_to_end(self):
        import asyncio
        from test_team_workflow import TeamWorkflowTests
        from olympus.team_workflow import prepare_handoff
        from olympus.team_runtime import admit_and_plan
        from olympus.delegation import DOMAINS,HERMES,ZEUS
        from unittest.mock import AsyncMock
        lead='olympus-hephaestus'
        team=['olympus-apollo',lead]
        admitted,brief=TeamWorkflowTests().admission()
        brief.update(delivery_mode='existing_project',destination='portfolio')
        event=json.loads(admitted['body'])['intake']
        event['request']=self.r['request']
        members=council.members()
        info=council.select_turns(dict(room_id=council.PLANNING_ROOM,name='Planning Room',members=members,authority_gateway_id='test',authority_epoch=1),team)
        store={}
        class Board:
            viewer_verified=True
            def discuss(self,planning,role,tid,value):
                assert store[tid]['status']=='done' and store[tid]['assignee']==role
                assert json.loads(store[tid]['body'])['planning_card']==planning
            def post(self,spec):
                tid='t_'+str(len(store))
                store[tid]=dict(id=tid,status='blocked',assignee=spec['assignee'],body=json.dumps(spec['body']))
                return store[tid]
            def handoff(self,tid):return self.post(prepare_handoff(store[tid]))
            def complete_from_receipt(self,tid,evidence):
                store[tid].update(status='done',result=evidence['receipt']['result']['final_response'])
                return store[tid]
        preview=self.r['preview']
        sandbox=self.root
        class Worker:
            journal_dir=sandbox
            async def invoke(self,p,stage,prompt,**kw):
                if p==ZEUS:v=brief
                elif p==HERMES:
                    assert 'decomposition' in prompt
                    v=dict(lead=lead,domains={k:dict(reason='domain',assignment='do' if k in team else None) for k in DOMAINS},
                      decomposition=dict(fanout=True,tasks=[dict(title=k,body='check',assignee=k) for k in team]))
                elif ':grill:' in stage:
                    v=dict(output='ACORDO',checks='reviewed',limitations='none')
                else:
                    assert 'Grill' in prompt
                    if p==lead:assert 'x = 1' in prompt and 'apollo checks' in prompt
                    v=dict(output=preview if p==lead else 'review',checks='apollo checks',limitations='none')
                return dict(profile=p,session_id=p,admission_id=stage,receipt=dict(status='terminal',result=dict(completed=True,api_calls=1,final_response=json.dumps(v))))
        async def room(ident, assigned, card):
            self.assertEqual(assigned,team)
            return dict(info,initiative_id=ident,planning_card=card)
        from olympus import knowledge
        with patch.object(council,'room',room), patch.object(council,'grill',return_value='Grill'), patch.object(knowledge,'lookup',return_value={'skills':[]}), patch.object(council.Round,'publish') as public:
            result=asyncio.run(admit_and_plan(event,None,native=Board(),invoker=Worker(),delegate=True))
            self.assertEqual(public.call_count,len(team)+1)  # each vote and one contribution round
        self.assertEqual(result['status'],'awaiting_user_approval')
        self.assertEqual(self.file.read_text(),'x = 1\n')
        result.update(request=event['request'],origin_sid='source',origin_profile='default')
        from test_internal_review import Stub
        from olympus import internal_review as gate
        with self.assertRaises(ValueError):finalize(result,self.root)
        (self.root/'turns').mkdir()
        verifier=Stub(self.root,['ready','ready'])
        result=asyncio.run(gate.drive(gate.reset(result,'first'),self.root,self.root,verifier,worker=verifier))
        self.assertEqual(result['status'],gate.READY)
        self.assertEqual(verifier.calls,[gate.APOLLO,gate.HERMES])
        self.assertEqual(self.file.read_text(),'x = 1\n')
        finalize(result,self.root)
        self.assertEqual(self.file.read_text(),'x = 2\n')
