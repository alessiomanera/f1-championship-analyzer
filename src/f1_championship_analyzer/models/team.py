"""The :class:`Team` class, one row of ``team.csv``."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Team:
    """A Formula 1 team (constructor).

    A team that changed name has a new row in the data, with a new
    id, so each name maps to exactly one ``Team``.

    Attributes:
        team_id: Jolpica's team id, unique for each team.
        name: Team name, e.g. ``Ferrari``.
        nationality: Nationality, e.g. ``Italian``.
        country_code: Three-letter country code, e.g. ``ITA``.
    """

    team_id: int
    name: str
    nationality: str
    country_code: str

    def __str__(self) -> str:
        """Return the team name, e.g. ``Ferrari``."""
        return self.name
