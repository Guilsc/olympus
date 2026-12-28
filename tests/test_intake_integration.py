import copy
import os
from pathlib import Path
import tempfile
import unittest

from olympus.contracts import ContractError, ExecutionRequest
from olympus.execution import DispatchGate, ExecutionFailed
from olympus.intake import Council, NativeCardIntake
from olympus.planning import PlanningRoom
from olympus.registry import CapabilityRegistry


CARD = {
    "schema_version": "1.2", "board_id": "fixture-board", "card_id": "fixture-card",
    "kind": "created", "initiative": True, "generated_subtask": False,
    "original_intent": "Prepare an evidence-backed professional review",
    "capabilities": ["professional.business_prospecting", "research.web_search"],
    "lead_owner": "professional_delivery_owner",
}


class IntakeIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR'))
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "missions.sqlite3"
        self.registry = CapabilityRegistry.load()

    def test_selective_intake_replay_and_generated_subtask_protection(self):
        council = Council(self.registry)
        self.assertEqual(len(council.roles), 8)
        self.assertEqual(council.triage(["research.web_search"], "research_learning_owner")["participants"], ["research_learning_owner"])
        with PlanningRoom(self.path) as room:
            intake = NativeCardIntake(room, council)
            with self.assertRaises(PermissionError):
                intake.consume(CARD)
            for key, value in [("generated_subtask", True), ("initiative", False)]:
                ignored = copy.deepcopy(CARD)
                ignored[key] = value
                self.assertIsNone(intake.consume(ignored, authenticated=True))
            mission = intake.consume(CARD, authenticated=True)
            self.assertEqual(mission["participants"], ["orchestrator", "professional_delivery_owner", "research_learning_owner"])
            self.assertEqual(mission["task_ids"], ["fixture-board/fixture-card"])
            before = room.events(mission["mission_id"])
        with PlanningRoom(self.path) as room:
            intake = NativeCardIntake(room, council)
            moved = dict(CARD, kind="moved_to_planning")
            self.assertEqual(intake.consume(moved, authenticated=True), mission)
            self.assertEqual(room.events(mission["mission_id"]), before)
            changed = dict(CARD, original_intent="Silently changed original intent")
            with self.assertRaises(ValueError):
                intake.consume(changed, authenticated=True)
            with self.assertRaises(ContractError):
                council.triage(["research.web_search"], "Apollo")

    def test_two_owner_dispatch_handoffs_and_access_audit_survive_reopen(self):
        calls = []
        with PlanningRoom(self.path) as room:
            mission = NativeCardIntake(room, Council(self.registry)).consume(CARD, authenticated=True)
            mid = mission["mission_id"]
            room.update_plan(mid, "orchestrator", "Research then prepare review", "fixture-plan")
            room.approve(mid, "fixture-human", "plan version 1; local fixture handlers only", "fixture-approval", authenticated=True)
            def policy(principal, request):
                snapshot = room.get(request.mission_id)
                return principal in snapshot["participants"] and request.owner in snapshot["participants"] and request.target == "fixture-only"
            def handler(request):
                calls.append(request.owner)
                return {"text": "Explicit local fixture output"}
            gate = DispatchGate(self.registry, {"research.web_search": handler, "professional.business_prospecting": handler}, authorize=policy, audit_sink=room.capture_access)
            for owner, capability in [("research_learning_owner", "research.web_search"), ("professional_delivery_owner", "professional.business_prospecting")]:
                task = "fixture-" + owner
                room.record_handoff(mid, "orchestrator", owner, task, task + ":handoff")
                request = ExecutionRequest.parse({"schema_version": "1.2", "mission_id": mid, "task_id": task, "owner": owner,
                    "capability": capability, "target": "fixture-only", "mode": "orchestrated", "payload": {},
                    "requested_route": {"provider": None, "model": None}})
                token = gate.issue("orchestrator", request, governance={"decision": "proceed", "reason": "Local fixture scope", "next_owner": "orchestrator"})
                output = gate.execute(owner, token)
                self.assertIsNone(output["routing"]["observed_model"])
                room.contribute(mid, owner, output["output"]["text"], task + ":contribution")
            with self.assertRaises(ValueError):
                room.record_handoff(mid, "research_learning_owner", "professional_delivery_owner", "bypass", "bypass-event")
            events = room.events(mid)
            self.assertEqual([e["payload"]["status"] for e in events if e["kind"] == "access"], ["granted", "started", "completed", "granted", "started", "completed"])
            self.assertNotIn("Explicit local fixture output", str([e for e in events if e["kind"] == "access"]))
        with PlanningRoom(self.path) as room:
            self.assertEqual(room.events(mid), events)
            self.assertEqual(room.get(mid)["original_intent"], CARD["original_intent"])
        self.assertEqual(calls, ["research_learning_owner", "professional_delivery_owner"])

    def test_unavailable_audit_sink_denies_before_an_adapter_effect(self):
        calls = []
        def unavailable(event):
            raise OSError("sensitive-internal-location")
        gate = DispatchGate(self.registry, {"research.web_search": lambda request: calls.append(1)}, authorize=lambda principal, request: True, audit_sink=unavailable)
        request = ExecutionRequest.parse({"schema_version": "1.2", "mission_id": "fixture-mission", "task_id": "fixture-task", "owner": "research_learning_owner",
            "capability": "research.web_search", "target": "fixture-only", "mode": "direct", "payload": {},
            "requested_route": {"provider": None, "model": None}})
        with self.assertRaises(ExecutionFailed) as caught:
            gate.issue("research_learning_owner", request)
        self.assertNotIn("sensitive", str(caught.exception))
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
