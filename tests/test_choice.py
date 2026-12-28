from importlib.util import find_spec
import asyncio,tempfile,unittest,json
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import AsyncMock
from olympus.execution_choice import dispatch,ASK
from olympus.chat_router import save,handle
class Choose(unittest.TestCase):
 def setUp(self):
  tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name)
  self.route=AsyncMock(return_value=dict(initiative_id='oly-'+'a'*24,status='awaiting_user_approval',preview='Teste',lead='olympus-apollo',delivery_mode='file_in_olympus',checks='ok',limitations='nenhuma',specialist_cards={'olympus-apollo':'t_test'}))
 def send(self,text,n=1,session='a',profile='/rescue'):
  self.ev=SimpleNamespace(text=text);ref=SimpleNamespace(profile_id=profile,session_id=session)
  row=dict(principal_id='owner',request_id=str(n),session_id=session,payload=dict(text=text))
  async def h(*a,**kw):return await handle(*a,**kw,route=self.route)
  return asyncio.run(dispatch(ref,row,self.ev,'owner',self.root,h,save))
 def test_native_direct(self):
  self.assertIsNone(self.send('Hermes Core: implemente uma validação no Book to Skill.'));self.route.assert_not_called()
 def test_ask_native(self):
  t='Crie um guia no Book to Skill';self.assertEqual(self.send(t),ASK);self.assertIsNone(self.send('1',2));self.assertIn(t,self.ev.text);self.route.assert_not_called()
  self.assertEqual(self.send('Gere um resumo',3),ASK)
 def test_explicit(self):
  self.assertIn('Prévia',self.send('Iniciativa do Olympus: crie um guia.'));self.route.assert_awaited_once()
 def test_ask_olympus(self):
  text='Faça um roteiro';self.assertEqual(self.send(text),ASK);self.assertEqual(self.send(text),ASK)
  self.assertIn('Prévia',self.send('Olympus, arquivo guia.md',2));self.send('Olympus, arquivo guia.md',2);self.route.assert_awaited_once();sent=self.route.await_args.args[1]['payload']['text'];self.assertIn(text,sent);self.assertIn('guia.md',sent);self.assertIn('guia.md',self.send('aprovo',3))
 def test_chat(self):
  self.assertIsNone(self.send('Bom dia'));self.assertIsNone(self.send('O que é Olympus?',2));self.route.assert_not_called()
 def test_isolation(self):
  self.assertEqual(self.send('Implemente um conversor'),ASK);self.assertNotIn('Prévia',self.send('Olympus',2,'other'));self.assertIn('cancelada',self.send('cancelar',3));self.route.assert_not_called()
 def test_god(self):
  self.assertIn('Prévia',self.send('Olympus, crie uma página',profile='/rescue/profiles/olympus-athena'));self.route.assert_awaited_once()

 @unittest.skipUnless(find_spec("gateway"), "Requires the Hermes runtime")
 def test_authenticated_entry(self):
  from unittest.mock import patch
  from olympus import chat_router as cr
  ref=SimpleNamespace(profile_id='/rescue',session_id='entry'); evt=SimpleNamespace(text='Crie um guia',internal=False)
  def submit(text,n):
   evt.text=text
   return asyncio.run(cr.claimed(ref,dict(principal_id='owner',request_id=str(n),session_id='entry',payload=dict(text=text)),evt))
  with patch.object(cr,'ROOT',self.root),patch('gateway.owner_identity.host_owner_subject',return_value='owner'),patch('gateway.session_operator.is_viewer_input',return_value=True):
   self.assertEqual(submit('Crie um guia',1),ASK);self.assertIsNone(submit('Core',2));self.assertIn('Crie um guia',evt.text)
   self.assertIsNone(submit('Core: crie um relatório',3));self.assertFalse(list(self.root.rglob('active.json')))
