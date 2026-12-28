import os
from pathlib import Path
import tempfile
import unittest

from olympus.planning import PlanningRoom


class PlanningRoomTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR'))
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'missions.sqlite3'

    def test_aliases_are_not_canonical_owners_or_council_principals(self):
        with PlanningRoom(self.path) as room:
            for lead, participants in [('apollo', ['apollo']), ('professional_delivery_owner', ['professional_delivery_owner', 'Athena'])]:
                with self.subTest(lead=lead), self.assertRaises(ValueError):
                    room.intake('invalid-source', 'Intent', lead, participants)

    def test_intake_survives_restart_without_duplicate_mission(self):
        with PlanningRoom(self.path) as room:
            mission = room.intake('initiative-1', 'Review the release', 'professional_delivery_owner',
                                  ['professional_delivery_owner', 'research_learning_owner'])
            self.assertEqual(mission['original_intent'], 'Review the release')
            self.assertEqual(mission['lead_owner'], 'professional_delivery_owner')
            self.assertEqual(mission['participants'], ['professional_delivery_owner', 'research_learning_owner'])
        with PlanningRoom(self.path) as room:
            self.assertEqual(room.get(mission['mission_id']), mission)
            self.assertEqual(room.intake('initiative-1', 'Review the release',
                                        'professional_delivery_owner', ['professional_delivery_owner', 'research_learning_owner']), mission)
            self.assertEqual(len(room.events(mission['mission_id'])), 1)

    def test_two_owners_record_only_real_attributed_events_and_replay_safely(self):
        with PlanningRoom(self.path) as room:
            mission = room.intake('source', 'Ship a review', 'professional_delivery_owner', ['professional_delivery_owner', 'research_learning_owner'])
            mid = mission['mission_id']
            contribution = room.contribute(mid, 'research_learning_owner', 'Evidence reviewed', 'comment-1')
            self.assertEqual(contribution['payload'],
                             {'author': 'research_learning_owner', 'text': 'Evidence reviewed'})
            room.contribute(mid, 'professional_delivery_owner', 'Release draft ready', 'comment-2')
            decision = room.record_decision(mid, 'professional_delivery_owner', 'Proceed with review', 'decision')
            self.assertEqual(decision['payload']['actor'], 'professional_delivery_owner')
            room.update_plan(mid, 'professional_delivery_owner', 'Review then release', 'plan-1')
            room.update_plan(mid, 'professional_delivery_owner', 'Review, revise, release', 'plan-2')
            with self.assertRaisesRegex(ValueError, 'authenticated'):
                room.approve(mid, 'human-owner', 'review only', 'approval')
            approval = room.approve(mid, 'human-owner', 'review only', 'approval',
                                    authenticated=True)
            self.assertEqual(approval['payload']['approver'], 'human-owner')
            room.link_task(mid, 'native-task-42', 'task-link')
            before = room.events(mid)
            snapshot = room.get(mid)
            self.assertEqual(snapshot['original_intent'], 'Ship a review')
            self.assertEqual(snapshot['plan'], {'version': 2, 'text': 'Review, revise, release'})
            self.assertEqual(snapshot['task_ids'], ['native-task-42'])
            self.assertEqual(len(before), 8)
        with PlanningRoom(self.path) as room:
            self.assertEqual(room.get(mid), snapshot)
            self.assertEqual(room.contribute(mid, 'research_learning_owner', 'Evidence reviewed', 'comment-1'),
                             contribution)
            room.update_plan(mid, 'professional_delivery_owner', 'Review then release', 'plan-1')
            room.approve(mid, 'human-owner', 'review only', 'approval', authenticated=True)
            room.link_task(mid, 'native-task-42', 'task-link')
            self.assertEqual(room.events(mid), before)
            for action in (
                lambda: room.contribute(mid, 'research_learning_owner', 'Altered evidence', 'comment-1'),
                lambda: room.record_decision(mid, 'professional_delivery_owner', 'Evidence reviewed', 'comment-1'),
                lambda: room.intake('source', 'Changed intent', 'professional_delivery_owner', ['professional_delivery_owner', 'research_learning_owner']),
                lambda: room.update_plan(mid, 'professional_delivery_owner', 'Changed plan', 'plan-1'),
                lambda: room.approve(mid, 'human-owner', 'release', 'approval', authenticated=True),
            ):
                with self.assertRaisesRegex(ValueError, 'conflicting event replay'):
                    action()
            self.assertEqual(room.events(mid), before)

    def test_untrusted_and_invalid_inputs_leave_ledger_unchanged(self):
        with PlanningRoom(self.path) as room:
            mid = room.intake('source', 'Original intent', 'professional_delivery_owner', ['professional_delivery_owner'])['mission_id']
            other = room.intake('other', 'Separate mission', 'research_learning_owner', ['research_learning_owner'])['mission_id']
            before = room.events(mid)
            private = 'sensitive-input-marker'
            invalid = (
                lambda: room.contribute(mid, private, 'Forged testimony', 'bad-author'),
                lambda: room.record_decision(mid, private, 'Forged decision', 'bad-decision'),
                lambda: room.update_plan(mid, private, 'Forged plan', 'bad-plan'),
                lambda: room.contribute(mid, 'professional_delivery_owner', '', 'empty'),
                lambda: room.contribute(mid, 'professional_delivery_owner', private * 1000, 'too-long'),
                lambda: room.contribute(mid, 'professional_delivery_owner', 'text', '\x00'),
                lambda: room.intake('missing-lead', 'Intent', private, ['professional_delivery_owner']),
                lambda: room.intake('duplicates', 'Intent', 'professional_delivery_owner', ['professional_delivery_owner', 'professional_delivery_owner']),
                lambda: room.intake('bad-list', 'Intent', 'professional_delivery_owner', 'professional_delivery_owner'),
                lambda: room.intake('bad-type', None, 'professional_delivery_owner', ['professional_delivery_owner']),
                lambda: room.get(private),
                lambda: room.events(private),
                lambda: room.approve(mid, private, 'scope', 'bad-approval', authenticated='true'),
                lambda: room.contribute(other, 'research_learning_owner', 'text', 'source'),
            )
            for action in invalid:
                with self.subTest(action=action):
                    with self.assertRaises(ValueError) as caught:
                        action()
                    self.assertNotIn(private, str(caught.exception))
                    self.assertEqual(room.events(mid), before)
            room.contribute(mid, 'professional_delivery_owner', "Quote '; DROP TABLE olympus_missions; --", 'sql-text')
            self.assertEqual(room.get(mid)['original_intent'], 'Original intent')
        room.close()
        with self.assertRaisesRegex(ValueError, 'closed'):
            room.get(mid)
        with self.assertRaisesRegex(ValueError, 'native task'):
            PlanningRoom(Path(self.temp.name) / 'kanban.db')
        self.assertFalse((Path(self.temp.name) / 'kanban.db').exists())


if __name__ == '__main__':
    unittest.main()
