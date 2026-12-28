import tempfile, unittest
from pathlib import Path
from olympus.review_bundle import parse
from olympus.chat_router import finalize

class BundleQA(unittest.TestCase):
    text='@@FILE README.md\nRun main.py\n@@FILE src/main.py\nprint(32)\n@@FILE sample.txt\n32\n'
    def test_approval(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            record=dict(initiative_id='oly-'+'a'*24,delivery_mode='new_project',preview=self.text)
            files=parse(self.text)
            self.assertFalse((root/'approved').exists())
            out=finalize(record,root)
            path=root/'approved'/record['initiative_id']/'project'
            for name,value in files.items(): self.assertEqual((path/name).read_text(),value)
            self.assertEqual(out,finalize(record,root))
            (path/'sample.txt').write_text('different')
            with self.assertRaises(ValueError):finalize(record,root)
            self.assertEqual((path/'sample.txt').read_text(),'different')

    def test_unsafe(self):
        for name in ['../out.py','/tmp/main.py','.env','src/.git/main.py','sample.txt','src//main.py','SRC/MAIN.PY/../main.py']:
            with self.assertRaises(ValueError):parse(self.text.replace('src/main.py',name))
        with self.assertRaises(SyntaxError):parse(self.text.replace('print(32)','if )'))
        with self.assertRaises(ValueError):parse(self.text.replace('README.md','read.txt'))

    def test_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            (root/'approved').symlink_to(root)
            with self.assertRaises(ValueError):finalize(dict(initiative_id='oly-'+'b'*24,delivery_mode='new_project',preview=self.text),root)

class AllowanceQA(unittest.TestCase):
    def test_subscription_then_existing_balance(self):
        from olympus.team_runtime import allowance
        a=dict(credits=dict(has_credits=True,balance='1.00',unlimited=False),rate_limit=dict(allowed=True,limit_reached=False),spend_control=dict(reached=False))
        self.assertEqual(allowance(a),'subscription_included')
        a['rate_limit'].update(allowed=False,limit_reached=True)
        self.assertEqual(allowance(a),'existing_credits')
        a['spend_control']['reached']=True
        self.assertIsNone(allowance(a))
        a['spend_control']['reached']=False
        for v in ('0','-1','NaN','Infinity',None,'not available'):
            a['credits']['balance']=v
            self.assertIsNone(allowance(a))
        self.assertIsNone(allowance({}))

    def test_bounded_recovery(self):
        from olympus.delegation import interrupted
        result=dict(interrupted=True,completed=False)
        receipt=dict(status='terminal',admission_id='1',result=result)
        entry=dict(state='failed',error_type='TimeoutError',profile='p',stage='s',admission_id='1',cleanup_receipt=receipt)
        self.assertTrue(interrupted(entry,'p','s'))
        for k,v in [('admission_id','2'),('cleanup_unverified',True),('state','reserved'),('error_type','ValueError'),('profile','other')]:
            self.assertFalse(interrupted(dict(entry,**{k:v}),'p','s'))
        receipt['status']='unknown'
        self.assertFalse(interrupted(entry,'p','s'))
        receipt['status']='terminal'
        result['completed']=True
        self.assertFalse(interrupted(entry,'p','s'))
