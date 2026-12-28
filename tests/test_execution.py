import copy
import unittest

from olympus.contracts import ContractError, ExecutionRequest
from olympus.execution import DispatchGate, PermissionDenied
from olympus.registry import CapabilityRegistry


REQUEST = {
    "schema_version": "1.2",
    "mission_id": "mission-1",
    "task_id": "task-1",
    "owner": "research_learning_owner",
    "capability": "research.web_search",
    "target": "approved-evidence-query",
    "mode": "direct",
    "payload": {"query": "bounded question"},
    "requested_route": {"provider": None, "model": None},
}


class ExecutionTests(unittest.TestCase):
    def test_owner_execution_requires_a_host_issued_grant(self):
        calls = []
        registry = CapabilityRegistry.load()
        gate = DispatchGate(
            registry,
            {"research.web_search": lambda request: calls.append(request.target) or {"text": "fixture evidence"}},
            authorize=lambda principal, request: principal == "research_learning_owner",
        )
        request = ExecutionRequest.parse(REQUEST)
        grant = gate.issue("research_learning_owner", request)
        result = gate.execute("research_learning_owner", grant)
        self.assertEqual(result["output"], {"text": "fixture evidence"})
        self.assertEqual(calls, ["approved-evidence-query"])
        self.assertEqual(result["routing"]["observed_model"], None)
        self.assertEqual(result["status"], "completed")
        with self.assertRaises(PermissionDenied):
            gate.execute("research_learning_owner", grant)
        self.assertEqual(len(calls), 1)

    def test_cross_realm_and_forged_grants_never_invoke_adapter(self):
        calls = []
        gate = DispatchGate(CapabilityRegistry.load(), {"research.web_search": lambda request: calls.append(1)}, authorize=lambda principal, request: True)
        data = copy.deepcopy(REQUEST)
        data["owner"] = "professional_delivery_owner"
        with self.assertRaises(PermissionDenied):
            gate.issue("professional_delivery_owner", ExecutionRequest.parse(data))
        with self.assertRaises(PermissionDenied):
            gate.execute("research_learning_owner", "model-invented-token")
        with self.assertRaises(PermissionDenied):
            gate.issue("secret-untrusted-identity", ExecutionRequest.parse(REQUEST))
        self.assertEqual(calls, [])
        self.assertNotIn("secret-untrusted-identity", str(gate.audit))
        self.assertNotIn("bounded question", str(gate.audit))

    def test_expiry_revocation_cancellation_and_executor_identity(self):
        now, authority, calls = [0.0], [True], []
        gate = DispatchGate(CapabilityRegistry.load(), {"research.web_search": lambda request: calls.append(1)}, authorize=lambda principal, request: authority[0], clock=lambda: now[0])
        request = ExecutionRequest.parse(REQUEST)
        token = gate.issue("research_learning_owner", request, ttl=1)
        with self.assertRaises(PermissionDenied):
            gate.execute("professional_delivery_owner", token)
        now[0] = 1
        with self.assertRaises(PermissionDenied):
            gate.execute("research_learning_owner", token)
        token = gate.issue("research_learning_owner", request)
        authority[0] = False
        with self.assertRaises(PermissionDenied):
            gate.execute("research_learning_owner", token)
        authority[0] = True
        token = gate.issue("research_learning_owner", request)
        self.assertTrue(gate.cancel(token))
        with self.assertRaises(PermissionDenied):
            gate.execute("research_learning_owner", token)
        self.assertEqual(calls, [])

    def test_orchestrated_admission_and_trusted_model_provenance(self):
        from olympus.execution import AdapterResult
        data = copy.deepcopy(REQUEST)
        data["mode"] = "orchestrated"
        data["requested_route"] = {"provider": "native-resolver", "model": "authorized-route"}
        gate = DispatchGate(CapabilityRegistry.load(), {"research.web_search": lambda request: AdapterResult("fixture", "fixture-provider", "resolved-fixture", "fixture-provider", "observed-fixture")}, authorize=lambda principal, request: True)
        request = ExecutionRequest.parse(data)
        with self.assertRaises(PermissionDenied):
            gate.issue("orchestrator", request, governance={"decision": "stop", "reason": "Denied", "next_owner": None})
        token = gate.issue("orchestrator", request, governance={"decision": "proceed", "reason": "Within scope", "next_owner": "orchestrator"})
        result = gate.execute("research_learning_owner", token)
        self.assertEqual(result["routing"]["requested_model"], "authorized-route")
        self.assertEqual(result["routing"]["resolved_model"], "resolved-fixture")
        self.assertEqual(result["routing"]["observed_model"], "observed-fixture")

    def test_adapter_failure_is_sanitized_and_not_retried(self):
        from olympus.execution import ExecutionFailed
        calls = []
        def fail(request):
            calls.append(1)
            raise RuntimeError("provider-secret-not-for-logs")
        gate = DispatchGate(CapabilityRegistry.load(), {"research.web_search": fail}, authorize=lambda principal, request: True)
        token = gate.issue("research_learning_owner", ExecutionRequest.parse(REQUEST))
        with self.assertRaises(ExecutionFailed) as caught:
            gate.execute("research_learning_owner", token)
        self.assertNotIn("provider-secret", str(caught.exception))
        self.assertNotIn("provider-secret", str(gate.audit))
        with self.assertRaises(PermissionDenied):
            gate.execute("research_learning_owner", token)
        self.assertEqual(calls, [1])

    def test_registry_rejects_duplicate_ownership_and_foundation_disguise(self):
        import json
        from pathlib import Path
        document = json.loads((Path(__file__).resolve().parents[1] / "config/runtime/capabilities.json").read_text())
        duplicate = copy.deepcopy(document)
        row = copy.deepcopy(duplicate["capabilities"][1])
        row.update(id="other.web_search", owner="professional_delivery_owner", allowed_roles=["professional_delivery_owner"])
        duplicate["capabilities"].append(row)
        with self.assertRaises(ContractError):
            CapabilityRegistry(duplicate)
        document["capabilities"][0]["classification"] = "foundation"
        with self.assertRaises(ContractError):
            CapabilityRegistry(document)

    def test_contract_rejects_unknown_authority_fields_and_aliases(self):
        for field, value in [("authority", "approved"), ("owner", "Athena"), ("schema_version", "1.1")]:
            data = copy.deepcopy(REQUEST)
            data[field] = value
            with self.subTest(field=field), self.assertRaises(ContractError):
                ExecutionRequest.parse(data)


if __name__ == "__main__":
    unittest.main()
