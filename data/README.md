# Data Provenance and Licence

## Source and Provenance

Formula 1 race data in `data/raw/` comes from the **[Jolpica-F1](https://github.com/jolpica/jolpica-f1)** CSV database dump (free tier).

| Item | Value |
| --- | --- |
| Download page | <https://api.jolpi.ca/data/dumps/download/> |
| File downloaded | <https://api.jolpi.ca/data/dumps/download/delayed/?dump_type=csv> |
| Dump uploaded by Jolpica | 2026-11-02 20:02 UTC |
| Downloaded | 2026-11-20 |
| Zip SHA-256 | `36e2099ca949e7438f3898f49cbf66ff0f93c752e067b18020affa5dd6e19925` |

## Licence and Attribution

The Jolpica data is © Jolpica-F1 contributors, licensed under [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-nc-sa/4.0/) ([terms](https://github.com/jolpica/jolpica-f1/blob/main/TERMS.md)). It is used here for a non-commercial university project.

**Changes:** `data/raw/` keeps an unmodified subset of 14 tables from the dump; `data/cleaned/` contains derived tables generated from `data/raw/` and `data/manual/` by `scripts/clean_data.py` under the same CC BY-NC-SA 4.0 licence. Source code in this repository is licensed under GPL-3.0 (see [LICENSE](../LICENSE)).

## Checksums (`data/raw/`)

| File | Rows | SHA-256 |
| --- | --- | --- |
| `formula_one_championshipadjustment.csv` | 3 | `035bd369d5799081bf89cbe68db7015e454b383caf63cc9b4e3b20be0713b96f` |
| `formula_one_championshipsystem.csv` | 11 | `d41e396699a8d45c85a020da4642434b6a16754326a5723d240b8478af676a9c` |
| `formula_one_circuit.csv` | 78 | `df17d7c6dac3c00dbba3f0cbe6942e9f939feb9d1f37e691d40cef85776f821a` |
| `formula_one_driver.csv` | 884 | `5ad0a9ca7dddc563e11d01e8b3725d3cd7803bdd6e3a3a6d1c96c11abbdead72` |
| `formula_one_driverchampionship.csv` | 36965 | `54a8663120645c150e416750a21c4286c1f8ab66b1b5ea75300d99ac2976fe28` |
| `formula_one_pointsystem.csv` | 24 | `cccae2ec71f73d91e45a1da87bad9c6fb220fc67744e7d1ee40a06412100c89d` |
| `formula_one_round.csv` | 1173 | `1a843144e851e61ef01f9164129f0ec48dd5802092ac74404107560e353c6154` |
| `formula_one_roundentry.csv` | 27740 | `dd151049f97fdfb0e90c17f9414ff3f2c7c416dad2c0975e11dc7268c31b2f0f` |
| `formula_one_season.csv` | 77 | `8105785c76e4e8bc87198b22ba7210de56a05dc633ce0f754ba6c2a67b594c12` |
| `formula_one_session.csv` | 5130 | `82ec374f200d093e881553d58f61f2de7216c05315b1eeee0b338392fe1e6015` |
| `formula_one_sessionentry.csv` | 52121 | `86ef541430d94420eb3b1315da6fe8f8d802c712b50783bed8b2293f6768bcf3` |
| `formula_one_team.csv` | 214 | `1ba1e7a567d6f326d249a07d15b861ecc15a0b0ad465d9790b47959adc7c1b9a` |
| `formula_one_teamchampionship.csv` | 14623 | `cb25f9136c20571566a8a672a5bf7a5a08cb2245d076e1c2514d598d9f08c827` |
| `formula_one_teamdriver.csv` | 3633 | `e6d5741421de2c24f2738400ad6033eb876087c327a870936efccf592102e1a9` |

## Directory Layout

The `data/` directory separates immutable source data, manual lookups, and generated output:

- `data/raw/`: 14 unmodified CSV tables from the Jolpica-F1 dump. Protected by `.gitattributes` (`data/raw/*.csv -text`) so bytes and SHA-256 checksums stay intact across operating systems.
- `data/manual/`: team-authored lookup tables (added in PR #23) that fill values Jolpica leaves empty:
  - `country_codes.csv`: country code to nationality. 249 rows are the `alpha_3_code` and `nationality` columns of `countries.csv` from [Imagin-io/country-nationality-list](https://github.com/Imagin-io/country-nationality-list), unchanged (the repository declares no licence; the pairs are factual data). The team added 10 sports-style codes that Jolpica uses and ISO 3166 does not: `BUL`, `DEN`, `GER`, `MON`, `NED`, `POR`, `ROC`, `RSA`, `SUI`, `URS`.
  - `driver_birthdates.csv`: birth dates of the 18 drivers whose `date_of_birth` is empty in Jolpica (2025 and 2026 practice and reserve drivers), taken from each driver's English Wikipedia article (text licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).
- `data/cleaned/`: 14 standardized CSV files generated from `data/raw/` and `data/manual/` by [scripts/clean_data.py](../scripts/clean_data.py), covering the seasons from 2006 on (see the first cleaning rule). **Never edit `data/cleaned/` by hand**: edit `scripts/clean_data.py` or `data/manual/` and rebuild.

## Rebuilding and Validating `data/cleaned/`

Rebuild all cleaned CSVs from the repository root with:

```bash
uv run python scripts/clean_data.py
```

The script uses only Python's standard library (`csv`, `pathlib`, `collections.abc`) and is validated by [tests/test_cleaned_data.py](../tests/test_cleaned_data.py) via `uv run pytest`:

- **Encoding and line endings:** plain UTF-8 without a byte order mark (BOM) and `\n` line endings, so any loader opens files cleanly with `open(path, encoding="utf-8", newline="")`.
- **Naming conventions:** lowercase `<table>.csv` filenames on disk and in git; columns use `<table>_<field>` prefixes (for example `driver_forename`, `team_members`).
- **Values and ordering:** raw Jolpica strings are copied verbatim without float coercion (`3`, never `3.0`); empty cells stay `""`; rows keep the source table order.

## Cleaning, Filtering, and Join Rules

Implemented in [scripts/clean_data.py](../scripts/clean_data.py):

0. **Seasons from 2006 (`FIRST_SEASON`):**
   - The team decided on 4 Dec 2026 to keep only the seasons from 2006 on: 2006 introduced the knockout qualifying (Q1, Q2, Q3) still used today, and earlier seasons followed other qualifying and points rules. `data/raw/` keeps the full history.
   - The cut runs down the links between tables: seasons by year, rounds by `season_id`, sessions by `round_id`, results and standings by `session_id`.
   - Drivers, teams and circuits have no date of their own: a driver or team is kept when it has a seat (`formula_one_teamdriver`) in a kept season, a circuit when a kept round is held there.
   - From 2006 to 2026 this keeps 21 seasons, 422 rounds, 452 race and sprint sessions, 9,419 results, 122 drivers, 33 teams and 39 circuits.
1. **Rounds and sessions (`round.csv`, `session.csv`):**
   - Cancelled rounds (`is_cancelled == "t"`) are removed from `round.csv`.
   - `session.csv` keeps only non-cancelled scoring sessions (`type` in `{"R", "SR"}`, Race and Sprint Race). Practice sessions are excluded for now; qualifying sessions are read only for the two qualifying columns of rule 3.
2. **Drivers (`driver.csv`):**
   - Missing `driver_date_of_birth` values are filled from `data/manual/driver_birthdates.csv` by `driver_id`.
   - Missing `driver_nationality` values are filled from `data/manual/country_codes.csv` by `driver_country_code`.
3. **Session results (`session_entry.csv`, `merged_session_info.csv`):**
   - Keeps only entries belonging to kept (`R` / `SR`) sessions.
   - Adds each result's `driver_id` and `team_id`, resolved across `round_entry_id -> formula_one_roundentry -> formula_one_teamdriver`, whose row holds both ids. Every result has both, and each points to a row of `driver.csv` and `team.csv`.
   - Finish status: `session_entry_detail` holds `Finished`, a lap deficit (`+1 Lap`) or the reason for stopping (`Engine`, `Accident`, `Disqualified`, `Withdrew`, ...), and `session_entry_is_classified` says whether the result was classified. The two differ: a driver who retired near the end can be classified (`Engine` with `t`), and unclassified results include disqualifications and withdrawals, so code that counts DNFs must state which rule it uses.
   - Preserves real Jolpica `session_entry_time` values only (estimated DNF times and rounding are not added).
   - Qualifying (`merged_session_info.csv` only, built by `qualifying_results()`): on race rows (`R`), `qualifying_stage` is the last qualifying session the driver took part in (`Q1`, `Q2` or `Q3`; `Q1` means knocked out in Q1) and `qualifying_position` the driver's position in that session, which is the final qualifying position. The rule covers both ways Jolpica stores qualifying: before 2023 it repeats the final qualifying position in every session the driver took part in, and from 2023 it stores the rank within each session. Jolpica has no qualifying lap times, and the rank within each session from 2023 is left out for now.
   - Empty qualifying cells: both columns are empty on sprint rows (`SR`; sprint qualifying is left out for now) and on the 28 race results whose driver has no qualifying entry, because the driver missed qualifying (Monaco 2021, Mick Schumacher) or was excluded from it (Abu Dhabi 2014, both Red Bull drivers). Four results have a stage but no position (Singapore 2025, Albon and Sainz; Australia 2026, Verstappen; Spain 2026, Stroll). Values are copied as Jolpica wrote them, so a few rounds from 2023 have two drivers with the same qualifying position.
4. **Driver standings (`driver_championship.csv`, `merged_driver_championship_info.csv`):**
   - Keeps standings in kept sessions where both `position` and `highest_finish` are non-empty.
   - `merged_driver_championship_info.csv` joins each standing with that driver's own result in the same session via `(session_id, driver_id)`.
   - Since 2006 every driver has at most one entry per session. Season point totals should still be summed from `session_entry.csv`: a standing row exists only when the driver has a championship position.
5. **Team standings and rosters (`team_championship.csv`, `team_members.csv`, `merged_team_championship_info.csv`):**
   - Keeps team standings in kept sessions with a non-empty `position`.
   - `team_members.csv` lists every driver each team entered from 2006 on as `Forename_Surname_DriverId`, sorted by numeric `driver_id`.
6. **Driver-team seats (`merged_driver_info.csv`):**
   - Joins every `formula_one_teamdriver` row (seat) of a kept season with its driver, team, and season metadata.

## Files in `data/cleaned/` and `data/manual/`

| File | Scope | Key joins / notes |
| --- | --- | --- |
| `data/manual/country_codes.csv` | Country code to nationality lookup | Used by `clean_data.py` to fill missing `driver_nationality` |
| `data/manual/driver_birthdates.csv` | Missing driver birth dates | Used by `clean_data.py` to fill missing `driver_date_of_birth` |
| `data/cleaned/season.csv` | Seasons from 2006 (`season_year`, `season_id`, `championship_system_id`) | From `formula_one_season.csv` |
| `data/cleaned/circuit.csv` | Circuits of the kept rounds (name, locality, altitude, longitude, country, code) | From `formula_one_circuit.csv` |
| `data/cleaned/driver.csv` | Drivers with a seat since 2006, enriched with manual birth dates and nationalities | Keyed by `driver_id` |
| `data/cleaned/team.csv` | Constructors with a seat since 2006 (name, nationality, country code) | Keyed by `team_id` |
| `data/cleaned/round.csv` | Non-cancelled race weekends since 2006 | Links to `circuit_id` |
| `data/cleaned/session.csv` | Non-cancelled Race (`R`) and Sprint (`SR`) sessions | Links to `round_id` |
| `data/cleaned/session_entry.csv` | Driver entries for kept sessions | Includes `driver_id` and `team_id` resolved via `round_entry_id` |
| `data/cleaned/driver_championship.csv` | Driver championship snapshots after kept sessions | Joined with session, round, and circuit info |
| `data/cleaned/team_championship.csv` | Constructor championship snapshots with non-empty `position` | Links to `session_id` and `team_id` |
| `data/cleaned/team_members.csv` | Drivers per team since 2006 (`Forename_Surname_DriverId`) | Keyed by `team_id` |
| `data/cleaned/merged_session_info.csv` | Denormalized session entries with session, round, and circuit | Built from kept `session_entry` rows, with `driver_id`, `team_id`, `qualifying_position` and `qualifying_stage` |
| `data/cleaned/merged_driver_championship_info.csv` | Driver standings paired with the driver's session result | One result per driver per session (see shared-drive note) |
| `data/cleaned/merged_team_championship_info.csv` | Constructor standings paired with team roster, round, and circuit | Filtered to kept sessions |
| `data/cleaned/merged_driver_info.csv` | Every driver-team-season pairing since 2006 | Built from `formula_one_teamdriver.csv` |
