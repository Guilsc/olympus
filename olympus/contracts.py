"""Versioned execution envelopes, separate from legacy model-output schemas."""

from dataclasses import dataclass
import json
import re

DOMAIN_OWNERS = (
    "professional_delivery_owner", "research_learning_owner", "personal_life_owner",
    "systems_automation_owner", "experimentation_owner", "creative_media_owner",
)
ROLES = ("governor", "orchestrator", *DOMAIN_OWNERS)
IDENTIFIER = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,127}\Z")


class ContractError(ValueError):
    """Malformed input; errors deliberately omit untrusted values."""


def identifier(value):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
        raise ContractError("Invalid identifier")
    return value


def validate_governance(value):
    if not isinstance(value, dict) or set(value) != {"decision", "reason", "next_owner"}:
        raise ContractError("Invalid legacy Governor output")
    if value["decision"] not in ("proceed", "stop", "clarify"):
        raise ContractError("Invalid governance decision")
    if not isinstance(value["reason"], str) or not value["reason"].strip():
        raise ContractError("Missing governance reason")
    expected = "orchestrator" if value["decision"] == "proceed" else None
    if value["next_owner"] != expected:
        raise ContractError("Inconsistent governance handoff")
    return value["decision"]


@dataclass(frozen=True)
class ExecutionRequest:
    mission_id: str
    task_id: str
    owner: str
    capability: str
    target: str
    mode: str
    payload_json: str
    requested_provider: str | None
    requested_model: str | None

    @classmethod
    def parse(cls, value):
        fields = {"schema_version", "mission_id", "task_id", "owner", "capability", "target", "mode", "payload", "requested_route"}
        if not isinstance(value, dict) or set(value) != fields or value["schema_version"] != "1.2":
            raise ContractError("Invalid execution envelope fields or version")
        for name in ("mission_id", "task_id", "capability"):
            identifier(value[name])
        if value["owner"] not in DOMAIN_OWNERS or value["mode"] not in ("direct", "orchestrated"):
            raise ContractError("Unknown owner or admission mode")
        if not isinstance(value["target"], str) or not value["target"].strip() or len(value["target"]) > 2048:
            raise ContractError("Invalid target scope")
        if not isinstance(value["payload"], dict):
            raise ContractError("Payload must be an object")
        route = value["requested_route"]
        if not isinstance(route, dict) or set(route) != {"provider", "model"}:
            raise ContractError("Invalid requested route")
        for item in route.values():
            if item is not None and (not isinstance(item, str) or not item.strip() or len(item) > 256):
                raise ContractError("Invalid route identifier")
        try:
            payload_json = json.dumps(value["payload"], allow_nan=False, sort_keys=True, separators=(",", ":"))
        except (ValueError, TypeError, RecursionError):
            raise ContractError("Payload must be finite JSON") from None
        if len(payload_json.encode()) > 65536:
            raise ContractError("Payload exceeds execution limit")
        return cls(value["mission_id"], value["task_id"], value["owner"], value["capability"], value["target"], value["mode"], payload_json, route["provider"], route["model"])

    @property
    def payload(self):
        return json.loads(self.payload_json)
