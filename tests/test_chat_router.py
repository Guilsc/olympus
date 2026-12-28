import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import AsyncMock
from olympus.chat_router import handle

class RouterTests(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.ref=SimpleNamespace(profile_id='/rescue',session_id='a')
        self.route=AsyncMock(return_value=dict(initiative_id='oly-'+'a'*24,delivery_mode='file_in_olympus',
                status='awaiting_user_approval',preview='Teste',lead='olympus-aphrodite',checks='ok',
                limitations='none',specialist_cards={'olympus-aphrodite':'t_test'}))

    def send(self,text,n):
        row=dict(principal_id='owner',request_id=str(n),session_id=self.ref.session_id,payload=dict(text=text))
        return asyncio.run(handle(self.ref,row,owner='owner',viewer=True,internal=False,root=self.root,route=self.route))

    def test_approval(self):
        request='Crie um guia em guia.md'
        preview=self.send(request,1)
        self.assertIn('## Prévia para aprovação',preview)
        self.assertIn('awaiting_user_approval', next(self.root.rglob('active.json')).read_text())
        self.assertEqual(preview,self.send(request,1))
        self.assertEqual(self.route.await_count,1)
        self.assertFalse(list(self.root.rglob('*.md')))
        self.assertIn('guia.md',self.send('aprovo',2))
        self.assertIn('guia.md',self.send('aprovo',2))
        self.assertEqual([p.read_text() for p in self.root.rglob('*.md')],['Teste'])

    def test_rejection(self):
        self.send('Escreva um guia',1)
        self.assertIn('cancelled',self.send('rejeito',2))
        self.assertFalse(list(self.root.rglob('*.md')))

    def test_scope(self):
        self.assertIsNone(self.send('bom dia',1))
        self.assertIsNone(self.send('como vai?',2))
        self.route.assert_not_awaited()
        self.send('Redija uma mensagem',3)
        self.ref.session_id='b'
        self.send('aprovo',4)
        self.assertFalse(list(self.root.rglob('*.md')))

    def test_conflict(self):
        self.send('Crie um texto',1)
        with self.assertRaises(ValueError): self.send('Crie outra coisa',1)
