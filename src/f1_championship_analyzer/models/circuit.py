"""The :class:`Circuit` class, one row of ``circuit.csv``."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Circuit:
    """A circuit where a Grand Prix was held.

    Attributes:
        circuit_id: Jolpica's circuit id, unique for each circuit.
        name: Circuit name, e.g. ``Silverstone Circuit``.
        locality: Town or city, e.g. ``Silverstone``.
        country: Country, e.g. ``UK``.
        country_code: Three-letter country code, e.g. ``GBR``.
        latitude: Latitude in degrees.
        longitude: Longitude in degrees.
        altitude_m: Altitude in metres.
    """

    circuit_id: int
    name: str
    locality: str
    country: str
    country_code: str
    latitude: float
    longitude: float
    altitude_m: int

    def __str__(self) -> str:
        """Return the name and place.

        Example: ``Red Bull Ring (Spielberg, Austria)``.
        """
        return f"{self.name} ({self.locality}, {self.country})"
