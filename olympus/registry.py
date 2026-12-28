"""Fail-closed inventory with one owner per domain resource."""

from dataclasses import dataclass
import json
from pathlib import Path
from types import MappingProxyType

from .contracts import ContractError, DOMAIN_OWNERS, ROLES, identifier


@dataclass(frozen=True)
class Capability:
    id: str
    classification: str
    owner: str | None
    kind: str
    resource: str
    scope: str
    allowed_roles: tuple[str, ...]


class CapabilityRegistry:
    def __init__(self, document):
        if not isinstance(document, dict) or set(document) != {"schema_version", "activation", "capabilities"}:
            raise ContractError("Invalid capability registry")
        if document["schema_version"] != "1.2" or document["activation"] != "host_adapter_required":
            raise ContractError("Unsupported registry version or activation")
        rows = document["capabilities"]
        if not isinstance(rows, list) or not rows:
            raise ContractError("Empty capability inventory")
        entries, resources = {}, set()
        fields = {"id", "classification", "owner", "kind", "resource", "scope", "allowed_roles"}
        for row in rows:
            if not isinstance(row, dict) or set(row) != fields:
                raise ContractError("Invalid capability fields")
            key = identifier(row["id"])
            if key in entries:
                raise ContractError("Duplicate capability identifier")
            if row["kind"] not in ("native_tool", "native_skill", "mcp_tool", "external_connector", "runtime_adapter"):
                raise ContractError("Unknown capability kind")
            for field in ("resource", "scope"):
                if not isinstance(row[field], str) or not row[field].strip() or len(row[field]) > 256:
                    raise ContractError("Missing resource or scope")
            resource = (row["kind"], row["resource"])
            if resource in resources:
                raise ContractError("Resource has multiple capability entries")
            roles = row["allowed_roles"]
            if not isinstance(roles, list) or not roles or any(not isinstance(r, str) or r not in ROLES for r in roles) or len(set(roles)) != len(roles):
                raise ContractError("Invalid capability role grants")
            if row["classification"] == "domain":
                if row["owner"] not in DOMAIN_OWNERS or roles != [row["owner"]]:
                    raise ContractError("Domain capability must have exactly one matching owner")
            elif row["classification"] == "foundation":
                if row["owner"] is not None:
                    raise ContractError("Foundation capability cannot disguise a domain owner")
            else:
                raise ContractError("Unknown capability classification")
            entries[key] = Capability(key, row["classification"], row["owner"], row["kind"], row["resource"], row["scope"], tuple(roles))
            resources.add(resource)
        self._entries = MappingProxyType(entries)

    @classmethod
    def load(cls, path=None):
        path = Path(path) if path else Path(__file__).resolve().parents[1] / "config/runtime/capabilities.json"
        return cls(json.loads(path.read_text(encoding="utf-8")))

    @property
    def entries(self):
        return tuple(self._entries.values())

    def get(self, capability_id):
        try:
            return self._entries[capability_id]
        except (KeyError, TypeError):
            raise ContractError("Unregistered capability") from None

    def permits(self, role, capability_id):
        return role in self.get(capability_id).allowed_roles
