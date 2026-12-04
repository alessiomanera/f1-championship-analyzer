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

Only the seasons from ``FIRST_SEASON`` on are kept. Rounds are cut by
season, sessions by round, and results and standings by session.
Drivers, teams and circuits have no date of their own: a driver or
team is kept when it has a seat in a kept season, a circuit when a
kept round is held there.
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

# Race and sprint race sessions: the only ones that score points.
SCORING_SESSION_TYPES = {"R", "SR"}

# Qualifying sessions; as text "Q1" < "Q2" < "Q3", so the greatest
# is the last session a driver took part in. Sprint qualifying (SQ1
# to SQ3) is left out for now.
QUALIFYING_SESSION_TYPES = {"Q1", "Q2", "Q3"}
NO_QUALIFYING = {"qualifying_position": "", "qualifying_stage": ""}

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
    """Return the seasons from ``FIRST_SEASON`` on."""
    kept = [
        row for row in read_raw("season") if int(row["year"]) >= FIRST_SEASON
    ]
    return rename(kept, SEASON_COLUMNS)


def load_circuits(circuit_ids: set[str]) -> list[Row]:
    """Return the circuits whose id is in ``circuit_ids``."""
    kept = [row for row in read_raw("circuit") if row["id"] in circuit_ids]
    return rename(kept, CIRCUIT_COLUMNS)


def load_drivers(driver_ids: set[str]) -> list[Row]:
    """Return the drivers in ``driver_ids``, filling empty values.

    A missing birth date comes from
    ``data/manual/driver_birthdates.csv``; a missing nationality comes
    from ``country_codes.csv``, looked up by the driver's country code.
    """
    kept = [row for row in read_raw("driver") if row["id"] in driver_ids]
    drivers = rename(kept, DRIVER_COLUMNS)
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


def load_teams(team_ids: set[str]) -> list[Row]:
    """Return the teams whose id is in ``team_ids``."""
    kept = [row for row in read_raw("team") if row["id"] in team_ids]
    return rename(kept, TEAM_COLUMNS)


def load_rounds(season_ids: set[str]) -> list[Row]:
    """Return the rounds of the given seasons that were not cancelled."""
    kept = [
        row
        for row in read_raw("round")
        if row["season_id"] in season_ids and row["is_cancelled"] != "t"
    ]
    return rename(kept, ROUND_COLUMNS)


def load_sessions(round_ids: set[str]) -> list[Row]:
    """Return the race and sprint sessions of the given rounds.

    Cancelled sessions are left out.
    """
    kept = [
        row
        for row in read_raw("session")
        if row["round_id"] in round_ids
        and row["type"] in SCORING_SESSION_TYPES
        and row["is_cancelled"] != "t"
    ]
    return rename(kept, SESSION_COLUMNS)


def load_team_drivers(season_ids: set[str]) -> list[Row]:
    """Return the raw team driver rows (seats) of the given seasons."""
    return [
        row for row in read_raw("teamdriver") if row["season_id"] in season_ids
    ]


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


def qualifying_results(
    round_ids: set[str], entry_team_driver: dict[str, Row]
) -> dict[tuple[str, str], Row]:
    """Map each (round id, driver id) to the driver's qualifying.

    ``qualifying_stage`` is the last session (Q1, Q2 or Q3) the driver
    took part in, and ``qualifying_position`` the position in it.
    Before 2023 Jolpica repeats the final qualifying position in every
    session; from 2023 it stores the rank within each session. In both
    cases the last session holds the final qualifying position.
    """
    sessions = {
        row["id"]: row
        for row in read_raw("session")
        if row["round_id"] in round_ids
        and row["type"] in QUALIFYING_SESSION_TYPES
        and row["is_cancelled"] != "t"
    }
    qualifying: dict[tuple[str, str], Row] = {}
    for entry in read_raw("sessionentry"):
        session = sessions.get(entry["session_id"])
        if session is None:
            continue
        driver_id = entry_team_driver[entry["round_entry_id"]]["driver_id"]
        key = (session["round_id"], driver_id)
        stage = session["type"]
        last = qualifying.get(key, NO_QUALIFYING)["qualifying_stage"]
        if stage > last:
            qualifying[key] = {
                "qualifying_position": entry["position"],
                "qualifying_stage": stage,
            }
    return qualifying


def with_qualifying(row: Row, qualifying: dict[tuple[str, str], Row]) -> Row:
    """Return ``row`` with its driver's qualifying, on race rows only."""
    if row["session_type"] != "R":
        return {**row, **NO_QUALIFYING}
    key = (row["round_id"], row["driver_id"])
    return {**row, **qualifying.get(key, NO_QUALIFYING)}


def team_members(
    team_drivers: list[Row], drivers: dict[str, Row]
) -> list[Row]:
    """Return one row per team listing every driver in ``team_drivers``.

    Each member is written as ``Forename_Surname_DriverId``, sorted by
    driver id; teams appear in the order they first show up in Jolpica.
    """
    members: dict[str, set[str]] = {}
    for row in team_drivers:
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
    season_ids = {row["season_id"] for row in seasons}
    rounds = load_rounds(season_ids)
    sessions = load_sessions({row["round_id"] for row in rounds})
    team_drivers = load_team_drivers(season_ids)
    circuits = load_circuits({row["circuit_id"] for row in rounds})
    drivers = load_drivers({row["driver_id"] for row in team_drivers})
    teams = load_teams({row["team_id"] for row in team_drivers})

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
    qualifying = qualifying_results(set(round_by_id), entry_team_driver)
    write_rows(
        "merged_session_info.csv",
        [
            "session_scheduled_laps",
            "session_type",
            "session_number",
            "session_entry_time",
            *SESSION_ENTRY_RESULTS,
            "qualifying_position",
            "qualifying_stage",
            *ROUND_INFO,
            "round_id",
            "session_id",
            "session_entry_id",
            "circuit_id",
            "driver_id",
            "team_id",
        ],
        (
            with_qualifying(
                with_session_details(
                    entry, session_by_id, round_by_id, circuit_by_id
                ),
                qualifying,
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
    # Since 2006 a driver has at most one entry per session; if Jolpica
    # ever lists two, the first one in its order is used.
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

    # Team standings after each kept session, for teams with a position.
    team_standings = rename(
        (
            row
            for row in read_raw("teamchampionship")
            if row["session_id"] in session_by_id and row["position"]
        ),
        TEAM_CHAMPIONSHIP_COLUMNS,
    )
    write_rows(
        "team_championship.csv",
        list(TEAM_CHAMPIONSHIP_COLUMNS.values()),
        team_standings,
    )
    members = team_members(team_drivers, driver_by_id)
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
        ),
    )

    # Every driver's seat in every kept season.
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
            for row in team_drivers
        ),
    )


if __name__ == "__main__":
    main()
