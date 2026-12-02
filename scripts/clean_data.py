"""Rebuild ``data/cleaned/`` from the Jolpica tables in ``data/raw/``.

Run from the repository root with ``uv run python scripts/clean_data.py``.

Every output file is plain UTF-8 without a byte order mark (BOM) and
uses ``\\n`` line endings, so any loader can open it with
``open(path, encoding="utf-8", newline="")``. Values are copied as
text exactly as Jolpica wrote them (``3``, never ``3.0``), and an
empty cell means Jolpica has no value. Rows keep the order of the raw
table they come from.

The hand-made inputs in ``data/manual/`` fill values Jolpica leaves
empty; they are documented in ``data/README.md``.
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

# Race and sprint race sessions: the only ones that score points.
SCORING_SESSION_TYPES = {"R", "SR"}

# Raw column -> cleaned column, one mapping per raw table.
SEASON_COLUMNS = {
    "year": "season_year",
    "id": "season_id",
    "championship_system_id": "championship_system_id",
}
CIRCUIT_COLUMNS = {
    "name": "circuit_name",
    "locality": "circuit_locality",
    "altitude": "circuit_altitude",
    "longitude": "circuit_longitude",
    "country": "circuit_country",
    "country_code": "circuit_country_code",
    "id": "circuit_id",
}
DRIVER_COLUMNS = {
    "forename": "driver_forename",
    "surname": "driver_surname",
    "date_of_birth": "driver_date_of_birth",
    "nationality": "driver_nationality",
    "country_code": "driver_country_code",
    "id": "driver_id",
}
TEAM_COLUMNS = {
    "name": "team_name",
    "nationality": "team_nationality",
    "country_code": "team_country_code",
    "id": "team_id",
}
ROUND_COLUMNS = {
    "name": "round_name",
    "number": "round_number",
    "race_number": "round_race_number",
    "date": "round_date",
    "circuit_id": "circuit_id",
    "id": "round_id",
}
SESSION_COLUMNS = {
    "scheduled_laps": "session_scheduled_laps",
    "type": "session_type",
    "number": "session_number",
    "round_id": "round_id",
    "id": "session_id",
}
SESSION_ENTRY_COLUMNS = {
    "time": "session_entry_time",
    "position": "session_entry_position",
    "grid": "session_entry_grid",
    "points": "session_entry_points",
    "laps_completed": "session_entry_laps_completed",
    "detail": "session_entry_detail",
    "is_classified": "session_entry_is_classified",
    "is_eligible_for_points": "session_entry_is_eligible_for_points",
    "id": "session_entry_id",
    "session_id": "session_id",
}
DRIVER_CHAMPIONSHIP_COLUMNS = {
    "highest_finish": "driver_championship_highest_finish",
    "points": "driver_championship_points",
    "position": "driver_championship_position",
    "win_count": "driver_championship_win_count",
    "year": "driver_championship_year",
    "id": "driver_championship_id",
    "driver_id": "driver_id",
    "session_id": "session_id",
}
TEAM_CHAMPIONSHIP_COLUMNS = {
    "points": "team_championship_points",
    "position": "team_championship_position",
    "win_count": "team_championship_win_count",
    "id": "team_championship_id",
    "session_id": "session_id",
    "team_id": "team_id",
}

# Column groups reused by the merged files.
CIRCUIT_INFO = [
    "circuit_name",
    "circuit_locality",
    "circuit_altitude",
    "circuit_longitude",
    "circuit_country",
    "circuit_country_code",
]
ROUND_INFO = ["round_name", "round_number", "round_race_number", "round_date"]
DRIVER_INFO = [
    "driver_forename",
    "driver_surname",
    "driver_date_of_birth",
    "driver_nationality",
    "driver_country_code",
]
TEAM_INFO = ["team_name", "team_nationality", "team_country_code"]
SESSION_ENTRY_RESULTS = [
    "session_entry_position",
    "session_entry_grid",
    "session_entry_points",
    "session_entry_laps_completed",
    "session_entry_detail",
    "session_entry_is_classified",
    "session_entry_is_eligible_for_points",
]


def read_raw(name: str) -> list[Row]:
    """Return every row of ``data/raw/formula_one_<name>.csv``."""
    return read_rows(RAW_DIR / f"formula_one_{name}.csv")


def read_rows(path: Path) -> list[Row]:
    """Return every row of a CSV file as a dict keyed by column name."""
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def write_rows(name: str, fieldnames: list[str], rows: Iterable[Row]) -> None:
    """Write ``data/cleaned/<name>`` as UTF-8 without BOM.

    Only the columns in ``fieldnames`` are written, in that order, so a
    row may carry extra keys from the tables it was joined with.
    """
    path = CLEANED_DIR / name
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


def rename(rows: Iterable[Row], columns: dict[str, str]) -> list[Row]:
    """Keep only the mapped columns of each row, under their new names."""
    return [{new: row[old] for old, new in columns.items()} for row in rows]


def index_by(rows: Iterable[Row], key: str) -> dict[str, Row]:
    """Return the rows in a dict keyed by the value of ``key``."""
    return {row[key]: row for row in rows}


def load_seasons() -> list[Row]:
    """Return every season."""
    return rename(read_raw("season"), SEASON_COLUMNS)


def load_circuits() -> list[Row]:
    """Return every circuit."""
    return rename(read_raw("circuit"), CIRCUIT_COLUMNS)


def load_drivers() -> list[Row]:
    """Return every driver, filling values Jolpica leaves empty.

    A missing birth date comes from
    ``data/manual/driver_birthdates.csv``; a missing nationality comes
    from ``country_codes.csv``, looked up by the driver's country code.
    """
    drivers = rename(read_raw("driver"), DRIVER_COLUMNS)
    birthdates = index_by(read_rows(DRIVER_BIRTHDATES), "driver_id")
    nationalities = index_by(read_rows(COUNTRY_CODES), "country_code")
    for driver in drivers:
        driver_id = driver["driver_id"]
        if not driver["driver_date_of_birth"] and driver_id in birthdates:
            date = birthdates[driver_id]["driver_date_of_birth"]
            driver["driver_date_of_birth"] = date
        code = driver["driver_country_code"]
        if not driver["driver_nationality"] and code in nationalities:
            nationality = nationalities[code]["nationality"]
            driver["driver_nationality"] = nationality
    return drivers


def load_teams() -> list[Row]:
    """Return every team."""
    return rename(read_raw("team"), TEAM_COLUMNS)


def load_rounds() -> list[Row]:
    """Return every round that was not cancelled."""
    kept = [row for row in read_raw("round") if row["is_cancelled"] != "t"]
    return rename(kept, ROUND_COLUMNS)


def load_sessions() -> list[Row]:
    """Return the race and sprint sessions that were not cancelled."""
    kept = [
        row
        for row in read_raw("session")
        if row["type"] in SCORING_SESSION_TYPES and row["is_cancelled"] != "t"
    ]
    return rename(kept, SESSION_COLUMNS)


def team_driver_of_entry() -> dict[str, Row]:
    """Map each round entry id to its team driver row.

    A session entry points to a round entry, which points to a team
    driver; that row holds both the ``driver_id`` and the ``team_id``.
    """
    team_drivers = index_by(read_raw("teamdriver"), "id")
    return {
        entry["id"]: team_drivers[entry["team_driver_id"]]
        for entry in read_raw("roundentry")
    }


def team_members(drivers: dict[str, Row]) -> list[Row]:
    """Return one row per team listing every driver it ever entered.

    Each member is written as ``Forename_Surname_DriverId``, sorted by
    driver id; teams appear in the order they first show up in Jolpica.
    """
    members: dict[str, set[str]] = {}
    for row in read_raw("teamdriver"):
        members.setdefault(row["team_id"], set()).add(row["driver_id"])
    result = []
    for team_id, driver_ids in members.items():
        labels = []
        for driver_id in sorted(driver_ids, key=int):
            driver = drivers[driver_id]
            forename = driver["driver_forename"]
            surname = driver["driver_surname"]
            labels.append(f"{forename}_{surname}_{driver_id}")
        result.append({"team_id": team_id, "team_members": ", ".join(labels)})
    return result


def with_session_details(
    row: Row,
    sessions: dict[str, Row],
    rounds: dict[str, Row],
    circuits: dict[str, Row],
) -> Row:
    """Return ``row`` joined with its session, round and circuit."""
    session = sessions[row["session_id"]]
    race = rounds[session["round_id"]]
    return {**row, **session, **race, **circuits[race["circuit_id"]]}


def main() -> None:
    """Rebuild every cleaned file."""
    seasons = load_seasons()
    circuits = load_circuits()
    drivers = load_drivers()
    teams = load_teams()
    rounds = load_rounds()
    sessions = load_sessions()

    season_by_id = index_by(seasons, "season_id")
    circuit_by_id = index_by(circuits, "circuit_id")
    driver_by_id = index_by(drivers, "driver_id")
    team_by_id = index_by(teams, "team_id")
    round_by_id = index_by(rounds, "round_id")
    session_by_id = index_by(sessions, "session_id")

    write_rows("season.csv", list(SEASON_COLUMNS.values()), seasons)
    write_rows("circuit.csv", list(CIRCUIT_COLUMNS.values()), circuits)
    write_rows("driver.csv", list(DRIVER_COLUMNS.values()), drivers)
    write_rows("team.csv", list(TEAM_COLUMNS.values()), teams)
    write_rows("round.csv", list(ROUND_COLUMNS.values()), rounds)
    write_rows("session.csv", list(SESSION_COLUMNS.values()), sessions)

    # Results of the kept sessions, plus the driver and team of each.
    entry_team_driver = team_driver_of_entry()
    entries = []
    for raw in read_raw("sessionentry"):
        if raw["session_id"] in session_by_id:
            entry = rename([raw], SESSION_ENTRY_COLUMNS)[0]
            team_driver = entry_team_driver[raw["round_entry_id"]]
            entry["driver_id"] = team_driver["driver_id"]
            entry["team_id"] = team_driver["team_id"]
            entries.append(entry)
    write_rows(
        "session_entry.csv",
        [*SESSION_ENTRY_COLUMNS.values(), "driver_id", "team_id"],
        entries,
    )
    write_rows(
        "merged_session_info.csv",
        [
            "session_scheduled_laps",
            "session_type",
            "session_number",
            "session_entry_time",
            *SESSION_ENTRY_RESULTS,
            *ROUND_INFO,
            "round_id",
            "session_id",
            "session_entry_id",
            "circuit_id",
            "driver_id",
            "team_id",
        ],
        (
            with_session_details(
                entry, session_by_id, round_by_id, circuit_by_id
            )
            for entry in entries
        ),
    )

    # Standings after each kept session, for drivers with a position.
    driver_standings = rename(
        (
            row
            for row in read_raw("driverchampionship")
            if row["session_id"] in session_by_id
            and row["position"]
            and row["highest_finish"]
        ),
        DRIVER_CHAMPIONSHIP_COLUMNS,
    )
    standings_details = [
        with_session_details(row, session_by_id, round_by_id, circuit_by_id)
        for row in driver_standings
    ]
    write_rows(
        "driver_championship.csv",
        [
            "driver_championship_highest_finish",
            "driver_championship_points",
            "driver_championship_position",
            "driver_championship_win_count",
            "driver_championship_year",
            "session_scheduled_laps",
            "session_type",
            "session_number",
            *ROUND_INFO,
            *CIRCUIT_INFO,
            "driver_championship_id",
            "driver_id",
            "session_id",
            "round_id",
            "circuit_id",
        ],
        standings_details,
    )

    # Join each standing with that driver's own result in the session.
    # Shared drives (1950s) give a driver two entries in one session:
    # the first one in Jolpica's order, the better placed, is used.
    entry_of_driver: dict[tuple[str, str], Row] = {}
    for entry in entries:
        key = (entry["session_id"], entry["driver_id"])
        entry_of_driver.setdefault(key, entry)
    no_entry = dict.fromkeys(
        ["session_entry_time", "session_entry_id", *SESSION_ENTRY_RESULTS],
        "",
    )
    write_rows(
        "merged_driver_championship_info.csv",
        [
            *DRIVER_INFO,
            "driver_championship_year",
            "driver_championship_position",
            "driver_championship_points",
            "driver_championship_win_count",
            "driver_championship_highest_finish",
            *ROUND_INFO,
            *CIRCUIT_INFO,
            "session_type",
            "session_number",
            "session_scheduled_laps",
            "session_entry_grid",
            "session_entry_position",
            "session_entry_time",
            "session_entry_points",
            "session_entry_laps_completed",
            "session_entry_detail",
            "session_entry_is_classified",
            "session_entry_is_eligible_for_points",
            "driver_championship_id",
            "driver_id",
            "round_id",
            "circuit_id",
            "session_id",
            "session_entry_id",
        ],
        (
            {
                **row,
                **driver_by_id[row["driver_id"]],
                **entry_of_driver.get(
                    (row["session_id"], row["driver_id"]), no_entry
                ),
            }
            for row in standings_details
        ),
    )

    # Team standings: every session with a position, merged only for
    # the kept sessions.
    team_standings = rename(
        (row for row in read_raw("teamchampionship") if row["position"]),
        TEAM_CHAMPIONSHIP_COLUMNS,
    )
    write_rows(
        "team_championship.csv",
        list(TEAM_CHAMPIONSHIP_COLUMNS.values()),
        team_standings,
    )
    members = team_members(driver_by_id)
    write_rows("team_members.csv", ["team_id", "team_members"], members)
    members_by_team = index_by(members, "team_id")
    write_rows(
        "merged_team_championship_info.csv",
        [
            *TEAM_INFO,
            "team_members",
            "team_championship_points",
            "team_championship_position",
            "team_championship_win_count",
            *CIRCUIT_INFO,
            *ROUND_INFO,
            "session_scheduled_laps",
            "session_type",
            "session_number",
            "team_championship_id",
            "team_id",
            "circuit_id",
            "round_id",
            "session_id",
        ],
        (
            {
                **with_session_details(
                    row, session_by_id, round_by_id, circuit_by_id
                ),
                **team_by_id[row["team_id"]],
                **members_by_team[row["team_id"]],
            }
            for row in team_standings
            if row["session_id"] in session_by_id
        ),
    )

    # Every driver's seat in every season.
    write_rows(
        "merged_driver_info.csv",
        [
            *DRIVER_INFO,
            *TEAM_INFO,
            "season_year",
            "driver_id",
            "season_id",
            "team_id",
            "championship_system_id",
        ],
        (
            {
                **driver_by_id[row["driver_id"]],
                **team_by_id[row["team_id"]],
                **season_by_id[row["season_id"]],
            }
            for row in read_raw("teamdriver")
        ),
    )


if __name__ == "__main__":
    main()
