"""Command-line interface for the ``f1cli`` command.

``f1cli`` works with subcommands. Each command lives in its own
function that registers its parser and sets ``run`` to the function
that does the work; add the registering function to :data:`COMMANDS`
in the pull request of the command.

A command's ``run`` function receives the loaded data (an
:class:`~f1_championship_analyzer.loader.F1Data`) and the parsed
arguments, and returns the exit code. A command that gets a value it
cannot use raises :class:`UsageError`; ``main`` prints the message and
exits with code 2, like ``argparse`` does for a bad flag.
"""

import argparse
import sys
from collections.abc import Callable, Sequence

from f1_championship_analyzer import __version__
from f1_championship_analyzer.loader import DataError, F1Data, load_data
from f1_championship_analyzer.models import Driver

COMMANDS: list[Callable[..., None]] = []
"""Each command adds a function here that registers its own parser."""


class UsageError(Exception):
    """A command-line value is not valid, for example an unknown id."""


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
    try:
        return run(data, args)
    except UsageError as error:
        print(f"f1cli: error: {error}", file=sys.stderr)
        return 2


def add_driver_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the shared way to name a driver: ``--id`` or ``--code``.

    Exactly one of them is required. A code is not unique (``VER`` is
    both Vergne and Verstappen), so a command that accepts ``--code``
    should also have a ``--season`` option and pass the arguments to
    :func:`find_driver`.
    """
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--id",
        type=int,
        help="driver id, as printed by f1cli drivers",
    )
    group.add_argument(
        "--code",
        help="three-letter driver code, such as VER "
        "(use --season, codes are not unique)",
    )


def find_driver(data: F1Data, args: argparse.Namespace) -> Driver:
    """Return the driver named by ``--id``, or ``--code`` and ``--season``.

    Raises:
        UsageError: If no driver matches, or if the code matches more
            than one driver and ``--season`` does not tell them apart.
    """
    if args.id is not None:
        if args.id not in data.drivers:
            raise UsageError(f"unknown driver id: {args.id}")
        return data.drivers[args.id]
    code = args.code.upper()
    matches = [d for d in data.drivers.values() if d.code == code]
    season = getattr(args, "season", None)
    if season is not None:
        raced = {r.driver for r in data.results if r.race.season == season}
        matches = [d for d in matches if d in raced]
    if not matches:
        where = f" in season {season}" if season is not None else ""
        raise UsageError(f"no driver with code {code} found{where}")
    if len(matches) > 1:
        ids = ", ".join(str(d.driver_id) for d in matches)
        raise UsageError(
            f"code {code} matches several drivers (ids {ids}); "
            "use --id or add --season"
        )
    return matches[0]
