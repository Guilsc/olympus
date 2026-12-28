from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import AsyncMock
import asyncio
from olympus.session_delegation import intake_for_viewer, route_initiative
from olympus.team_runtime import QuotaWait
from olympus.team_workflow import PROFILES, prepare_intake


class EntryTests(TestCase):
    def setUp(self):
        self.ref = SimpleNamespace(profile_id='/rescue', session_id='a')
        self.row = dict(session_id='a', principal_id='user', request_id='msg', payload=dict(text='Write a note'))
        self.opts = dict(viewer=True, owner='user', internal=False)

    def intake(self):
        return intake_for_viewer(self.ref, self.row, **self.opts)

    def test_nine_entries_and_replay(self):
        ids = set()
        for name in sorted(PROFILES | {'default'}):
            self.ref.profile_id = '/rescue' if name=='default' else '/rescue/profiles/'+name
            self.assertEqual(self.intake()['selected_profile'], name)
            ids.add(prepare_intake(self.intake())['body']['initiative_id'])
            self.assertEqual(self.intake(), self.intake())
        self.assertEqual(len(ids),9)

    def test_internal_and_unrelated(self):
        for key in ('kanban_card_v1','finite','unattended','local_automation_v1','native_text_v1'):
            self.row['payload'][key]=True
            self.assertIsNone(self.intake())
            del self.row['payload'][key]
        self.ref.profile_id='/rescue/profiles/other'
        self.assertIsNone(self.intake())

    def test_origin(self):
        for key in ('session_id','principal_id'):
            original=self.row[key]
            self.row[key]='different'
            with self.assertRaises(PermissionError): self.intake()
            self.row[key]=original

    def test_no_parallel_fallback(self):
        for err,status in [(QuotaWait(60),'waiting_provider_quota'),(ValueError(),'reconciliation_required')]:
            run=AsyncMock(side_effect=err)
            result=asyncio.run(route_initiative(self.ref,self.row,**self.opts,journal=None,run=run))
            self.assertEqual(status,result['status'])
            self.assertFalse(result['finalized'])
            run.assert_awaited_once_with(self.intake(),None,delegate=True)
