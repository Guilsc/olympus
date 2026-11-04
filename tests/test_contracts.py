import copy
import json
from pathlib import Path
import unittest

from olympus.contracts import ContractError, DOMAIN_OWNERS, ExecutionRequest, validate_governance


ROOT = Path(__file__).resolve().parents[1]


class ContractTests(unittest.TestCase):
    def envelope(self):
        return {"schema_version": "1.2", "mission_id": "mission-1", "task_id": "task-1",
                "owner": "professional_delivery_owner", "capability": "professional.business_prospecting",
                "target": "approved-deliverable", "mode": "direct", "payload": {"context": ["source"]},
                "requested_route": {"provider": None, "model": None}}

    def test_runtime_contract_matches_published_schema_and_is_immutable(self):
        schema = json.loads((ROOT / "config/runtime/execution.schema.json").read_text())
        data = self.envelope()
        self.assertEqual(set(schema["required"]), set(data))
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(set(schema["properties"]["owner"]["enum"]), set(DOMAIN_OWNERS))
        request = ExecutionRequest.parse(data)
        data["payload"]["context"].append("model-mutated")
        request.payload["context"].append("caller-mutated")
        self.assertEqual(request.payload, {"context": ["source"]})
        self.assertIsNone(request.requested_model)

    def test_malformed_or_forged_contracts_are_rejected(self):
        for key, value in [("authority", "approved"), ("owner", "Apollo"), ("payload", []),
                           ("requested_route", {"provider": "unapproved", "model": None, "key": "secret"}),
                           ("schema_version", "1.1"), ("mission_id", "x\n"), ("payload", {"x": float("nan")})]:
            data = copy.deepcopy(self.envelope())
            data[key] = value
            with self.subTest(key=key), self.assertRaises(ContractError):
                ExecutionRequest.parse(data)

    def test_governor_output_remains_exact_and_is_not_an_execution_grant(self):
        self.assertEqual(validate_governance({"decision": "proceed", "reason": "Within scope", "next_owner": "orchestrator"}), "proceed")
        for output in [{"decision": "proceed", "reason": "Allowed", "next_owner": None},
                       {"decision": "stop", "reason": "Stop", "next_owner": "orchestrator"},
                       {"decision": "proceed", "reason": "Allowed", "next_owner": "orchestrator", "grant": True}]:
            with self.assertRaises(ContractError):
                validate_governance(output)


if __name__ == "__main__":
    unittest.main()
