"""Command-line interface for the ``f1cli`` command.

``f1cli`` works with subcommands. Each command lives in its own
function that registers its parser; add that function to
:data:`COMMANDS` in the pull request of the command.
"""

import argparse
from collections.abc import Callable, Sequence

from f1_championship_analyzer import __version__

COMMANDS: list[Callable[..., None]] = []
"""Each command adds a function here that registers its own parser."""


def build_parser() -> argparse.ArgumentParser:
    """Create the top-level argument parser for ``f1cli``."""
    parser = argparse.ArgumentParser(
        prog="f1cli",
        description="Analyse Formula 1 championships from local CSV data.",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    subparsers = parser.add_subparsers(
        title="commands", dest="command", metavar="<command>"
    )
    for register in COMMANDS:
        register(subparsers)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line and return the process exit code.

    Args:
        argv: Arguments without the program name; ``None`` reads ``sys.argv``.
    """
    parser = build_parser()
    parser.parse_args(argv)
    parser.print_help()
    return 0
