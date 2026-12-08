"""The :class:`Driver` class, one row of ``driver.csv``."""

import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class Driver:
    """A Formula 1 driver.

    The class is frozen: once created, its attributes cannot change,
    so a driver can safely be shared by many results and used as a
    dictionary key (for example when summing points per driver).

    Attributes:
        driver_id: Jolpica's driver id, unique for each driver.
        code: Three-letter code shown on timing screens, e.g. ``HAM``.
        first_name: First name, e.g. ``Lewis``.
        last_name: Last name, e.g. ``Hamilton``.
        date_of_birth: Date of birth.
        nationality: Nationality, e.g. ``British``.
        country_code: Three-letter country code, e.g. ``GBR``.
        permanent_number: Permanent car number, or ``None`` for
            drivers whose last season was before numbers began in
            2014.
    """

    driver_id: int
    code: str
    first_name: str
    last_name: str
    date_of_birth: datetime.date
    nationality: str
    country_code: str
    permanent_number: int | None = None

    def __post_init__(self) -> None:
        """Reject a code that is not three capital letters.

        Raises:
            ValueError: If ``code`` is not three capital letters.
        """
        if len(self.code) != 3 or not self.code.isupper():
            raise ValueError(
                f"driver code must be three capital letters: {self.code!r}"
            )

    @property
    def full_name(self) -> str:
        """First and last name, e.g. ``Lewis Hamilton``."""
        return f"{self.first_name} {self.last_name}"

    def __str__(self) -> str:
        """Return the name and code, e.g. ``Lewis Hamilton (HAM)``."""
        return f"{self.full_name} ({self.code})"
