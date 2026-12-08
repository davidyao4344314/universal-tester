"""Command-line entry points for planning, inspection, and verification."""

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from universal_tester import __version__
from universal_tester.inspection import inspect_project
from universal_tester.publication import publish_json
from universal_tester.scenarios import draft
from universal_tester.verification import verify


class ArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(3, f"{self.prog}: error: {message}\n")


def main(argv: Sequence[str] | None = None) -> int:
    parser = ArgumentParser(
        prog="universal-tester",
        description="Draft independent CLI scenarios from explicit Markdown cases.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command")
    plan = commands.add_parser("plan", help="Draft scenarios without inspecting or running a target.")
    plan.add_argument("--requirements", type=Path, required=True)
    plan.add_argument("--out", type=Path, required=True)
    inspect = commands.add_parser("inspect", help="List candidate launch commands and dependencies.")
    inspect.add_argument("--project", type=Path, required=True)
    verification = commands.add_parser("verify", help="Validate a plan and check the offline precondition.")
    verification.add_argument("--project", type=Path, required=True)
    verification.add_argument("--requirements", type=Path, required=True)
    verification.add_argument("--scenarios", type=Path, required=True)
    verification.add_argument("--report", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "plan":
        try:
            publish_json(args.out, draft(args.requirements))
        except (OSError, ValueError) as exc:
            parser.exit(3, f"{exc}\n")
    elif args.command == "inspect":
        try:
            print(json.dumps(inspect_project(args.project), indent=2))
        except (OSError, ValueError) as exc:
            parser.exit(3, f"{exc}\n")
    elif args.command == "verify":
        try:
            return verify(args.project, args.requirements, args.scenarios, args.report)
        except (OSError, ValueError) as exc:
            parser.exit(3, f"{exc}\n")
    else:
        parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
