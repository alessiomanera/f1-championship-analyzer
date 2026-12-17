"""The :class:`Race` class, one row of ``race.csv``."""

import datetime
from dataclasses import dataclass

from f1_championship_analyzer.models.circuit import Circuit


@dataclass(frozen=True)
class Race:
    """A Grand Prix weekend, with its race and an optional sprint.

    Attributes:
        race_id: Jolpica's round id, unique for each weekend.
        season: Season (year), e.g. ``2024``.
        round: Round number within the season, starting at 1.
        name: Grand Prix name, e.g. ``Austrian Grand Prix``.
        date: Race day.
        circuit: The circuit where the race was held.
        has_sprint: Whether the weekend had a sprint.
        race_laps: Scheduled race laps.
        sprint_laps: Scheduled sprint laps, or ``None`` when the
            weekend had no sprint.
    """

    race_id: int
    season: int
    round: int
    name: str
    date: datetime.date
    circuit: Circuit
    has_sprint: bool
    race_laps: int
    sprint_laps: int | None = None

    def __post_init__(self) -> None:
        """Check that the round and the sprint fields agree.

        Raises:
            ValueError: If ``round`` is below 1, or if ``sprint_laps``
                is missing for a sprint weekend or given for a weekend
                without a sprint.
        """
        if self.round < 1:
            raise ValueError(f"round must be 1 or more: {self.round}")
        if self.has_sprint != (self.sprint_laps is not None):
            raise ValueError(
                "sprint_laps must be given exactly when has_sprint is true"
            )

    def __str__(self) -> str:
        """Return e.g. ``2024 Austrian Grand Prix (round 11)``."""
        return f"{self.season} {self.name} (round {self.round})"
