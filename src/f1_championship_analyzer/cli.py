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
from f1_championship_analyzer.standings import (
    calculate_constructor_standings,
    calculate_driver_standings,
)


class UsageError(Exception):
    """A command-line value is not valid, for example an unknown id."""


def register_standings(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Register the championship standings command."""
    parser = subparsers.add_parser("standings", help="show season standings")
    parser.add_argument(
        "--season", type=int, required=True, help="Season of the championship"
    )
    parser.add_argument(
        "--by",
        choices=["drivers", "constructors"],
        required=True,
        help="Rank drivers or constructors",
    )
    parser.add_argument(
        "--top", type=int, metavar="N", help="Show only the first N positions"
    )
    parser.set_defaults(run=run_standings)


def run_standings(data: F1Data, args: argparse.Namespace) -> int:
    """Print the ranked drivers or constructors for the requested season."""
    if args.top is not None and args.top < 1:
        raise UsageError("--top must be positive")

    if args.by == "drivers":
        drivers = calculate_driver_standings(data.results, args.season)
        rows = [
            (entry.driver.full_name, entry.points, entry.wins)
            for entry in drivers
        ]
    else:
        teams = calculate_constructor_standings(data.results, args.season)
        rows = [(entry.team.name, entry.points, entry.wins) for entry in teams]

    if not rows:
        raise UsageError(f"no data for season {args.season}")

    rows = rows[: args.top]
    name_width = max(4, max(len(name) for name, _, _ in rows))
    print(f"{'Pos':>3}  {'Name':<{name_width}}  {'Points':>6}  {'Wins':>4}")
    for position, (name, points, wins) in enumerate(rows, start=1):
        print(f"{position:>3}  {name:<{name_width}}  {points:>6g}  {wins:>4}")
    return 0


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


COMMANDS: list[Callable[..., None]] = [
    register_standings,
]
"""Each command adds a function here that registers its own parser."""
