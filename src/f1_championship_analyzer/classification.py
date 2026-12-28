"""The classification of one Grand Prix: race, sprint or qualifying.

The functions here are pure: they take the loaded races and results,
read no files and print nothing. The ``f1cli race`` command prints
what they return.
"""

from collections.abc import Iterable

from f1_championship_analyzer.models import Race, RaceResult
from f1_championship_analyzer.models.result import QUALIFYING_STAGES


def find_race(
    races: Iterable[Race], season: int, round_number: int
) -> Race | None:
    """Return the Grand Prix of one season and round.

    Args:
        races: Races to search, for example ``data.races.values()``.
        season: Season (year).
        round_number: Round number within the season, from 1.

    Returns:
        The matching race, or ``None`` when there is none.
    """
    for race in races:
        if race.season == season and race.round == round_number:
            return race
    return None


def get_classification(
    results: Iterable[RaceResult], race: Race, session: str = "race"
) -> list[RaceResult]:
    """Return the results of one race or sprint in finishing order.

    Unclassified drivers have a position too, after the classified
    ones, so the list follows ``position``.

    Args:
        results: Results to search, for example ``data.results``.
        race: The Grand Prix weekend.
        session: ``"race"`` or ``"sprint"``.

    Returns:
        The results of that session, empty when it has none (a
        weekend without a sprint).
    """
    rows = [
        result
        for result in results
        if result.race == race and result.session == session
    ]
    return sorted(rows, key=lambda result: result.position)


def get_qualifying_order(
    results: Iterable[RaceResult], race: Race
) -> list[RaceResult]:
    """Return the race results of one weekend in qualifying order.

    Qualifying has no rows of its own: each race result keeps the
    driver's final qualifying position and the last stage reached
    (rule 5 in ``data/README.md``). Drivers without a qualifying
    position come last. When Jolpica gives two drivers the same
    position, the one who reached the later stage comes first.

    Args:
        results: Results to search, for example ``data.results``.
        race: The Grand Prix weekend.

    Returns:
        The race results of the weekend, ordered by qualifying.
    """

    def order(result: RaceResult) -> tuple[bool, int, int]:
        position = result.qualifying_position
        stage = result.qualifying_stage
        # Stages reached: 0 for none, 1 for Q1, up to 3 for Q3.
        reached = 0 if stage is None else QUALIFYING_STAGES.index(stage) + 1
        return position is None, position or 0, -reached

    rows = get_classification(results, race, "race")
    return sorted(rows, key=order)
