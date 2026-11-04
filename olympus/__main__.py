"""Local inspect/validation commands; never activate native execution implicitly."""

import argparse
from dataclasses import asdict
import json
import sys

from .contracts import ContractError, ExecutionRequest
from .registry import CapabilityRegistry


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m olympus")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("registry", help="Show the governed inventory, without invoking tools")
    check = commands.add_parser("check-envelope", help="Validate a host envelope without granting execution")
    check.add_argument("file")
    args = parser.parse_args(argv)
    try:
        if args.command == "registry":
            result = {"schema_version": "1.2", "native_execution_active": False,
                      "capabilities": [asdict(entry) for entry in CapabilityRegistry.load().entries]}
        else:
            with open(args.file, encoding="utf-8") as source:
                request = ExecutionRequest.parse(json.load(source))
            result = {"valid": True, "execution_authorized": False,
                      "mission_id": request.mission_id, "task_id": request.task_id,
                      "owner": request.owner, "capability": request.capability}
        print(json.dumps(result, indent=2))
        return 0
    except (ContractError, OSError, ValueError, RecursionError):
        print(json.dumps({"error": "Invalid or unreadable contract; no execution authorized"}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
