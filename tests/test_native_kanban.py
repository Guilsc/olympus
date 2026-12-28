import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from olympus.contracts import ContractError
from olympus.intake import Council, NativeCardIntake
from olympus.native_kanban import NativeKanban, NativeKanbanError
from olympus.planning import PlanningRoom
from olympus.registry import CapabilityRegistry


def card():
    return {
        "task": {"id": "task-1", "title": "Review", "body": "Source request",
                 "status": "blocked", "assignee": "olympus-apollo", "result": "Native result"},
        "latest_summary": "Verified handoff", "parents": ["dependency-1"], "children": [],
        "comments": [{"author": "reviewer", "body": "Evidence reference", "created_at": 1}],
        "events": [{"kind": "blocked", "payload": {"reason": "approval"}, "created_at": 1, "run_id": 2}],
        "runs": [{"id": 2, "profile": "olympus-apollo", "status": "blocked", "outcome": None,
                  "summary": "Verified handoff", "error": None, "metadata": {"artifact": "report.md"}}],
    }


class NativeKanbanTests(unittest.TestCase):
    def test_generated_task_cannot_inherit_default_or_another_owner(self):
        adapter = NativeKanban("approved-board")
        body = {"olympus": {"schema_version": "1.2", "initiative": False, "generated_subtask": True,
                           "capabilities": ["research.analysis"], "lead_owner": "research_learning_owner",
                           "mission_id": "mission-1"}, "original_intent": "Bounded analysis"}
        for assignee in ("default", "olympus-apollo", "olympus-zeus"):
            with self.subTest(assignee=assignee), self.assertRaises(ContractError):
                adapter.prepare_create("Analysis", body, assignee=assignee, parents=["task-1"], idempotency_key="analysis-1")

    def test_show_uses_explicit_board_and_preserves_native_evidence(self):
        calls = []
        def runner(argv, **kwargs):
            calls.append((argv, kwargs))
            return subprocess.CompletedProcess(argv, 0, json.dumps(card()), "")
        adapter = NativeKanban("approved-board", runner=runner)
        self.assertEqual(adapter.show("task-1"), card())
        self.assertEqual(calls[0][0], ["/opt/hermes/bin/hermes", "kanban", "--board", "approved-board", "show", "task-1", "--json"])
        self.assertEqual(calls[0][1], {"capture_output": True, "text": True, "timeout": 30, "check": False})


    def test_authenticated_explicit_initiative_enters_existing_intake_once(self):
        metadata = {"schema_version": "1.2", "initiative": True, "generated_subtask": False,
                    "capabilities": ["research.web_search"], "lead_owner": "research_learning_owner",
                    "mission_id": None}
        native = card()
        native["task"]["body"] = json.dumps({"olympus": metadata, "original_intent": "Source request"})
        calls = []
        def runner(argv, **kwargs):
            calls.append(argv)
            return subprocess.CompletedProcess(argv, 0, json.dumps(native), "")
        adapter = NativeKanban("approved-board", runner=runner)
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as temp:
            with PlanningRoom(Path(temp) / "missions.sqlite3") as room:
                intake = NativeCardIntake(room, Council(CapabilityRegistry.load()))
                with self.assertRaises(PermissionError):
                    adapter.consume("task-1", intake)
                self.assertEqual(calls, [])
                mission = adapter.consume("task-1", intake, authenticated=True)
                assert mission is not None
                self.assertEqual(mission["original_intent"], "Source request")
                self.assertEqual(mission["task_ids"], ["approved-board/task-1"])
                self.assertEqual(adapter.consume("task-1", intake, authenticated=True), mission)
                metadata.update(initiative=False, generated_subtask=True, mission_id=mission["mission_id"])
                native["task"]["body"] = json.dumps({"olympus": metadata, "original_intent": "Child request"})
                self.assertIsNone(adapter.consume("task-1", intake, authenticated=True))
                native["task"]["body"] = "An unlabeled request is not an initiative"
                with self.assertRaises(ContractError):
                    adapter.consume("task-1", intake, authenticated=True)


    def test_creation_is_preparation_only_and_subtasks_are_parked(self):
        calls = []
        adapter = NativeKanban("approved-board", runner=lambda *a, **kw: calls.append(a))
        body = {"olympus": {"schema_version": "1.2", "initiative": False, "generated_subtask": True,
                           "capabilities": ["research.web_search"], "lead_owner": "research_learning_owner",
                           "mission_id": "mission-1"}, "original_intent": "Find evidence\n--goal"}
        prepared = adapter.prepare_create("--flag-like-title", body, assignee="olympus-athena",
                                          parents=["task-1", "task-2"], idempotency_key="subtask-1")
        self.assertEqual(prepared["argv"], [
            "/opt/hermes/bin/hermes", "kanban", "--board", "approved-board", "create",
            "--body-file", "-", "--assignee", "olympus-athena", "--created-by", "olympus-host",
            "--workspace", "scratch", "--initial-status", "blocked", "--completion-contract", "local-only",
            "--idempotency-key", "subtask-1", "--parent", "task-1", "--parent", "task-2",
            "--json", "--", "--flag-like-title",
        ])
        self.assertEqual(json.loads(prepared["input"]), body)
        self.assertEqual(calls, [])
        with self.assertRaises(ContractError):
            adapter.prepare_create("Child", body, assignee="olympus-athena", idempotency_key="child")
        body["olympus"]["initiative"] = True
        with self.assertRaises(ContractError):
            adapter.prepare_create("Child", body, assignee="olympus-athena", parents=["task-1"], idempotency_key="child")


    def test_read_errors_fail_closed_without_disclosing_command_output(self):
        results = [subprocess.CompletedProcess([], 1, "secret", "secret"),
                   subprocess.CompletedProcess([], 0, "secret", ""),
                   subprocess.CompletedProcess([], 0, '{"task": {"id": "wrong"}}', ""),
                   subprocess.TimeoutExpired("secret", 30), OSError("secret")]
        for result in results:
            with self.subTest(result=type(result).__name__):
                def runner(*args, **kwargs):
                    if isinstance(result, Exception):
                        raise result
                    return result
                with self.assertRaises(NativeKanbanError) as caught:
                    NativeKanban("approved-board", runner=runner).show("task-1")
                self.assertNotIn("secret", str(caught.exception))

    def test_unsafe_identifiers_never_reach_subprocess(self):
        calls = []
        runner = lambda *args, **kwargs: calls.append(args)
        for board in (None, "../other", "UpperCase", "--default", "board_1"):
            with self.assertRaises(ContractError):
                NativeKanban(board, runner=runner)
        adapter = NativeKanban("approved-board", runner=runner)
        for task_id in (None, "--goal", "../task", "task\n1"):
            with self.assertRaises(ContractError):
                adapter.show(task_id)
        self.assertEqual(calls, [])

    def test_unclassified_and_contradictory_bodies_are_not_creation_requests(self):
        adapter = NativeKanban("approved-board")
        for body in ({}, {"original_intent": "request", "olympus": {}},
                     {"original_intent": "request", "olympus": {
                         "schema_version": "1.2", "initiative": True, "generated_subtask": True,
                         "capabilities": ["research.web_search"], "lead_owner": "research_learning_owner",
                         "mission_id": "mission-1"}}):
            with self.assertRaises(ContractError):
                adapter.prepare_create("Request", body, assignee="olympus-athena", idempotency_key="key")


    def test_invalid_body_values_fail_at_adapter_boundary(self):
        adapter = NativeKanban("approved-board")
        original = {"olympus": {"schema_version": "1.2", "initiative": True, "generated_subtask": False,
                               "capabilities": ["research.web_search"], "lead_owner": "research_learning_owner",
                               "mission_id": None}, "original_intent": "Request"}
        for field, value in (("lead_owner", []), ("initiative", 1), ("capabilities", "research.web_search")):
            body = json.loads(json.dumps(original))
            body["olympus"][field] = value
            with self.assertRaises(ContractError):
                adapter.prepare_create("Request", body, assignee="olympus-athena", idempotency_key="key")
        for value in ("x" * 16001, "bad\x00text", "bad\ud800text"):
            body = dict(original, original_intent=value)
            with self.assertRaises(ContractError):
                adapter.prepare_create("Request", body, assignee="olympus-athena", idempotency_key="key")


if __name__ == "__main__":
    unittest.main()
