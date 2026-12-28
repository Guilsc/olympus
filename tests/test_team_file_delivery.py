import asyncio
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from olympus.team_workflow import prepare_handoff
from test_team_workflow import TeamWorkflowTests


class FileDeliveryTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / 'docs' / 'deliverables').mkdir(parents=True)
        admission, _ = TeamWorkflowTests().admission()
        spec = prepare_handoff(admission)
        self.context = spec['body']
        self.plan = dict(id='t_plan', assignee='olympus-hermes', status='blocked',
                         body=json.dumps(self.context))
        self.cards = {admission['id']: {'task': admission}, 't_plan': {
            'task': self.plan, 'parents': [admission['id']], 'runs': []}}
        self.admission = admission['id']
        self.calls = []
        self.markdown = '# Synthetic guide\n'
        self.approved = True

    def show(self, key):
        return self.cards[key]

    async def invoke(self, profile, stage, text, **kwargs):
        context = json.loads(text.split('INPUT_JSON:\n', 1)[1])
        self.assertEqual(context['intake'], self.context['intake'])
        self.assertEqual(context['admission'], self.context['admission'])
        self.assertEqual(kwargs, {'single_attempt': True})
        self.calls.append(profile)
        if len(self.calls) == 1:
            value = {'owner': 'olympus-apollo', 'reviewer': 'olympus-hephaestus',
                     'acceptance': ['Verify synthetic instructions']}
        elif len(self.calls) == 2:
            value = {'markdown': self.markdown}
        else:
            value = {'accepted': self.approved, 'sha256': context['artifact']['sha256'],
                     'findings': ['Synthetic verification']}
        return {'profile': profile, 'session_id': stage, 'admission_id': stage,
                'receipt': {'status': 'terminal', 'result': {'completed': True,
                    'api_calls': 1, 'final_response': json.dumps(value)}}}

    def deliver(self, filename='quick-start.md'):
        from olympus.team_runtime import deliver_admitted_markdown
        return asyncio.run(deliver_admitted_markdown(
            self.admission, 't_plan', filename, workspace=self.root,
            native=self, invoker=self, non_private=True))

    def test_delivery_is_reviewed_before_atomic_publication(self):
        result = self.deliver()
        self.assertEqual(self.calls, ['olympus-hermes', 'olympus-apollo', 'olympus-hephaestus'])
        self.assertEqual(result['status'], 'delivered_reviewed')
        artifact = result['artifact']
        self.assertEqual(artifact['sha256'], hashlib.sha256(self.markdown.encode()).hexdigest())
        self.assertEqual((self.root / artifact['path']).read_text(), self.markdown)
        self.assertEqual(result['planning_card'], 't_plan')
        self.assertEqual(self.plan['status'], 'blocked')

    def test_denied_paths_do_not_invoke(self):
        for name in ('../outside.md', '/outside.md', 'nested/output.md', 'output.txt'):
            with self.subTest(name=name), self.assertRaises((PermissionError, ValueError)):
                self.deliver(name)
        self.assertEqual(self.calls, [])

    def test_ancestor_symlink_does_not_invoke(self):
        output = self.root / 'docs' / 'deliverables'
        output.rmdir()
        output.symlink_to(self.root)
        with self.assertRaises(OSError):
            self.deliver()
        self.assertEqual(self.calls, [])

    def test_rejected_review_does_not_publish(self):
        self.approved = False
        with self.assertRaisesRegex(ValueError, 'review'):
            self.deliver()
        self.assertEqual(list(self.root.rglob('*.md')), [])

    def test_existing_output_is_not_overwritten(self):
        output = self.root / 'docs' / 'deliverables' / self.context['initiative_id']
        output.mkdir()
        file = output / 'quick-start.md'
        file.write_text('existing')
        with self.assertRaises(FileExistsError):
            self.deliver()
        self.assertEqual(file.read_text(), 'existing')
        self.assertEqual(self.calls, [])

    def test_review_cannot_approve_different_bytes(self):
        invoke = self.invoke

        async def wrong_digest(profile, *args, **kwargs):
            evidence = await invoke(profile, *args, **kwargs)
            if profile == 'olympus-hephaestus':
                result = evidence['receipt']['result']
                value = json.loads(result['final_response'])
                result['final_response'] = json.dumps(dict(value, sha256='0'*64))
            return evidence

        self.invoke = wrong_digest
        with self.assertRaisesRegex(ValueError, 'review'):
            self.deliver()
        self.assertEqual(list(self.root.rglob('*.md')), [])
