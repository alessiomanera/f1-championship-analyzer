"""Load ``data/cleaned/`` into the domain classes of :mod:`.models`.

The loader is the only part of the package that reads these files. It
uses the standard library :mod:`csv` module, turns each cell into the
right Python type (empty cells become ``None``) and links the objects
by id: each race gets its :class:`Circuit`, and each result gets its
:class:`Race`, :class:`Driver` and :class:`Team`.

Typical use::

    from f1_championship_analyzer.loader import load_data

    data = load_data()
    print(len(data.results), "results")

Any problem with a file (missing file or column, a row with fewer or
more fields than the header, an empty or invalid value, an id that
appears twice or points nowhere) raises :class:`DataError` with the
file name and line number, so the CLI can show a clear message.
"""

import csv
import datetime
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

from f1_championship_analyzer.models import (
    Circuit,
    Driver,
    Race,
    RaceResult,
    Team,
)

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "cleaned"
"""The repository's ``data/cleaned/`` folder, used by default."""

Row = dict[str, str]
"""One CSV row as :class:`csv.DictReader` returns it: column to text."""


class DataError(Exception):
    """A data file is missing or holds a value that cannot be loaded."""


@dataclass
class F1Data:
    """Every object loaded from ``data/cleaned/``.

    Drivers, teams, circuits and races are stored in dictionaries by
    id, so code can find one quickly (``data.drivers[847]``). Results
    are a list in the order of ``result.csv``.

    Attributes:
        drivers: Drivers by ``driver_id``.
        teams: Teams by ``team_id``.
        circuits: Circuits by ``circuit_id``.
        races: Races by ``race_id``.
        results: Every race and sprint result.
    """

    drivers: dict[int, Driver]
    teams: dict[int, Team]
    circuits: dict[int, Circuit]
    races: dict[int, Race]
    results: list[RaceResult]


def load_data(data_dir: Path = DEFAULT_DATA_DIR) -> F1Data:
    """Load the five main tables and link them together.

    Args:
        data_dir: Folder holding ``driver.csv``, ``team.csv``,
            ``circuit.csv``, ``race.csv`` and ``result.csv``.

    Returns:
        All drivers, teams, circuits, races and results.

    Raises:
        DataError: If a file is missing or a row cannot be loaded.
    """
    drivers = load_drivers(data_dir / "driver.csv")
    teams = load_teams(data_dir / "team.csv")
    circuits = load_circuits(data_dir / "circuit.csv")
    races = load_races(data_dir / "race.csv", circuits)
    results = load_results(data_dir / "result.csv", races, drivers, teams)
    return F1Data(drivers, teams, circuits, races, results)


def load_drivers(path: Path) -> dict[int, Driver]:
    """Read ``driver.csv`` into drivers by id.

    Raises:
        DataError: If the file is missing, a row cannot be loaded or
            an id appears twice.
    """

    def make(row: Row) -> Driver:
        return Driver(
            driver_id=_int(row, "driver_id"),
            code=_text(row, "code"),
            first_name=_text(row, "first_name"),
            last_name=_text(row, "last_name"),
            date_of_birth=_date(row, "date_of_birth"),
            nationality=_text(row, "nationality"),
            country_code=_text(row, "country_code"),
            permanent_number=_optional(row, "permanent_number", _int),
        )

    return _by_id(path, _read(path, make), "driver_id")


def load_teams(path: Path) -> dict[int, Team]:
    """Read ``team.csv`` into teams by id.

    Raises:
        DataError: If the file is missing, a row cannot be loaded or
            an id appears twice.
    """

    def make(row: Row) -> Team:
        return Team(
            team_id=_int(row, "team_id"),
            name=_text(row, "name"),
            nationality=_text(row, "nationality"),
            country_code=_text(row, "country_code"),
        )

    return _by_id(path, _read(path, make), "team_id")


def load_circuits(path: Path) -> dict[int, Circuit]:
    """Read ``circuit.csv`` into circuits by id.

    Raises:
        DataError: If the file is missing, a row cannot be loaded or
            an id appears twice.
    """

    def make(row: Row) -> Circuit:
        return Circuit(
            circuit_id=_int(row, "circuit_id"),
            name=_text(row, "name"),
            locality=_text(row, "locality"),
            country=_text(row, "country"),
            country_code=_text(row, "country_code"),
            latitude=_float(row, "latitude"),
            longitude=_float(row, "longitude"),
            altitude_m=_int(row, "altitude_m"),
        )

    return _by_id(path, _read(path, make), "circuit_id")


def load_races(path: Path, circuits: dict[int, Circuit]) -> dict[int, Race]:
    """Read ``race.csv`` into races by id, each linked to its circuit.

    Args:
        path: Path of ``race.csv``.
        circuits: Circuits by id, from :func:`load_circuits`.

    Raises:
        DataError: If the file is missing, a row cannot be loaded, a
            race points to an unknown circuit or an id appears twice.
    """

    def make(row: Row) -> Race:
        return Race(
            race_id=_int(row, "race_id"),
            season=_int(row, "season"),
            round=_int(row, "round"),
            name=_text(row, "name"),
            date=_date(row, "date"),
            circuit=_find(circuits, _int(row, "circuit_id"), "circuit_id"),
            has_sprint=_bool(row, "has_sprint"),
            race_laps=_int(row, "race_laps"),
            sprint_laps=_optional(row, "sprint_laps", _int),
        )

    return _by_id(path, _read(path, make), "race_id")


def load_results(
    path: Path,
    races: dict[int, Race],
    drivers: dict[int, Driver],
    teams: dict[int, Team],
) -> list[RaceResult]:
    """Read ``result.csv``, linking results to races, drivers, teams.

    Args:
        path: Path of ``result.csv``.
        races: Races by id, from :func:`load_races`.
        drivers: Drivers by id, from :func:`load_drivers`.
        teams: Teams by id, from :func:`load_teams`.

    Raises:
        DataError: If the file is missing, a row cannot be loaded or a
            result points to an unknown race, driver or team.
    """

    def make(row: Row) -> RaceResult:
        return RaceResult(
            result_id=_int(row, "result_id"),
            race=_find(races, _int(row, "race_id"), "race_id"),
            session=_text(row, "session"),
            driver=_find(drivers, _int(row, "driver_id"), "driver_id"),
            team=_find(teams, _int(row, "team_id"), "team_id"),
            car_number=_int(row, "car_number"),
            grid=_int(row, "grid"),
            position=_int(row, "position"),
            points=_float(row, "points"),
            laps=_int(row, "laps"),
            status=_text(row, "status"),
            is_classified=_bool(row, "is_classified"),
            finish_time=_optional(row, "finish_time", _time),
            fastest_lap_rank=_optional(row, "fastest_lap_rank", _int),
            qualifying_position=_optional(row, "qualifying_position", _int),
            qualifying_stage=_optional(row, "qualifying_stage", _text),
        )

    return _read(path, make)


def _read[T](path: Path, make: Callable[[Row], T]) -> list[T]:
    """Build one object per row of a CSV file.

    Args:
        path: The CSV file, UTF-8 with a header row.
        make: Function that turns one row into one object.

    Raises:
        DataError: If the file is missing or ``make`` fails on a row;
            the message names the file and the line.
    """
    try:
        with path.open(encoding="utf-8", newline="") as file:
            # Line 1 is the header, so the first data row is line 2.
            objects = []
            for line, row in enumerate(csv.DictReader(file), start=2):
                _check_row_length(path, line, row)
                try:
                    objects.append(make(row))
                except KeyError as error:
                    raise DataError(
                        f"{path.name}, line {line}: missing column {error}"
                    ) from error
                except ValueError as error:
                    raise DataError(
                        f"{path.name}, line {line}: {error}"
                    ) from error
    except FileNotFoundError as error:
        raise DataError(f"data file not found: {path}") from error
    return objects


def _check_row_length(
    path: Path, line: int, row: Mapping[str | None, object]
) -> None:
    """Refuse a row with fewer or more fields than the header.

    :class:`csv.DictReader` fills the columns of a short row with
    ``None`` and puts the extra fields of a long row in a list under
    the key ``None``.

    Raises:
        DataError: If the row length differs from the header; the
            message names the file, the line and both lengths.
    """
    extra = row.get(None)
    extra_fields = len(extra) if isinstance(extra, list) else 0
    columns = [value for key, value in row.items() if key is not None]
    missing_fields = columns.count(None)
    if extra_fields or missing_fields:
        fields = len(columns) - missing_fields + extra_fields
        raise DataError(
            f"{path.name}, line {line}: {fields} fields,"
            f" the header has {len(columns)}"
        )


def _by_id[T](path: Path, objects: list[T], column: str) -> dict[int, T]:
    """Put objects in a dictionary by their id, refusing duplicates.

    Args:
        path: The CSV file the objects came from, for the message.
        objects: One object per data row, in file order, as
            :func:`_read` returns them.
        column: The id column, which is also the attribute name, such
            as ``"driver_id"``.

    Raises:
        DataError: If two rows have the same id; the message names
            the file, the line of the second row and the id.
    """
    by_id: dict[int, T] = {}
    # One object per row and line 1 is the header, as in _read.
    for line, item in enumerate(objects, start=2):
        key = getattr(item, column)
        if key in by_id:
            raise DataError(
                f"{path.name}, line {line}: duplicate {column} {key}"
            )
        by_id[key] = item
    return by_id


def _find[K, V](objects: dict[K, V], key: K, column: str) -> V:
    """Return the object with this id, or fail with a clear message.

    Raises:
        ValueError: If no object has this id.
    """
    if key not in objects:
        raise ValueError(f"unknown {column} {key}")
    return objects[key]


def _text(row: Row, column: str) -> str:
    """Return the cell as text, refusing an empty cell.

    Raises:
        KeyError: If the column does not exist.
        ValueError: If the cell is empty.
    """
    value = row[column]
    if value == "":
        raise ValueError(f"column {column!r} is empty")
    return value


def _int(row: Row, column: str) -> int:
    """Return the cell as an integer, e.g. ``"3"`` as ``3``."""
    return int(_text(row, column))


def _float(row: Row, column: str) -> float:
    """Return the cell as a decimal number, e.g. ``"12.5"``."""
    return float(_text(row, column))


def _bool(row: Row, column: str) -> bool:
    """Return the cell as a boolean, written ``true`` or ``false``.

    Raises:
        ValueError: If the cell holds anything else.
    """
    value = _text(row, column)
    if value not in ("true", "false"):
        raise ValueError(f"column {column!r} is not true or false: {value}")
    return value == "true"


def _date(row: Row, column: str) -> datetime.date:
    """Return the cell as a date, written ``YYYY-MM-DD``."""
    return datetime.date.fromisoformat(_text(row, column))


def _time(row: Row, column: str) -> datetime.timedelta:
    """Return the cell as a duration, written ``HH:MM:SS.sss``.

    Raises:
        ValueError: If the cell does not have three parts.
    """
    value = _text(row, column)
    parts = value.split(":")
    if len(parts) != 3:
        raise ValueError(f"column {column!r} is not HH:MM:SS.sss: {value}")
    hours, minutes, seconds = parts
    return datetime.timedelta(
        hours=int(hours), minutes=int(minutes), seconds=float(seconds)
    )


def _optional[T](
    row: Row, column: str, convert: Callable[[Row, str], T]
) -> T | None:
    """Return ``None`` for an empty cell, else the converted value.

    Args:
        row: The CSV row.
        column: The column to read.
        convert: One of the functions above, such as :func:`_int`.
    """
    if row[column] == "":
        return None
    return convert(row, column)
