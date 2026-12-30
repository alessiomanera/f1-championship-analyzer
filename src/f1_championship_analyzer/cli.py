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

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Sequence

from f1_championship_analyzer import __version__
from f1_championship_analyzer.analytics import (
    get_driver_career,
    get_driver_metrics,
    get_team_career,
)
from f1_championship_analyzer.classification import (
    find_race,
    get_classification,
    get_qualifying_order,
)
from f1_championship_analyzer.loader import DataError, F1Data, load_data
from f1_championship_analyzer.models import Driver, RaceResult
from f1_championship_analyzer.standings import (
    calculate_constructor_standings,
    calculate_driver_standings,
)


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


def register_drivers(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register the driver list command."""
    parser = subparsers.add_parser(
        "drivers", help="list drivers and their ids"
    )
    parser.add_argument(
        "--season", type=int, help="show drivers with a result in this season"
    )
    parser.set_defaults(run=run_drivers)


def run_drivers(data: F1Data, args: argparse.Namespace) -> int:
    """Print drivers in last-name order, optionally for one season."""
    drivers = list(data.drivers.values())
    season = args.season
    if season is not None:
        if not any(race.season == season for race in data.races.values()):
            raise UsageError(f"no data for season {season}")
        raced = {
            result.driver
            for result in data.results
            if result.race.season == season
        }
        drivers = [driver for driver in drivers if driver in raced]

    for driver in sorted(
        drivers, key=lambda driver: driver.last_name.casefold()
    ):
        print(
            f"{driver.driver_id}  {driver.code}  {driver.full_name}  "
            f"{driver.nationality}"
        )
    return 0


def register_teams(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register the team list command."""
    parser = subparsers.add_parser("teams", help="list teams and their ids")
    parser.set_defaults(run=run_teams)


def run_teams(data: F1Data, _args: argparse.Namespace) -> int:
    """Print the id, name and nationality of each team."""
    for team in data.teams.values():
        print(f"{team.team_id}  {team.name}  {team.nationality}")
    return 0


def register_races(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register the race list command."""
    parser = subparsers.add_parser("races", help="list races in a season")
    parser.add_argument(
        "--season", type=int, required=True, help="season year"
    )
    parser.set_defaults(run=run_races)


def run_races(data: F1Data, args: argparse.Namespace) -> int:
    """Print a season's race weekends in round order."""
    season = args.season
    races = [race for race in data.races.values() if race.season == season]
    if not races:
        raise UsageError(f"no data for season {season}")

    for race in sorted(races, key=lambda race: race.round):
        sprint = "  [sprint]" if race.has_sprint else ""
        print(
            f"{race.round}  {race.name}  {race.date}  "
            f"{race.circuit.name}{sprint}"
        )
    return 0


UNFINISHED_SEASONS = frozenset({2026})
"""Seasons the data does not cover to the end, so they give no title."""


def register_driver(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register the driver season and career command."""
    parser = subparsers.add_parser(
        "driver", help="show one driver's season or career"
    )
    add_driver_arguments(parser)
    parser.add_argument(
        "--season",
        type=int,
        help="season year; without it, show the profile and career totals",
    )
    parser.set_defaults(run=run_driver)


def run_driver(data: F1Data, args: argparse.Namespace) -> int:
    """Print one driver's season, or their career without ``--season``."""
    season = args.season
    if season is None:
        return print_driver_career(data, find_driver(data, args))
    if not any(race.season == season for race in data.races.values()):
        raise UsageError(f"no data for season {season}")
    driver = find_driver(data, args)
    try:
        metrics = get_driver_metrics(data.results, driver.driver_id, season)
    except ValueError as error:
        raise UsageError(str(error)) from error

    average = metrics.average_finish
    print(f"{driver.full_name}, {season}")
    print(f"Races: {metrics.races}")
    print(f"Wins: {metrics.wins}")
    print(f"Podiums: {metrics.podiums}")
    print(f"DNFs: {metrics.dnfs}")
    print(f"Points: {metrics.points:g}")
    print(f"Average finish: {'-' if average is None else f'{average:.2f}'}")
    print(f"Win rate: {metrics.win_rate:.1f}%")
    print(f"Podium rate: {metrics.podium_rate:.1f}%")
    print(f"DNF rate: {metrics.dnf_rate:.1f}%")
    return 0


def print_driver_career(data: F1Data, driver: Driver) -> int:
    """Print a driver's profile and totals over every season."""
    try:
        career = get_driver_career(
            data.results, driver.driver_id, UNFINISHED_SEASONS
        )
    except ValueError as error:
        raise UsageError(str(error)) from error

    number = driver.permanent_number
    titles = str(len(career.titles))
    if career.titles:
        titles += f" ({', '.join(str(year) for year in career.titles)})"
    print(driver.full_name)
    print(f"Code: {driver.code}")
    print(f"Number: {'-' if number is None else number}")
    print(f"Date of birth: {driver.date_of_birth}")
    print(f"Nationality: {driver.nationality}")
    print(f"Seasons raced: {career.seasons}")
    print(f"Races: {career.races}")
    print(f"Wins: {career.wins}")
    print(f"Podiums: {career.podiums}")
    print(f"Fastest laps: {career.fastest_laps}")
    print(f"Points: {career.points:g}")
    print(f"Championship titles: {titles}")
    return 0


CONSTRUCTOR_NOTES = {
    2007: "McLaren was excluded from the official 2007 table; "
    "Ferrari is the champion.",
    2020: "Racing Point officially has 195 points after a 15-point "
    "penalty, so McLaren is third.",
}
"""Seasons whose official constructor table differs from the points sum."""


def register_standings(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register the championship standings command."""
    parser = subparsers.add_parser("standings", help="show season standings")
    parser.add_argument(
        "--season", type=int, required=True, help="season year"
    )
    parser.add_argument(
        "--by",
        choices=["drivers", "constructors"],
        required=True,
        help="rank drivers or constructors",
    )
    parser.add_argument(
        "--top", type=int, metavar="N", help="show only the first N positions"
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
    if args.by == "constructors" and args.season in CONSTRUCTOR_NOTES:
        print(f"Note: {CONSTRUCTOR_NOTES[args.season]}")
    return 0


TEAM_NOTES = {
    192: "BMW Sauber officially finished second in 2007, not third, "
    "because McLaren was excluded.",
    193: "Super Aguri officially finished ninth in 2007, not tenth, "
    "because McLaren was excluded.",
    197: "Spyker officially finished tenth in 2007, not eleventh, "
    "because McLaren was excluded.",
    208: "Racing Point officially finished fourth in 2020, not third, "
    "after a 15-point penalty.",
}
"""Teams whose official best position differs from the points sum."""


def register_team(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register the command that shows one team."""
    parser = subparsers.add_parser(
        "team", help="show one team's totals over all seasons"
    )
    parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="team id, as printed by f1cli teams",
    )
    parser.set_defaults(run=run_team)


def run_team(data: F1Data, args: argparse.Namespace) -> int:
    """Print one team's profile and totals over every season."""
    if args.id not in data.teams:
        raise UsageError(f"unknown team id: {args.id}")
    try:
        career = get_team_career(data.results, args.id)
    except ValueError as error:
        raise UsageError(str(error)) from error

    print(career.team.name)
    print(f"Nationality: {career.team.nationality}")
    print(f"Seasons raced: {career.seasons}")
    print(f"Races: {career.races}")
    print(f"Wins: {career.wins}")
    print(f"Podiums: {career.podiums}")
    print(f"Best championship position: {career.best_position}")
    if args.id in TEAM_NOTES:
        print(f"Note: {TEAM_NOTES[args.id]}")
    return 0


def register_race(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register the command that shows one Grand Prix.

    ``--sprint`` and ``--qualifying`` store a constant into the same
    ``session`` value, so at most one of them can be given and the
    race classification is the default.
    """
    parser = subparsers.add_parser(
        "race", help="show the classification of one Grand Prix"
    )
    parser.add_argument(
        "--season", type=int, required=True, help="season year"
    )
    parser.add_argument(
        "--round",
        type=int,
        required=True,
        help="round number, as listed by f1cli races",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--sprint",
        action="store_const",
        dest="session",
        const="sprint",
        help="show the sprint classification instead of the race",
    )
    group.add_argument(
        "--qualifying",
        action="store_const",
        dest="session",
        const="qualifying",
        help="show the qualifying order instead of the race",
    )
    parser.set_defaults(run=run_race, session="race")


def run_race(data: F1Data, args: argparse.Namespace) -> int:
    """Print the race, sprint or qualifying order of one Grand Prix."""
    season = args.season
    if not any(race.season == season for race in data.races.values()):
        raise UsageError(f"no data for season {season}")
    race = find_race(data.races.values(), season, args.round)
    if race is None:
        raise UsageError(f"no round {args.round} in season {season}")
    if args.session == "sprint" and not race.has_sprint:
        raise UsageError(f"the {race} had no sprint")

    print(f"{race}, {args.session}")
    if args.session == "qualifying":
        print_qualifying(get_qualifying_order(data.results, race))
    else:
        print_classification(
            get_classification(data.results, race, args.session)
        )
    return 0


def print_classification(results: list[RaceResult]) -> None:
    """Print position, driver, team, points and status of each result.

    A driver who was not classified gets ``NC`` instead of a number.
    """
    driver_width = max(6, *(len(r.driver.full_name) for r in results))
    team_width = max(4, *(len(r.team.name) for r in results))
    print(
        f"{'Pos':>3}  {'Driver':<{driver_width}}  "
        f"{'Team':<{team_width}}  {'Points':>6}  Status"
    )
    for result in results:
        place = str(result.position) if result.is_classified else "NC"
        print(
            f"{place:>3}  {result.driver.full_name:<{driver_width}}  "
            f"{result.team.name:<{team_width}}  {result.points:>6g}  "
            f"{result.status}"
        )


def print_qualifying(results: list[RaceResult]) -> None:
    """Print qualifying position, driver, team and last stage reached.

    A missing position or stage is printed as ``-``.
    """
    driver_width = max(6, *(len(r.driver.full_name) for r in results))
    team_width = max(4, *(len(r.team.name) for r in results))
    print(
        f"{'Pos':>3}  {'Driver':<{driver_width}}  "
        f"{'Team':<{team_width}}  Stage"
    )
    for result in results:
        position = result.qualifying_position
        place = "-" if position is None else str(position)
        print(
            f"{place:>3}  {result.driver.full_name:<{driver_width}}  "
            f"{result.team.name:<{team_width}}  "
            f"{result.qualifying_stage or '-'}"
        )


COMMANDS: list[Callable[..., None]] = [
    register_drivers,
    register_teams,
    register_races,
    register_driver,
    register_standings,
    register_team,
    register_race,
]
"""Each command adds a function here that registers its own parser."""
