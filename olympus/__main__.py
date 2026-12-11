"""Local inspect/validation commands; never activate native execution implicitly."""

import argparse
from dataclasses import asdict
import json
import sys

from pathlib import Path

from .contracts import ContractError, ExecutionRequest
from .intake import Council
from .planning import PlanningRoom
from .registry import CapabilityRegistry


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m olympus")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("registry", help="Show the governed inventory, without invoking tools")
    check = commands.add_parser("check-envelope", help="Validate a host envelope without granting execution")
    check.add_argument("file")
    plan = commands.add_parser("plan", help="Persist a local initiative; does not authenticate native ingress or execute tasks")
    plan.add_argument("--ledger", required=True)
    plan.add_argument("--source-id", required=True)
    plan.add_argument("--intent-file", required=True)
    plan.add_argument("--lead-owner", required=True)
    plan.add_argument("--capability", action="append", required=True)
    mission = commands.add_parser("mission", help="Read an existing dedicated mission ledger")
    mission.add_argument("--ledger", required=True)
    mission.add_argument("--mission-id", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "registry":
            result = {"schema_version": "1.2", "native_execution_active": False,
                      "capabilities": [asdict(entry) for entry in CapabilityRegistry.load().entries]}
        elif args.command == "check-envelope":
            with open(args.file, encoding="utf-8") as source:
                request = ExecutionRequest.parse(json.load(source))
            result = {"valid": True, "execution_authorized": False,
                      "mission_id": request.mission_id, "task_id": request.task_id,
                      "owner": request.owner, "capability": request.capability}
        elif args.command == "plan":
            team = Council(CapabilityRegistry.load()).triage(args.capability, args.lead_owner)
            intent = Path(args.intent_file).read_text(encoding="utf-8")
            with PlanningRoom(args.ledger) as room:
                snapshot = room.intake(args.source_id, intent, team["lead_owner"], team["participants"])
            result = {"native_execution_active": False, "mission": snapshot}
        else:
            if not Path(args.ledger).is_file():
                raise ValueError("Missing mission ledger")
            with PlanningRoom(args.ledger) as room:
                snapshot = room.get(args.mission_id)
            result = {"native_execution_active": False, "mission": snapshot}
        print(json.dumps(result, indent=2))
        return 0
    except (ContractError, OSError, ValueError, RecursionError):
        print(json.dumps({"error": "Invalid or unreadable contract; no execution authorized"}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
