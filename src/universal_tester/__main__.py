"""Command-line entry point for the repository scaffold."""

import argparse
from collections.abc import Sequence

from universal_tester import __version__


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="universal-tester",
        description=(
            "Universal Tester scaffold. "
            "Requirements planning and verification are future milestones."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.parse_args(argv)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
