"""The :class:`RaceResult` class, one row of ``result.csv``."""

import datetime
from dataclasses import dataclass

from f1_championship_analyzer.models.driver import Driver
from f1_championship_analyzer.models.race import Race
from f1_championship_analyzer.models.team import Team

SESSIONS = ("race", "sprint")
"""The two sessions that give a result."""

QUALIFYING_STAGES = ("Q1", "Q2", "Q3")
"""The qualifying sessions a driver can reach, in order."""


@dataclass(frozen=True, repr=False)
class RaceResult:
    """The result of one driver in one race or sprint.

    A result links a :class:`Driver` and the :class:`Team` they drove
    for to a :class:`Race`. Teammates are the drivers with the same
    team in the same race.

    Attributes:
        result_id: Jolpica's session entry id, unique for each result.
        race: The Grand Prix weekend of this result.
        session: ``"race"`` or ``"sprint"``.
        driver: The driver.
        team: The team the driver drove for in this race.
        car_number: Car number in this race.
        grid: Starting position; ``0`` means a start from the pit lane.
        position: Finishing position. Unclassified drivers get one
            too, so check :meth:`is_dnf` before treating it as a
            finish.
        points: Points scored (``12.5`` for half points), including
            the fastest-lap bonus point of 2019 to 2024.
        laps: Laps completed.
        status: ``Finished``, a lap deficit such as ``+1 Lap`` (until
            2022), ``Lapped`` (from 2023) or the reason for stopping,
            such as ``Engine`` or ``Retired``.
        is_classified: Whether the result was classified.
        finish_time: The driver's race time, or ``None`` when Jolpica
            has none (see rule 4 in ``data/README.md``).
        fastest_lap_rank: Rank of the driver's fastest lap in this
            session (``1`` is the fastest lap), or ``None`` without a
            timed lap.
        qualifying_position: Final qualifying position, or ``None``
            for sprints and for drivers who did not qualify.
        qualifying_stage: Last qualifying session reached (``Q1``,
            ``Q2`` or ``Q3``), or ``None`` like the position.
    """

    result_id: int
    race: Race
    session: str
    driver: Driver
    team: Team
    car_number: int
    grid: int
    position: int
    points: float
    laps: int
    status: str
    is_classified: bool
    finish_time: datetime.timedelta | None = None
    fastest_lap_rank: int | None = None
    qualifying_position: int | None = None
    qualifying_stage: str | None = None

    def __post_init__(self) -> None:
        """Reject values that cannot appear in a real result.

        Raises:
            ValueError: If the session or qualifying stage is unknown,
                if the grid, laps or points are negative, or if the
                position is below 1.
        """
        if self.session not in SESSIONS:
            raise ValueError(f"unknown session: {self.session!r}")
        if self.qualifying_stage not in (None, *QUALIFYING_STAGES):
            raise ValueError(
                f"unknown qualifying stage: {self.qualifying_stage!r}"
            )
        if self.grid < 0 or self.laps < 0 or self.points < 0:
            raise ValueError("grid, laps and points cannot be negative")
        if self.position < 1:
            raise ValueError(f"position must be 1 or more: {self.position}")

    def is_sprint(self) -> bool:
        """Return whether this result comes from a sprint."""
        return self.session == "sprint"

    def is_dnf(self) -> bool:
        """Return whether the driver did not finish.

        The rule used here is "not classified": a driver who retired
        near the end but was still classified (``Engine`` with
        ``is_classified`` true) counts as a finish. Most
        disqualifications and withdrawals are not classified and
        count as a DNF, but Jolpica keeps a few classified, such as
        the disqualifications after the 2023 United States and 2024
        Belgian Grands Prix, so those count as a finish. The
        ``status`` text alone cannot be used, because from 2023
        Jolpica often writes only ``Retired`` or ``Lapped``.
        """
        return not self.is_classified

    def scored_points(self) -> bool:
        """Return whether the driver scored any points."""
        return self.points > 0

    def is_win(self) -> bool:
        """Return whether the driver won this race or sprint."""
        return self.position == 1 and self.is_classified

    def is_podium(self) -> bool:
        """Return whether the driver finished in the top three."""
        return self.position <= 3 and self.is_classified

    def has_fastest_lap(self) -> bool:
        """Return whether the driver set the fastest lap."""
        return self.fastest_lap_rank == 1

    def started_from_pit_lane(self) -> bool:
        """Return whether the driver started from the pit lane."""
        return self.grid == 0

    def __str__(self) -> str:
        """Return a one-line summary for the terminal.

        Example: ``P1 George Russell (RUS), Mercedes, 25 pts,
        Finished``.
        """
        place = f"P{self.position}" if self.is_classified else "NC"
        return (
            f"{place} {self.driver}, {self.team}, "
            f"{self.points:g} pts, {self.status}"
        )

    def __repr__(self) -> str:
        """Return a short form showing ids instead of whole objects.

        The default dataclass repr would print the full driver, team,
        race and circuit inside every result, which is unreadable in
        a list of results.
        """
        return (
            f"RaceResult(result_id={self.result_id}, "
            f"race_id={self.race.race_id}, session={self.session!r}, "
            f"driver={self.driver.code!r}, team={self.team.name!r}, "
            f"position={self.position}, points={self.points:g})"
        )
