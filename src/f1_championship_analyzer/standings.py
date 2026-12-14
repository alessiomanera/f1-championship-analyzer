from collections import Counter
from dataclasses import dataclass

from f1_championship_analyzer.models import Driver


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


def add_points(results):
    """Return the total points of each driver."""
    totals = {}
    for result in results:
        driver = result.driver
        totals[driver] = totals.get(driver, 0) + result.points
    return totals


def sort_drivers(standings):
    """Return the standings, best first."""

    def score(standing):
        return (standing.points, [standing.finishes[p] for p in range(1, 31)])

    return sorted(standings, key=score, reverse=True)


def count_finishes(results):
    """Return how often each driver finished in each race position."""
    finishes = {}
    for result in results:
        driver = result.driver
        if driver not in finishes:
            finishes[driver] = Counter()
        if not result.is_sprint() and not result.is_dnf():
            finishes[driver][result.position] += 1
    return finishes


def calculate_driver_standings(results, season):
    """Return the driver standings of one season, best first."""
    season_results = [r for r in results if r.race.season == season]
    totals = add_points(season_results)
    finishes = count_finishes(season_results)
    standings = [
        DriverStanding(driver, totals[driver], finishes[driver])
        for driver in totals
    ]
    return sort_drivers(standings)
