import asyncio
import tempfile
import unittest
from pathlib import Path
from olympus.session_book import conversation, block, title, answer, ask
from olympus.team_runtime import NativeInvoker


class Sessions(unittest.IsolatedAsyncioTestCase):
    async def test_persist_and_isolate(self):
        calls=[]
        class Client:
            async def rpc(self,method,**kw):
                calls.append(method)
                if method=='session.create':
                    return dict(stored_session_id=kw['request_id'])
                return dict(stored_session_id=kw['session_id'])
        with tempfile.TemporaryDirectory() as tmp:
            async def invoke(n='1',p='olympus-apollo'):
                async with conversation(NativeInvoker(tmp),Client(),p,'oly-'+n*24+':edit','',{},False) as v:
                    await asyncio.sleep(.01)
                    return v['stored_session_id']
            a,b=await asyncio.gather(invoke(),invoke())
            self.assertEqual(a,b)
            self.assertEqual(calls,['session.create','session.resume'])
            self.assertNotEqual(a,await invoke('2'))
            self.assertNotEqual(a,await invoke(p='olympus-hermes'))
            self.assertEqual(a,await invoke())

    def test_render_files(self):
        text=block('@@FILE app.py\nprint(1)\n@@FILE notes.md\n```python\nx\n```')
        self.assertIn('```python\nprint(1)',text)
        self.assertIn('````markdown',text)
        self.assertNotIn('@@FILE',text)
        self.assertEqual(answer('plain'),'plain')
        self.assertIn('Rodada 2',ask('olympus-apollo','INPUT_JSON: {"feedback":"oi"}',2))
