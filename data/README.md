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
  - `driver_birthdates.csv`: birth dates of the 18 drivers whose `date_of_birth` is empty in Jolpica (2025 and 2026 practice and reserve drivers), taken from each driver's English Wikipedia article (text licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)). Rows are matched by `driver_id`, and a test checks that each row names the same driver as Jolpica.
  - Since #37 no driver with a race or sprint result needs either file (the 18 drivers above only drove in practice), so both fill nothing today; `scripts/clean_data.py` still applies them, so they fill values again if `FIRST_SEASON` or the dump changes.
- `data/cleaned/`: 9 tidy CSV tables generated from `data/raw/` and `data/manual/` by [scripts/clean_data.py](../scripts/clean_data.py), covering the seasons from 2006 on. **Never edit `data/cleaned/` by hand**: edit `scripts/clean_data.py` or `data/manual/` and rebuild. The script deletes every CSV in `data/cleaned/` before writing, so the folder always holds exactly these 9 files.
- `tools/csv_Cleaner_notebook.html`: the team's first cleaning notebook (#39), kept as a record. It is not run.

## Rebuilding and Validating `data/cleaned/`

Rebuild all cleaned CSVs from the repository root with:

```bash
uv run python scripts/clean_data.py
```

The script uses only Python's standard library (`csv`, `pathlib`, `collections.abc`) and is validated by [tests/test_cleaned_data.py](../tests/test_cleaned_data.py) via `uv run pytest`:

- **Encoding and line endings:** plain UTF-8 without a byte order mark (BOM) and `\n` line endings, so any loader opens files cleanly with `open(path, encoding="utf-8", newline="")`.
- **Names:** lowercase `snake_case` file and column names in whole words, with no table prefix on ordinary columns (`first_name` in `driver.csv`). Every file starts with its own key, and a key keeps the same name in every file. Booleans start with `is_` or `has_`; units are in the name when not obvious (`altitude_m`).
- **Values:** Jolpica's strings are copied verbatim (`3`, never `3.0`); only its codes become words (`R` and `SR` become `race` and `sprint`, `t` and `f` become `true` and `false`), a fastest lap rank of `0` (no timed lap) becomes an empty cell, and times get three decimals (Jolpica drops trailing zeros, so `01:30:50.16` becomes `01:30:50.160`). Dates are `YYYY-MM-DD`. An empty cell means there is no value, and only the columns marked "may be empty" below have empty cells. Rows keep the order of the raw table they come from.
- **Ids:** every id is Jolpica's id, unchanged, so the tables link to each other and to `data/raw/` by the same values. The tests check that each id points to an existing row, that each key is unique, and that each row matches the raw row with the same id.
- **Official results:** for every season from 2006 to 2025 the number of races and both champions match formula1.com.
- **Column guide:** the tables below list exactly the columns of each file, in order; a test fails if a column is added, removed or renamed without updating this guide.

## Cleaning, Filtering, and Join Rules

Implemented in [scripts/clean_data.py](../scripts/clean_data.py):

1. **Seasons from 2006 (`FIRST_SEASON`):** the team decided on 4 Dec 2026 to keep only the seasons from 2006 on: 2006 introduced the knockout qualifying (Q1, Q2, Q3) still used today, and earlier seasons followed other qualifying and points rules. `data/raw/` keeps the full history.
2. **Only what has results:** a race is kept when it has at least one race or sprint result, and drivers, teams and circuits are kept when a kept race uses them. Cancelled rounds and sessions are left out, and so are the last four 2026 Grands Prix (Brazil to Abu Dhabi), which have no results in the 2 Nov dump. Practice sessions are left out; qualifying sessions are read only for the two qualifying columns of `result.csv`. From 2006 to 2026 this keeps 418 races (30 with a sprint), 9,419 results, 104 drivers, 33 teams and 39 circuits.
3. **Results:** each result's `driver_id`, `team_id` and `car_number` come from its entry in Jolpica: `round_entry_id` leads to `formula_one_roundentry` (car number), whose `team_driver_id` leads to `formula_one_teamdriver` (driver and team). Every result has all three.
4. **Finish status:** `status` holds `Finished` for a driver who finished on the lead lap, and `is_classified` says whether the result was classified. For everyone else, Jolpica changed what it writes in 2023. Until 2022, `status` holds the lap deficit (`+1 Lap`, `+2 Laps`) or the reason for stopping (`Engine`, `Accident`, `Disqualified`, `Withdrew`, ...). From 2023 it holds `Lapped` without the number of laps and, for most drivers who stopped, only `Retired` without a reason, so laps behind come from comparing `laps` with the winner's `laps`; three 2026 results say `Lapped` but are not classified (Stroll in Australia, Albon in Barcelona, Hülkenberg in the Dutch sprint). `status` and `is_classified` differ: a driver who retired near the end can be classified (`Engine` with `true`), and most disqualifications and withdrawals are not classified, but a few are (the disqualifications after the 2023 United States and 2024 Belgian Grands Prix, and one withdrawal each in 2013 and 2020), so code that counts DNFs must state which rule it uses.
5. **Qualifying:** on race rows, `qualifying_stage` is the last qualifying session the driver took part in (`Q1`, `Q2` or `Q3`; `Q1` means knocked out in Q1) and `qualifying_position` the driver's position in it, which is the final qualifying position. This covers both ways Jolpica stores qualifying: before 2023 it repeats the final position in every session the driver took part in, and from 2023 it stores the rank within each session. Jolpica has no qualifying lap times. Both columns are empty on sprint rows (sprint qualifying is left out for now) and on the 28 race results whose driver has no qualifying entry, because the driver missed qualifying (Monaco 2021, Mick Schumacher) or was excluded from it (Abu Dhabi 2014, both Red Bull drivers). Four results have a stage but no position (Singapore 2025, Albon and Sainz; Australia 2026, Verstappen; Spain 2026, Stroll). A few rounds from 2023 have two drivers with the same qualifying position, as Jolpica wrote them.
6. **Standings:** Jolpica stores a standing after every race and every sprint. The `_by_race` files keep only the standing after the race, which already counts that weekend's sprint points, so each race has one row per driver or team. Rows without a championship position are left out (McLaren in the 2007 constructors' championship, from which it was excluded). The `_by_season` files hold the standing after the last race of each season in the data; for 2026 that is the Mexico City Grand Prix on 1 Nov, not the final championship.
7. **Official standings and summed points:** the standings are Jolpica's official tables, including championship penalties, so they do not always equal the sum of `points` in `result.csv`: McLaren 2007 has no constructors' standing (its results add up to 218 points), and Racing Point 2020 has 195 official points against 210 summed. `data/raw/formula_one_championshipadjustment.csv` lists these penalties.

## Column Guide

Types: `integer` and `decimal` are numbers written as text, `date` is `YYYY-MM-DD`, `boolean` is `true` or `false`. Examples come from Lewis Hamilton, Ferrari, Silverstone and the 2024 Austrian Grand Prix.

### `driver.csv`

One row per driver with at least one race or sprint result.

| Column | Type | Example | Meaning |
| --- | --- | --- | --- |
| `driver_id` | integer | `795` | Jolpica's driver id; key |
| `code` | text | `HAM` | three-letter code shown on timing screens |
| `first_name` | text | `Lewis` | first name |
| `last_name` | text | `Hamilton` | last name |
| `date_of_birth` | date | `1985-01-07` | date of birth |
| `nationality` | text | `British` | nationality |
| `country_code` | text | `GBR` | three-letter country code |
| `permanent_number` | integer | `44` | permanent car number; may be empty: numbers began in 2014, so it is empty for the 40 drivers whose last season was before then |

### `team.csv`

One row per team (constructor) with at least one result. A team that changed name has a new row, with a new id.

| Column | Type | Example | Meaning |
| --- | --- | --- | --- |
| `team_id` | integer | `6` | Jolpica's team id; key |
| `name` | text | `Ferrari` | team name |
| `nationality` | text | `Italian` | nationality |
| `country_code` | text | `ITA` | three-letter country code |

### `circuit.csv`

One row per circuit of a kept race.

| Column | Type | Example | Meaning |
| --- | --- | --- | --- |
| `circuit_id` | integer | `1` | Jolpica's circuit id; key |
| `name` | text | `Silverstone Circuit` | circuit name |
| `locality` | text | `Silverstone` | town or city |
| `country` | text | `UK` | country |
| `country_code` | text | `GBR` | three-letter country code |
| `latitude` | decimal | `52.0786` | latitude in degrees |
| `longitude` | decimal | `-1.01694` | longitude in degrees |
| `altitude_m` | integer | `153` | altitude in metres |

### `race.csv`

One row per Grand Prix weekend with results.

| Column | Type | Example | Meaning |
| --- | --- | --- | --- |
| `race_id` | integer | `1112` | Jolpica's round id; key |
| `season` | integer | `2024` | season (year) |
| `round` | integer | `11` | round number within the season |
| `name` | text | `Austrian Grand Prix` | Grand Prix name |
| `date` | date | `2024-06-30` | race day |
| `circuit_id` | integer | `34` | circuit, in `circuit.csv` |
| `has_sprint` | boolean | `true` | whether the weekend had a sprint |
| `race_laps` | integer | `71` | scheduled race laps |
| `sprint_laps` | integer | `23` | scheduled sprint laps; may be empty: empty when there was no sprint |

### `result.csv`

One row per driver in one race or sprint. Teammates are the drivers with the same `team_id` in the same `race_id`.

| Column | Type | Example | Meaning |
| --- | --- | --- | --- |
| `result_id` | integer | `46107` | Jolpica's session entry id; key |
| `race_id` | integer | `1112` | race weekend, in `race.csv` |
| `session` | text | `race` | `race` or `sprint` |
| `driver_id` | integer | `847` | driver, in `driver.csv` |
| `team_id` | integer | `48` | team, in `team.csv` |
| `car_number` | integer | `63` | car number in this race |
| `grid` | integer | `3` | starting position; `0` means a start from the pit lane; two drivers have grid `17` at the 2015 Italian (Sainz, Nasr) and Russian (Stevens, Ericsson) Grands Prix, as Jolpica wrote them |
| `position` | integer | `1` | finishing position, also given to unclassified drivers |
| `points` | decimal | `25` | points scored (`12.5` for half points) |
| `laps` | integer | `71` | laps completed |
| `finish_time` | text | `01:24:22.798` | the driver's race time as `HH:MM:SS.sss`; may be empty: filled for every `Finished` result; until 2022 empty for almost every other result, from 2023 also filled for every `Lapped` result and for most `Retired` ones, where it is the time when the driver stopped (rule 4) |
| `fastest_lap_rank` | integer | `5` | rank of the driver's fastest lap in this race or sprint; `1` is the fastest lap of the session, which scored a bonus point from 2019 to 2024 (already included in `points`); may be empty: empty for drivers without a timed lap (Jolpica writes `0` from 2011, which would sort first, so it becomes an empty cell), for every driver at the 2021 Belgian Grand Prix (run only behind the safety car), for the 2021 to 2023 sprints and for Kvyat at the 2015 Russian Grand Prix, who finished fifth but has no timed lap in Jolpica |
| `status` | text | `Finished` | `Finished`, a lap deficit (`+1 Lap`, until 2022), `Lapped` (from 2023) or the reason for stopping, often only `Retired` from 2023 (rule 4) |
| `is_classified` | boolean | `true` | whether the result was classified (rule 4) |
| `qualifying_position` | integer | `3` | final qualifying position; may be empty: see rule 5 |
| `qualifying_stage` | text | `Q3` | last qualifying session reached: `Q1`, `Q2` or `Q3`; may be empty: see rule 5 |

### `driver_standing_by_race.csv`

One row per driver in the championship after each race (rule 6).

| Column | Type | Example | Meaning |
| --- | --- | --- | --- |
| `standing_id` | integer | `459945` | Jolpica's driver championship id; key |
| `race_id` | integer | `1112` | race after which the standing applies, in `race.csv` |
| `driver_id` | integer | `831` | driver, in `driver.csv` |
| `position` | integer | `1` | championship position |
| `points` | decimal | `237` | championship points so far |
| `wins` | integer | `7` | race wins so far |

### `driver_standing_by_season.csv`

One row per driver in the championship at the end of each season (rule 6). Each row equals the season's last row in `driver_standing_by_race.csv`.

| Column | Type | Example | Meaning |
| --- | --- | --- | --- |
| `standing_id` | integer | `460300` | Jolpica's driver championship id; key |
| `season` | integer | `2024` | season (year) |
| `driver_id` | integer | `831` | driver, in `driver.csv` |
| `position` | integer | `1` | final championship position |
| `points` | decimal | `437` | final championship points |
| `wins` | integer | `9` | race wins in the season |

### `team_standing_by_race.csv`

One row per team in the constructors' championship after each race (rule 6).

| Column | Type | Example | Meaning |
| --- | --- | --- | --- |
| `standing_id` | integer | `210628` | Jolpica's team championship id; key |
| `race_id` | integer | `1112` | race after which the standing applies, in `race.csv` |
| `team_id` | integer | `191` | team, in `team.csv` |
| `position` | integer | `1` | championship position |
| `points` | decimal | `355` | championship points so far |
| `wins` | integer | `7` | race wins so far |

### `team_standing_by_season.csv`

One row per team in the constructors' championship at the end of each season (rule 6). Each row equals the season's last row in `team_standing_by_race.csv`.

| Column | Type | Example | Meaning |
| --- | --- | --- | --- |
| `standing_id` | integer | `210788` | Jolpica's team championship id; key |
| `season` | integer | `2024` | season (year) |
| `team_id` | integer | `117` | team, in `team.csv` |
| `position` | integer | `1` | final championship position |
| `points` | decimal | `666` | final championship points |
| `wins` | integer | `6` | race wins in the season |
