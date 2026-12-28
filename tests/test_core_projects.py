from importlib.util import find_spec
import asyncio, tempfile, unittest
from unittest.mock import AsyncMock
from pathlib import Path
from types import SimpleNamespace
from olympus import council,existing,session_book,chat_router

class CoreProjects(unittest.TestCase):
    @unittest.skipUnless(find_spec("gateway"), "Requires the Hermes runtime")
    def test_participants(self):
        info=dict(name='Olympus',room_id='oly-test',members=council.members(),authority_gateway_id='test',authority_epoch=1)
        self.assertEqual({x['profile'] for x in info['members']},{'olympus-'+p for p in ('athena','apollo','hestia','hephaestus','prometheus','aphrodite')})
        for first in ['apollo','athena']:
            team=['olympus-'+first,'olympus-hephaestus']
            r=council.discussion(council.select_turns(info,team),'check @hestia','test-'+first)
            for p in team:r.submit(p,dict(output='ok',checks='ok',limitations='none'))
            self.assertIsNone(r.next());self.assertEqual(len(r.host_room['members']),6)
        for p in ('zeus','hermes','apollo'):
            with self.assertRaises(ValueError):council.select_turns(info,['olympus-apollo','olympus-'+p])

    def test_project_titles(self):
        self.assertEqual(existing.named_projects('no Book to Skill.'),['book-to-skill'])
        self.assertEqual(existing.named_projects('Capability Platform'),['capability-platform'])
        with self.assertRaises(ValueError):existing.locate('VPS Config e Book to Skill')
        title=session_book.title('olympus-hephaestus','oly-12345678'+'a'*16,'INPUT_JSON: {"request":"Ajustar o Book to Skill"}')
        self.assertTrue(title.startswith('Book to Skill · 12345678'))

    def test_core(self):
        with tempfile.TemporaryDirectory() as d:
            route=AsyncMock(return_value=dict(initiative_id='oly-'+'a'*24,status='awaiting_user_approval',preview='Teste',lead='olympus-hephaestus',delivery_mode='file_in_olympus',checks='ok',limitations='nenhuma',specialist_cards={'olympus-hephaestus':'t_test'}))
            def send(text,n):
                ref=SimpleNamespace(profile_id='/rescue',session_id='a')
                row=dict(principal_id='owner',request_id=str(n),session_id='a',payload=dict(text=text))
                return asyncio.run(chat_router.handle(ref,row,owner='owner',viewer=True,internal=False,root=Path(d),route=route))
            self.assertIn('Hephaestus',send('Equipe Olympus',1));route.assert_not_called()
            send('Olympus, implemente uma validação no Book to Skill.',2);route.assert_awaited_once()
            self.assertIn('Apollo',send('Equipe Olympus',3));route.assert_awaited_once()
