from importlib.util import find_spec
import unittest

if find_spec("gateway") is None and find_spec("hermes_cli") is None:
    raise unittest.SkipTest("Requires the Hermes gateway runtime")

import json,sqlite3,tempfile,unittest,hashlib,asyncio,importlib.util,inspect
from pathlib import Path
from types import SimpleNamespace
from contextlib import closing,ExitStack,contextmanager
from unittest.mock import patch
from olympus import approval_bridge as ab,chat_router as cr
from olympus.live_team import LiveTeam,db
from gateway.owner_identity import host_owner_subject
from hermes_state import SessionDB
from hermes_cli import projects_db as pdb

class Reviews(unittest.TestCase):
 def setUp(self):
    ctx=self.ctx=ExitStack();self.addCleanup(ctx.close)
    self.base=Path(ctx.enter_context(tempfile.TemporaryDirectory())).resolve()
    self.root=self.base/'runtime';self.root.mkdir()
    self.catalog=self.base/'projects.db';self.board=LiveTeam.__new__(LiveTeam);self.board.path=self.base/'kanban.db';self.board.claims={}
    self.sid='local-'+'c'*64
    with closing(SessionDB(self.base/'state.db')) as store:store.create_session(self.sid,'tool')
    self.folder=self.root/'conversations'/ab.origin_key('default',self.sid);self.folder.mkdir(parents=True)
    self.path=self.folder/'active.json'
    ctx.enter_context(patch.object(ab,'BOARD',self.board.path));ctx.enter_context(patch.object(cr,'ROOT',self.root))
    ctx.enter_context(patch.object(ab,'session_path',return_value=self.base/'state.db'))
    ctx.enter_context(patch('hermes_cli.kanban_db._fire_task_hook'))
    with self.board.open() as c:
        tid=db.create_task(c,title='Teste interno',created_by='fixture',max_retries=0)
        assert db.complete_task(c,tid,result='ok',summary='teste')
    self.tid=tid
 def make(self,mode='new_project',preview=None):
    preview=preview or '@@FILE README.md\n# Projeto Teste\n@@FILE main.py\nprint(42)\n'
    r=dict(initiative_id='oly-'+'a'*24,version=hashlib.sha256(preview.encode()).hexdigest()[:12],preview=preview,lead='olympus-hephaestus',checks='ok',limitations='local',specialist_cards={'olympus-hephaestus':self.tid},request='Escreva teste.md',delivery_mode=mode,status='awaiting_user_approval',origin_profile='default',origin_sid=self.sid)
    r['review_card']=self.board.review(r);cr.save(self.path,r);self.card=r['review_card'];self.r=r
    with self.board.open() as c:
        t=db.get_task(c,self.card);self.assertEqual(t.status,'review');self.assertEqual(cr.display(r),t.body)
    self.assertFalse(self.catalog.exists());self.assertFalse((self.root/'approved').exists())
 def act(self,action='approve',version=None):return ab.on_card(self.card,action,version,root=self.root,board=self.board,catalog=self.catalog)
 def test_project(self):
    self.make();self.assertIn('Hermes Core',cr.display(self.r));self.assertEqual(self.act(),'done');self.assertEqual(self.act(),'done')
    with closing(pdb.connect(self.catalog,profile='default',migrate=False)) as c:
        entries=pdb.list_projects(c,profile='default');self.assertEqual(len(entries),1);self.assertEqual((Path(entries[0].primary_path)/'main.py').read_text(),'print(42)\n');self.assertEqual(c.execute('select profile from project_agents').fetchone()[0],'default')
    with closing(sqlite3.connect(self.base/'state.db')) as d:self.assertEqual(d.execute('select count(*) from messages where session_id=?',(self.sid,)).fetchone()[0],1)
    with self.assertRaises(ValueError):self.act('reject')
 def test_reject(self):
    self.make();self.assertEqual(self.act('reject'),'cancelled');self.assertFalse(self.catalog.exists());self.assertFalse((self.root/'approved').exists())
    with self.assertRaises(ValueError):self.act()
 def test_file(self):
    self.make('file_in_olympus','texto');self.assertIn('/teste.md',cr.display(self.r));self.act();self.assertEqual((self.root/'approved'/self.r['initiative_id']/'teste.md').read_text(),'texto');self.assertFalse(self.catalog.exists())
 def test_mismatch(self):
    self.make()
    with self.assertRaises(ValueError):self.act(version='0'*12)
    with self.board.open() as c:db.edit_task(c,self.card,body='outro texto')
    with self.assertRaises(ValueError):self.act()
    self.assertFalse((self.root/'approved').exists())
 def test_chat_wins(self):
    self.make('file_in_olympus','arquivo')
    res=ab.settle(self.r,self.folder,self.root,self.board,'approve','conversa',self.catalog)
    self.assertEqual(res['status'],'done');self.assertEqual(self.act(),'done')
    with self.board.open() as c:self.assertEqual(db.get_task(c,self.card).status,'done')
 def test_panel(self):
    self.make('file_in_olympus','arquivo')
    plugin=Path(__file__).resolve().parents[1]/'kanban/dashboard/plugin_api.py'
    if not plugin.is_file():plugin=Path('/rescue/plugins/kanban/dashboard/plugin_api.py')
    spec=importlib.util.spec_from_file_location('test_panel',plugin)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    self.assertIsNone(mod._oly_comment(SimpleNamespace(),self.card,'parece bom'))
    with self.assertRaises(mod.HTTPException):mod._oly_comment(SimpleNamespace(state=SimpleNamespace()),self.card,'aprovo')
    with patch.object(mod,'_oly_api',return_value=SimpleNamespace(on_card=lambda tid,action,v:self.act(action,v))):
        result=mod._oly_comment(SimpleNamespace(state=SimpleNamespace(native_http_principal='owner')),self.card,'Aprovo')
        self.assertEqual(result['olympus_status'],'done')
