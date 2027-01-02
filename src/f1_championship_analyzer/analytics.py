"""Driver and team statistics and teammate comparisons.

The functions here are pure: they take a list of
:class:`~f1_championship_analyzer.models.RaceResult` objects, read no
files and print nothing. The CLI formats the returned dataclasses.

A driver "did not finish" (DNF) when the result is not classified, see
:meth:`RaceResult.is_dnf`.
"""

from collections.abc import Iterable
from dataclasses import dataclass

from f1_championship_analyzer.models import Driver, RaceResult, Team
from f1_championship_analyzer.standings import (
    calculate_constructor_standings,
    calculate_driver_standings,
)


@dataclass(frozen=True)
class DriverMetrics:
    """A driver's statistics for one season.

    Races, wins, podiums, DNFs and the average finish count Grand Prix
    races only; points also include sprints.

    Attributes:
        driver: The driver.
        season: Season (year).
        races: Grand Prix races entered.
        wins: Race wins.
        podiums: Race podium finishes.
        dnfs: Races without a classified finish.
        points: Points from races and sprints.
        average_finish: Mean position over classified races, or
            ``None`` when the driver was never classified.
    """

    driver: Driver
    season: int
    races: int
    wins: int
    podiums: int
    dnfs: int
    points: float
    average_finish: float | None

    @property
    def win_rate(self) -> float:
        """Return the share of races won, as a percentage (0 to 100)."""
        return 100 * self.wins / self.races

    @property
    def podium_rate(self) -> float:
        """Return the share of podium finishes, as a percentage."""
        return 100 * self.podiums / self.races

    @property
    def dnf_rate(self) -> float:
        """Return the share of races not finished, as a percentage."""
        return 100 * self.dnfs / self.races


@dataclass(frozen=True)
class DriverCareer:
    """A driver's totals over every season in the data.

    Races, wins, podiums and fastest laps count Grand Prix races only;
    points also include sprints.

    Attributes:
        driver: The driver.
        seasons: Seasons with at least one Grand Prix entry.
        races: Grand Prix races entered.
        wins: Race wins.
        podiums: Race podium finishes.
        fastest_laps: Races with the fastest lap.
        points: Points from races and sprints.
        titles: Championship seasons won, oldest first.
    """

    driver: Driver
    seasons: int
    races: int
    wins: int
    podiums: int
    fastest_laps: int
    points: float
    titles: tuple[int, ...]


@dataclass(frozen=True)
class TeamCareer:
    """A team's totals over every season in the data.

    Races, wins and podiums count Grand Prix races only. A race counts
    once, however many cars the team entered; wins and podiums count
    each car.

    Attributes:
        team: The team.
        seasons: Seasons with at least one Grand Prix entry.
        races: Grand Prix races entered.
        wins: Race wins.
        podiums: Race podium finishes.
        best_position: Best place in the constructor standings,
            including a season that is still running.
    """

    team: Team
    seasons: int
    races: int
    wins: int
    podiums: int
    best_position: int


@dataclass(frozen=True)
class HeadToHead:
    """A season comparison of two drivers who were teammates.

    Only sessions where both drivers drove for the same team in the
    same race are counted.

    Attributes:
        driver_1: The first driver.
        driver_2: The second driver.
        season: Season (year).
        races_together: Grand Prix races driven as teammates.
        qualifying_wins_1: Races where driver 1 qualified ahead.
        qualifying_wins_2: Races where driver 2 qualified ahead.
        qualifying_draws: Races with the same qualifying position.
        race_wins_1: Races where driver 1 finished ahead, both
            classified.
        race_wins_2: Races where driver 2 finished ahead, both
            classified.
        points_1: Points of driver 1 in the shared sessions.
        points_2: Points of driver 2 in the shared sessions.
    """

    driver_1: Driver
    driver_2: Driver
    season: int
    races_together: int
    qualifying_wins_1: int
    qualifying_wins_2: int
    qualifying_draws: int
    race_wins_1: int
    race_wins_2: int
    points_1: float
    points_2: float

    @property
    def points_delta(self) -> float:
        """Return ``points_1 - points_2``."""
        return self.points_1 - self.points_2


def get_driver_metrics(
    results: Iterable[RaceResult], driver_id: int, season: int
) -> DriverMetrics:
    """Compute a driver's statistics for one season.

    Args:
        results: Race and sprint results, any drivers and seasons.
        driver_id: Jolpica id of the driver.
        season: Season (year).

    Returns:
        The driver's :class:`DriverMetrics`.

    Raises:
        ValueError: If the driver has no race result in the season.
    """
    own = [
        result
        for result in results
        if result.driver.driver_id == driver_id
        and result.race.season == season
    ]
    races = [result for result in own if not result.is_sprint()]
    if not races:
        raise ValueError(f"no race results for driver {driver_id} in {season}")
    finishes = [r.position for r in races if not r.is_dnf()]
    return DriverMetrics(
        driver=races[0].driver,
        season=season,
        races=len(races),
        wins=sum(r.is_win() for r in races),
        podiums=sum(r.is_podium() for r in races),
        dnfs=sum(r.is_dnf() for r in races),
        points=sum(r.points for r in own),
        average_finish=(sum(finishes) / len(finishes) if finishes else None),
    )


def get_driver_career(
    results: Iterable[RaceResult],
    driver_id: int,
    unfinished_seasons: Iterable[int] = (),
) -> DriverCareer:
    """Add up a driver's results over all seasons.

    A title is a finished season where the driver is first in the
    standings. The results alone cannot tell whether a season is over,
    so the caller names the ones that are not.

    Args:
        results: Race and sprint results of all drivers, needed for
            the standings.
        driver_id: Jolpica id of the driver.
        unfinished_seasons: Seasons that give no title yet.

    Returns:
        The driver's :class:`DriverCareer`.

    Raises:
        ValueError: If the driver has no race result.
    """
    results = list(results)
    own = [r for r in results if r.driver.driver_id == driver_id]
    races = [result for result in own if not result.is_sprint()]
    if not races:
        raise ValueError(f"no race results for driver {driver_id}")
    seasons = {result.race.season for result in races}
    titles = tuple(
        season
        for season in sorted(seasons - set(unfinished_seasons))
        if calculate_driver_standings(results, season)[0].driver.driver_id
        == driver_id
    )
    return DriverCareer(
        driver=races[0].driver,
        seasons=len(seasons),
        races=len(races),
        wins=sum(r.is_win() for r in races),
        podiums=sum(r.is_podium() for r in races),
        fastest_laps=sum(r.has_fastest_lap() for r in races),
        points=sum(r.points for r in own),
        titles=titles,
    )


def get_team_career(results: Iterable[RaceResult], team_id: int) -> TeamCareer:
    """Add up a team's results over all seasons.

    Args:
        results: Race and sprint results of all teams, needed for the
            standings.
        team_id: Jolpica id of the team.

    Returns:
        The team's :class:`TeamCareer`.

    Raises:
        ValueError: If the team has no race result.
    """
    results = list(results)
    races = [
        result
        for result in results
        if result.team.team_id == team_id and not result.is_sprint()
    ]
    if not races:
        raise ValueError(f"no race results for team {team_id}")
    team = races[0].team
    seasons = {result.race.season for result in races}
    positions = []
    for season in seasons:
        standings = calculate_constructor_standings(results, season)
        for position, entry in enumerate(standings, start=1):
            if entry.team == team:
                positions.append(position)
    return TeamCareer(
        team=team,
        seasons=len(seasons),
        races=len({result.race.race_id for result in races}),
        wins=sum(r.is_win() for r in races),
        podiums=sum(r.is_podium() for r in races),
        best_position=min(positions),
    )


def _teammate_pairs(
    results: Iterable[RaceResult],
    driver_id_1: int,
    driver_id_2: int,
    season: int,
) -> list[tuple[RaceResult, RaceResult]]:
    """Pair the two drivers' results in the same session and team."""
    first: dict[tuple[int, str], RaceResult] = {}
    second: dict[tuple[int, str], RaceResult] = {}
    for result in results:
        if result.race.season != season:
            continue
        key = (result.race.race_id, result.session)
        if result.driver.driver_id == driver_id_1:
            first[key] = result
        elif result.driver.driver_id == driver_id_2:
            second[key] = result
    return [
        (first[key], second[key])
        for key in sorted(first.keys() & second.keys())
        if first[key].team == second[key].team
    ]


def compare_drivers(
    results: Iterable[RaceResult],
    driver_id_1: int,
    driver_id_2: int,
    season: int,
) -> HeadToHead:
    """Compare two teammates over one season.

    The qualifying battle uses races where both drivers have a
    qualifying position (equal positions are a draw). The race battle
    uses races where both were classified. Points sum every shared
    session, sprints included.

    Args:
        results: Race and sprint results, any drivers and seasons.
        driver_id_1: Jolpica id of the first driver.
        driver_id_2: Jolpica id of the second driver.
        season: Season (year).

    Returns:
        The :class:`HeadToHead` of the two drivers.

    Raises:
        ValueError: If the ids are equal, or if the drivers never
            shared a team in the season.
    """
    if driver_id_1 == driver_id_2:
        raise ValueError("compare two different drivers")
    pairs = _teammate_pairs(results, driver_id_1, driver_id_2, season)
    if not pairs:
        raise ValueError(
            f"drivers {driver_id_1} and {driver_id_2} were never "
            f"teammates in {season}"
        )
    race_pairs = [(a, b) for a, b in pairs if not a.is_sprint()]

    qualifying = [
        (a.qualifying_position, b.qualifying_position)
        for a, b in race_pairs
        if a.qualifying_position is not None
        and b.qualifying_position is not None
    ]
    classified = [
        (a.position, b.position)
        for a, b in race_pairs
        if not a.is_dnf() and not b.is_dnf()
    ]
    return HeadToHead(
        driver_1=pairs[0][0].driver,
        driver_2=pairs[0][1].driver,
        season=season,
        races_together=len(race_pairs),
        qualifying_wins_1=sum(p1 < p2 for p1, p2 in qualifying),
        qualifying_wins_2=sum(p2 < p1 for p1, p2 in qualifying),
        qualifying_draws=sum(p1 == p2 for p1, p2 in qualifying),
        race_wins_1=sum(p1 < p2 for p1, p2 in classified),
        race_wins_2=sum(p2 < p1 for p1, p2 in classified),
        points_1=sum(a.points for a, _ in pairs),
        points_2=sum(b.points for _, b in pairs),
    )
