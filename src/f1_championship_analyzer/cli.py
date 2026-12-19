"""Command-line interface for the ``f1cli`` command.

``f1cli`` works with subcommands. Each command lives in its own
function that registers its parser and sets ``run`` to the function
that does the work; add the registering function to :data:`COMMANDS`
in the pull request of the command.

A command's ``run`` function receives the loaded data (an
:class:`~f1_championship_analyzer.loader.F1Data`) and the parsed
arguments, and returns the exit code.
"""

import argparse
import sys
from collections.abc import Callable, Sequence

from f1_championship_analyzer import __version__
from f1_championship_analyzer.loader import DataError, load_data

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

    With no command, print the help without loading any data.

    Args:
        argv: Arguments without the program name; ``None`` reads ``sys.argv``.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    run = getattr(args, "run", None)
    if run is None:
        parser.print_help()
        return 0
    try:
        data = load_data()
    except DataError as error:
        print(f"f1cli: error: {error}", file=sys.stderr)
        return 1
    return run(data, args)
