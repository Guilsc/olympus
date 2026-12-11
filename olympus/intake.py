"""Proportional Council selection and normalized native-card intake.

This is a host-facing contract, not a parser for undocumented Hermes event payloads.
No native board, provider, gateway or external API is accessed here.
"""

import hashlib

from .contracts import ContractError, DOMAIN_OWNERS, ROLES, identifier


class Council:
    roles = ROLES

    def __init__(self, registry):
        self.registry = registry

    def triage(self, capabilities, lead_owner):
        if not isinstance(capabilities, list) or not 1 <= len(capabilities) <= 32:
            raise ContractError("A bounded capability list is required")
        owners = set()
        for key in capabilities:
            entry = self.registry.get(identifier(key))
            if entry.owner:
                owners.add(entry.owner)
        if lead_owner not in DOMAIN_OWNERS or lead_owner not in owners:
            raise ContractError("Lead must own a requested domain capability")
        participants = owners | ({"orchestrator"} if len(owners) > 1 else set())
        return {"lead_owner": lead_owner, "participants": sorted(participants),
                "planning_mode": "council" if len(owners) > 1 else "direct"}


class NativeCardIntake:
    """Trusted adapters normalize authenticated native cards before calling consume."""

    def __init__(self, room, council):
        self.room, self.council = room, council

    def consume(self, event, *, authenticated=False):
        if authenticated is not True:
            raise PermissionError("Authenticated native ingress attestation required")
        fields = {"schema_version", "board_id", "card_id", "kind", "initiative", "generated_subtask", "original_intent", "capabilities", "lead_owner"}
        if not isinstance(event, dict) or set(event) != fields or event["schema_version"] != "1.2":
            raise ContractError("Invalid normalized card envelope")
        board, card = identifier(event["board_id"]), identifier(event["card_id"])
        if len(board + "/" + card) > 256:
            raise ContractError("Task reference exceeds ledger limit")
        if type(event["initiative"]) is not bool or type(event["generated_subtask"]) is not bool:
            raise ContractError("Explicit initiative/subtask classification required")
        if event["kind"] not in ("created", "moved_to_planning"):
            raise ContractError("Unsupported intake transition")
        if event["generated_subtask"] or not event["initiative"]:
            return None
        team = self.council.triage(event["capabilities"], event["lead_owner"])
        # Card identity, not delivery event identity, prevents created/moved loops.
        digest = hashlib.sha256((board + "\0" + card).encode()).hexdigest()
        source = "native-card:" + digest
        mission = self.room.intake(source, event["original_intent"], team["lead_owner"], team["participants"])
        self.room.link_task(mission["mission_id"], board + "/" + card, source + ":task-link")
        # If interrupted after intake, replay safely repairs the absent task link.
        return self.room.get(mission["mission_id"])
