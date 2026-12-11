"""Trusted-host preparation for Hermes 0.22.7's public Kanban CLI.

No database access, polling, dispatch, or write execution. See NATIVE_CHANNELS.md.
"""

import json
import re
import subprocess

from .contracts import ContractError, DOMAIN_OWNERS, identifier
from .hermes_runtime import PROFILES


def _body(value):
    if (not isinstance(value, dict) or set(value) != {"olympus", "original_intent"}
            or not isinstance(value["original_intent"], str)
            or not value["original_intent"].strip() or len(value["original_intent"]) > 16000
            or "\x00" in value["original_intent"]):
        raise ContractError("Explicit Olympus body and original intent required")
    try:
        value["original_intent"].encode("utf-8")
    except UnicodeEncodeError:
        raise ContractError("Original intent must be UTF-8 encodable") from None
    meta = value["olympus"]
    fields = {"schema_version", "initiative", "generated_subtask", "capabilities", "lead_owner", "mission_id"}
    if (not isinstance(meta, dict) or set(meta) != fields or meta["schema_version"] != "1.2"
            or type(meta["initiative"]) is not bool or type(meta["generated_subtask"]) is not bool
            or meta["initiative"] == meta["generated_subtask"]
            or meta["lead_owner"] not in DOMAIN_OWNERS
            or not isinstance(meta["capabilities"], list) or not 1 <= len(meta["capabilities"]) <= 32):
        raise ContractError("Invalid explicit Olympus classification")
    for capability in meta["capabilities"]:
        identifier(capability)
    if meta["generated_subtask"]:
        identifier(meta["mission_id"])
    elif meta["mission_id"] is not None:
        raise ContractError("Initiative cannot inherit a mission")
    return value


class NativeKanbanError(RuntimeError):
    """Native CLI failed; command output is deliberately not disclosed."""


class NativeKanban:
    def __init__(self, board, *, runner=subprocess.run):
        if not isinstance(board, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", board):
            raise ContractError("Explicit canonical board slug required")
        self.board, self.runner = board, runner

    def show(self, task_id):
        argv = ["/opt/hermes/bin/hermes", "kanban", "--board", self.board, "show", identifier(task_id), "--json"]
        try:
            result = self.runner(argv, capture_output=True, text=True, timeout=30, check=False)
        except (OSError, subprocess.SubprocessError):
            raise NativeKanbanError("Native Kanban read failed") from None
        if result.returncode != 0:
            raise NativeKanbanError("Native Kanban read failed")
        try:
            data = json.loads(result.stdout)
        except (TypeError, ValueError):
            raise NativeKanbanError("Invalid native Kanban JSON") from None
        if (not isinstance(data, dict) or not isinstance(data.get("task"), dict)
                or data["task"].get("id") != task_id
                or any(not isinstance(data.get(key), list)
                       for key in ("parents", "children", "comments", "events", "runs"))):
            raise NativeKanbanError("Invalid native Kanban show envelope")
        return data

    def prepare_create(self, title, body, *, assignee, parents=(), idempotency_key):
        """Return argv/stdin only: blocked creation can still inherit model-waking subscriptions."""
        body = _body(body)
        expected_owner = PROFILES[body["olympus"]["lead_owner"]]
        allowed = {expected_owner} if body["olympus"]["generated_subtask"] else {expected_owner, "olympus-hermes"}
        if not isinstance(assignee, str) or assignee not in allowed:
            raise ContractError("Native task assignee differs from its canonical owner")
        if not isinstance(title, str) or not title.strip() or len(title) > 2048:
            raise ContractError("Bounded native task title required")
        if not isinstance(parents, (list, tuple)) or len(parents) > 32:
            raise ContractError("Bounded dependency list required")
        for parent in parents:
            identifier(parent)
        if len(set(parents)) != len(parents):
            raise ContractError("Duplicate dependency")
        if bool(parents) != body["olympus"]["generated_subtask"]:
            raise ContractError("Generated subtasks require dependencies; initiatives must be roots")
        argv = ["/opt/hermes/bin/hermes", "kanban", "--board", self.board, "create", "--body-file", "-",
                "--assignee", identifier(assignee), "--created-by", "olympus-host",
                "--workspace", "scratch", "--initial-status", "blocked", "--completion-contract", "local-only",
                "--idempotency-key", identifier(idempotency_key)]
        for parent in parents:
            argv.extend(["--parent", parent])
        return {"argv": argv + ["--json", "--", title],
                "input": json.dumps(body, ensure_ascii=False, allow_nan=False)}

    def consume(self, task_id, intake, *, authenticated=False):
        """Host attests sender, board scope AND body classification/provenance, not the model."""
        if authenticated is not True:
            raise PermissionError("Authenticated native ingress attestation required")
        native = self.show(task_id)
        try:
            body = _body(json.loads(native["task"].get("body")))
        except (TypeError, ValueError):
            raise ContractError("Invalid explicit Olympus card body") from None
        meta = body["olympus"]
        return intake.consume({
            "schema_version": "1.2", "board_id": self.board, "card_id": task_id,
            "kind": "created", "initiative": meta["initiative"],
            "generated_subtask": meta["generated_subtask"],
            "original_intent": body["original_intent"], "capabilities": meta["capabilities"],
            "lead_owner": meta["lead_owner"],
        }, authenticated=True)
