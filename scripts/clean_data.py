"""Rebuild ``data/cleaned/`` from the Jolpica tables in ``data/raw/``.

Run from the repository root with ``uv run python scripts/clean_data.py``.

The script writes nine tidy tables, one per thing in the domain:
drivers, teams, circuits, races, results, and the driver and team
standings after each race and at the end of each season. The column
guide in ``data/README.md`` explains every column.

Every output file is plain UTF-8 without a byte order mark (BOM) and
uses ``\\n`` line endings, so any loader can open it with
``open(path, encoding="utf-8", newline="")``. Values are copied as
text exactly as Jolpica wrote them (``3``, never ``3.0``); only
Jolpica's codes become words (``R`` is ``race``, ``t`` is ``true``),
and a fastest lap rank of ``0`` (no timed lap) becomes an empty cell.
An empty cell means there is no value. Ids are Jolpica's ids,
unchanged, so every table links to the others and to ``data/raw/``
by the same ids. Rows keep the order of the raw table they come from.

The hand-made inputs in ``data/manual/`` fill values Jolpica leaves
empty; they are documented in ``data/README.md``.

Only the seasons from ``FIRST_SEASON`` on are kept, and only what has
a race or sprint result: races with results, and the drivers, teams
and circuits of those races.
"""

import csv
from collections.abc import Iterable
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
MANUAL_DIR = DATA_DIR / "manual"
CLEANED_DIR = DATA_DIR / "cleaned"
# Hand-made inputs: values Jolpica does not provide.
COUNTRY_CODES = MANUAL_DIR / "country_codes.csv"
DRIVER_BIRTHDATES = MANUAL_DIR / "driver_birthdates.csv"

Row = dict[str, str]

# First season kept: 2006 introduced the Q1, Q2, Q3 qualifying format
# and the rules the sport still follows (team decision, 4 Dec 2026).
FIRST_SEASON = 2006

# Jolpica's codes for the two sessions that score points, as words.
SESSION_NAMES = {"R": "race", "SR": "sprint"}
# Jolpica writes booleans as "t" and "f".
BOOLEANS = {"t": "true", "f": "false"}

# Qualifying sessions; as text "Q1" < "Q2" < "Q3", so the greatest
# is the last session a driver took part in. Sprint qualifying (SQ1
# to SQ3) is left out for now.
QUALIFYING_SESSION_TYPES = {"Q1", "Q2", "Q3"}
NO_QUALIFYING = {"qualifying_position": "", "qualifying_stage": ""}

# Each cleaned file and its columns, in order.
COLUMNS = {
    "driver.csv": [
        "driver_id",
        "code",
        "first_name",
        "last_name",
        "date_of_birth",
        "nationality",
        "country_code",
        "permanent_number",
    ],
    "team.csv": ["team_id", "name", "nationality", "country_code"],
    "circuit.csv": [
        "circuit_id",
        "name",
        "locality",
        "country",
        "country_code",
        "latitude",
        "longitude",
        "altitude_m",
    ],
    "race.csv": [
        "race_id",
        "season",
        "round",
        "name",
        "date",
        "circuit_id",
        "has_sprint",
        "race_laps",
        "sprint_laps",
    ],
    "result.csv": [
        "result_id",
        "race_id",
        "session",
        "driver_id",
        "team_id",
        "car_number",
        "grid",
        "position",
        "points",
        "laps",
        "finish_time",
        "fastest_lap_rank",
        "status",
        "is_classified",
        "qualifying_position",
        "qualifying_stage",
    ],
    "driver_standing_by_race.csv": [
        "standing_id",
        "race_id",
        "driver_id",
        "position",
        "points",
        "wins",
    ],
    "driver_standing_by_season.csv": [
        "standing_id",
        "season",
        "driver_id",
        "position",
        "points",
        "wins",
    ],
    "team_standing_by_race.csv": [
        "standing_id",
        "race_id",
        "team_id",
        "position",
        "points",
        "wins",
    ],
    "team_standing_by_season.csv": [
        "standing_id",
        "season",
        "team_id",
        "position",
        "points",
        "wins",
    ],
}


def read_raw(name: str) -> list[Row]:
    """Return every row of ``data/raw/formula_one_<name>.csv``."""
    return read_rows(RAW_DIR / f"formula_one_{name}.csv")


def read_rows(path: Path) -> list[Row]:
    """Return every row of a CSV file as a dict keyed by column name."""
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def write_rows(name: str, rows: Iterable[Row]) -> None:
    """Write ``data/cleaned/<name>`` as UTF-8 without BOM.

    Only the columns listed in ``COLUMNS`` are written, in that order,
    so a row may carry extra keys.
    """
    path = CLEANED_DIR / name
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=COLUMNS[name],
            extrasaction="ignore",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


def three_decimals(time: str) -> str:
    """Return a Jolpica time as ``HH:MM:SS.sss``, or ``""`` if empty.

    Jolpica drops trailing zeros (``01:30:50.16`` is ``01:30:50.160``),
    so padding with zeros keeps the value and gives one format.
    """
    if not time:
        return ""
    seconds, _, fraction = time.partition(".")
    return f"{seconds}.{fraction.ljust(3, '0')}"


def index_by(rows: Iterable[Row], key: str) -> dict[str, Row]:
    """Return the rows in a dict keyed by the value of ``key``."""
    return {row[key]: row for row in rows}


def load_rounds() -> dict[str, Row]:
    """Return the rounds from ``FIRST_SEASON`` on that were not cancelled.

    Each round gets its season's year under ``season``.
    """
    years = {
        row["id"]: row["year"]
        for row in read_raw("season")
        if int(row["year"]) >= FIRST_SEASON
    }
    return {
        row["id"]: {**row, "season": years[row["season_id"]]}
        for row in read_raw("round")
        if row["season_id"] in years and row["is_cancelled"] != "t"
    }


def load_sessions(round_ids: Iterable[str]) -> dict[str, Row]:
    """Return the race and sprint sessions of the given rounds by id.

    Cancelled sessions are left out.
    """
    kept = set(round_ids)
    return {
        row["id"]: row
        for row in read_raw("session")
        if row["round_id"] in kept
        and row["type"] in SESSION_NAMES
        and row["is_cancelled"] != "t"
    }


def qualifying_results(
    round_ids: Iterable[str], driver_of_entry: dict[str, str]
) -> dict[tuple[str, str], Row]:
    """Map each (round id, driver id) to the driver's qualifying.

    ``qualifying_stage`` is the last session (Q1, Q2 or Q3) the driver
    took part in, and ``qualifying_position`` the position in it.
    Before 2023 Jolpica repeats the final qualifying position in every
    session; from 2023 it stores the rank within each session. In both
    cases the last session holds the final qualifying position.
    """
    kept = set(round_ids)
    sessions = {
        row["id"]: row
        for row in read_raw("session")
        if row["round_id"] in kept
        and row["type"] in QUALIFYING_SESSION_TYPES
        and row["is_cancelled"] != "t"
    }
    qualifying: dict[tuple[str, str], Row] = {}
    for entry in read_raw("sessionentry"):
        session = sessions.get(entry["session_id"])
        if session is None:
            continue
        driver_id = driver_of_entry[entry["round_entry_id"]]
        key = (session["round_id"], driver_id)
        stage = session["type"]
        last = qualifying.get(key, NO_QUALIFYING)["qualifying_stage"]
        if stage > last:
            qualifying[key] = {
                "qualifying_position": entry["position"],
                "qualifying_stage": stage,
            }
    return qualifying


def load_results(sessions: dict[str, Row]) -> list[Row]:
    """Return one row per driver in each kept race or sprint.

    A session entry points to a round entry, which holds the car
    number and points to a team driver (seat); the seat holds both the
    ``driver_id`` and the ``team_id``. Race rows also get the driver's
    qualifying; sprint rows leave it empty.
    """
    round_entries = index_by(read_raw("roundentry"), "id")
    seats = index_by(read_raw("teamdriver"), "id")
    driver_of_entry = {
        entry_id: seats[entry["team_driver_id"]]["driver_id"]
        for entry_id, entry in round_entries.items()
    }
    round_ids = {session["round_id"] for session in sessions.values()}
    qualifying = qualifying_results(round_ids, driver_of_entry)
    results = []
    for raw in read_raw("sessionentry"):
        session = sessions.get(raw["session_id"])
        if session is None:
            continue
        round_entry = round_entries[raw["round_entry_id"]]
        seat = seats[round_entry["team_driver_id"]]
        result = {
            "result_id": raw["id"],
            "race_id": session["round_id"],
            "session": SESSION_NAMES[session["type"]],
            "driver_id": seat["driver_id"],
            "team_id": seat["team_id"],
            "car_number": round_entry["car_number"],
            "grid": raw["grid"],
            "position": raw["position"],
            "points": raw["points"],
            "laps": raw["laps_completed"],
            "finish_time": three_decimals(raw["time"]),
            # Jolpica writes 0 when the driver set no timed lap.
            "fastest_lap_rank": (
                ""
                if raw["fastest_lap_rank"] == "0"
                else raw["fastest_lap_rank"]
            ),
            "status": raw["detail"],
            "is_classified": BOOLEANS[raw["is_classified"]],
            **NO_QUALIFYING,
        }
        if result["session"] == "race":
            key = (result["race_id"], result["driver_id"])
            result.update(qualifying.get(key, NO_QUALIFYING))
        results.append(result)
    return results


def race_rows(
    rounds: dict[str, Row], sessions: dict[str, Row], race_ids: set[str]
) -> list[Row]:
    """Return one row per round in ``race_ids``, with its session laps."""
    laps = {
        (session["round_id"], session["type"]): session["scheduled_laps"]
        for session in sessions.values()
    }
    return [
        {
            "race_id": race_id,
            "season": row["season"],
            "round": row["number"],
            "name": row["name"],
            "date": row["date"],
            "circuit_id": row["circuit_id"],
            "has_sprint": "true" if (race_id, "SR") in laps else "false",
            "race_laps": laps[race_id, "R"],
            "sprint_laps": laps.get((race_id, "SR"), ""),
        }
        for race_id, row in rounds.items()
        if race_id in race_ids
    ]


def driver_rows(driver_ids: set[str]) -> list[Row]:
    """Return the drivers in ``driver_ids``, filling empty values.

    A missing birth date comes from
    ``data/manual/driver_birthdates.csv``; a missing nationality comes
    from ``country_codes.csv``, looked up by the driver's country code.
    Both are looked up by id or code, never by row number.
    """
    birthdates = index_by(read_rows(DRIVER_BIRTHDATES), "driver_id")
    nationalities = index_by(read_rows(COUNTRY_CODES), "country_code")
    drivers = []
    for row in read_raw("driver"):
        driver_id = row["id"]
        if driver_id not in driver_ids:
            continue
        date_of_birth = row["date_of_birth"]
        if not date_of_birth and driver_id in birthdates:
            date_of_birth = birthdates[driver_id]["driver_date_of_birth"]
        nationality = row["nationality"]
        if not nationality and row["country_code"] in nationalities:
            nationality = nationalities[row["country_code"]]["nationality"]
        drivers.append(
            {
                "driver_id": driver_id,
                "code": row["abbreviation"],
                "first_name": row["forename"],
                "last_name": row["surname"],
                "date_of_birth": date_of_birth,
                "nationality": nationality,
                "country_code": row["country_code"],
                "permanent_number": row["permanent_car_number"],
            }
        )
    return drivers


def team_rows(team_ids: set[str]) -> list[Row]:
    """Return the teams in ``team_ids``."""
    return [
        {
            "team_id": row["id"],
            "name": row["name"],
            "nationality": row["nationality"],
            "country_code": row["country_code"],
        }
        for row in read_raw("team")
        if row["id"] in team_ids
    ]


def circuit_rows(circuit_ids: set[str]) -> list[Row]:
    """Return the circuits in ``circuit_ids``."""
    return [
        {
            "circuit_id": row["id"],
            "name": row["name"],
            "locality": row["locality"],
            "country": row["country"],
            "country_code": row["country_code"],
            "latitude": row["latitude"],
            "longitude": row["longitude"],
            "altitude_m": row["altitude"],
        }
        for row in read_raw("circuit")
        if row["id"] in circuit_ids
    ]


def standings_by_race(
    table: str, owner: str, sessions: dict[str, Row], race_ids: set[str]
) -> list[Row]:
    """Return the standings after each race in ``race_ids``.

    ``table`` is ``driverchampionship`` or ``teamchampionship`` and
    ``owner`` its ``driver_id`` or ``team_id``. Jolpica also stores a
    standing after each sprint; only the one after the race is kept,
    and it already counts the sprint points. Rows without a position
    (no championship place, such as McLaren in the 2007 constructors'
    championship) are left out.
    """
    standings = []
    for row in read_raw(table):
        session = sessions.get(row["session_id"])
        if (
            session is None
            or session["type"] != "R"
            or session["round_id"] not in race_ids
            or not row["position"]
        ):
            continue
        standings.append(
            {
                "standing_id": row["id"],
                "race_id": session["round_id"],
                owner: row[owner],
                "position": row["position"],
                "points": row["points"],
                "wins": row["win_count"],
            }
        )
    return standings


def standings_by_season(by_race: list[Row], races: list[Row]) -> list[Row]:
    """Return the standings after the last race of each season."""
    last_race: dict[str, Row] = {}
    for race in races:
        current = last_race.get(race["season"])
        if current is None or int(race["round"]) > int(current["round"]):
            last_race[race["season"]] = race
    season_of = {race["race_id"]: season for season, race in last_race.items()}
    return [
        {**row, "season": season_of[row["race_id"]]}
        for row in by_race
        if row["race_id"] in season_of
    ]


def main() -> None:
    """Rebuild every cleaned file, removing any older ones."""
    rounds = load_rounds()
    sessions = load_sessions(rounds)
    results = load_results(sessions)
    race_ids = {result["race_id"] for result in results}
    races = race_rows(rounds, sessions, race_ids)

    for path in CLEANED_DIR.glob("*.csv"):
        path.unlink()
    write_rows(
        "driver.csv", driver_rows({row["driver_id"] for row in results})
    )
    write_rows("team.csv", team_rows({row["team_id"] for row in results}))
    write_rows(
        "circuit.csv", circuit_rows({row["circuit_id"] for row in races})
    )
    write_rows("race.csv", races)
    write_rows("result.csv", results)
    for name, table, owner in [
        ("driver", "driverchampionship", "driver_id"),
        ("team", "teamchampionship", "team_id"),
    ]:
        by_race = standings_by_race(table, owner, sessions, race_ids)
        write_rows(f"{name}_standing_by_race.csv", by_race)
        write_rows(
            f"{name}_standing_by_season.csv",
            standings_by_season(by_race, races),
        )


if __name__ == "__main__":
    main()
