"""Championship standings of drivers and constructors.

Points are summed from the race and sprint results of a season. Ties
are broken by countback: the driver or team with more first places
ranks higher, then more second places, and so on.
"""

from collections import Counter
from dataclasses import dataclass

from f1_championship_analyzer.models import Driver, RaceResult, Team


@dataclass(frozen=True)
class DriverStanding:
    """The season totals of one driver."""

    driver: Driver
    points: float
    finishes: Counter

    @property
    def wins(self) -> int:
        """Number of race wins."""
        return self.finishes[1]

    @property
    def podiums(self) -> int:
        """Number of top three finishes."""
        return self.finishes[1] + self.finishes[2] + self.finishes[3]


@dataclass(frozen=True)
class TeamStanding:
    """The season totals of one team."""

    team: Team
    points: float
    finishes: Counter

    @property
    def wins(self) -> int:
        """Number of race wins."""
        return self.finishes[1]

    @property
    def podiums(self) -> int:
        """Number of top three finishes."""
        return self.finishes[1] + self.finishes[2] + self.finishes[3]


def add_points(results: list[RaceResult], by: str = "driver") -> dict:
    """Return the total points of each driver."""
    totals = {}
    for result in results:
        driver = getattr(result, by)
        totals[driver] = totals.get(driver, 0) + result.points
    return totals


def sort_drivers(standings: list) -> list:
    """Return the standings, best first."""

    def score(standing):
        return (standing.points, [standing.finishes[p] for p in range(1, 31)])

    return sorted(standings, key=score, reverse=True)


def count_finishes(results: list[RaceResult], by: str = "driver") -> dict:
    """Return how often each driver finished in each race position."""
    finishes = {}
    for result in results:
        driver = getattr(result, by)
        if driver not in finishes:
            finishes[driver] = Counter()
        if not result.is_sprint() and not result.is_dnf():
            finishes[driver][result.position] += 1
    return finishes


def calculate_driver_standings(
    results: list[RaceResult], season: int
) -> list[DriverStanding]:
    """Return the driver standings of one season, best first."""
    season_results = [r for r in results if r.race.season == season]
    totals = add_points(season_results)
    finishes = count_finishes(season_results)
    standings = [
        DriverStanding(driver, totals[driver], finishes[driver])
        for driver in totals
    ]
    return sort_drivers(standings)


def calculate_constructor_standings(
    results: list[RaceResult], season: int
) -> list[TeamStanding]:
    """Return the constructor standings of one season, best first."""
    season_results = [r for r in results if r.race.season == season]
    totals = add_points(season_results, by="team")
    finishes = count_finishes(season_results, by="team")
    standings = [
        TeamStanding(team, totals[team], finishes[team]) for team in totals
    ]
    return sort_drivers(standings)
