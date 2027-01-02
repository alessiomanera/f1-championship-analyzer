# Changelog

All notable changes to this project are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/): each release merged into `main` gets the next minor version (`v0.1.0`, `v0.2.0`, and so on, up to `v1.0.0` for the final submission).

## [Unreleased]

### Added

- PNG-to-ASCII converter in `src/f1_championship_analyzer/frontend/PNG_to_ASCII/` (#55): it crops a picture to a square, portrait or landscape shape, maps each pixel's brightness to a character and prints the ASCII art, or writes it to a file with `--output`. Six sample driver photos in `src/f1_championship_analyzer/frontend/drivers_images/`. `pillow` is added as a runtime dependency to read the images. Tests in `tests/test_png_to_ascii.py`.
- ASCII art for drivers, circuits, flags and team logos in `data/ASCII/` (#66), keyed by the ids of `data/cleaned/` (#84): `driver_id`, `circuit_id`, `country_code` and `team_id`. The id is the start of the image name (`830_carlos_sainz.png`). `ascii_categories_runner.py` exports every category with one shared exporter: an unreadable image is logged and skipped, and `--overwrite` updates only the ids that have an image. `load_ascii_matrix()` in `src/f1_championship_analyzer/ascii_art.py` finds the art of an id with the standard library only. Tests in `tests/test_png_to_ascii.py` and `tests/test_ascii_art.py`.
- CLI input tree in `docs/cli-input-tree.md` (#10): the branches of the interactive menu with the `argparse` command for each leaf, and a table of the options of every command (required, allowed values and `help=` text), as the plan for the CLI commands of `v0.4.0`.
- Opening animation in `src/f1_championship_analyzer/intro.py` (#72): `play_intro()` turns on the five start lights, then a pixel-art car crosses the screen and uncovers the title, in about two seconds and with the standard library only. It is skipped when the output is not a terminal or the window is narrower than 76 columns. The interactive menu (#71) will call it. Tests in `tests/test_intro.py`.
- CLI subcommand skeleton in `src/f1_championship_analyzer/cli.py` (#58): `f1cli <command>` runs a command registered in `COMMANDS`; `main()` loads the data once and calls the command's `run(data, args)`, and with no command it still prints the help. `add_driver_arguments()` and `find_driver()` give every command the same way to name a driver (`--id`, or `--code` with `--season`), and a value that cannot be used raises `UsageError` and exits with code 2. Tests in `tests/test_cli.py` and `tests/test_cli_driver.py`.
- CLI lists for drivers, teams and races (#68). Drivers can be filtered by season. Races are listed by round for the requested season, with sprint weekends marked. Tests in `tests/test_cli.py`.
- Exam presentation guide in `docs/presentation.md` (#83): the plan of the slides and the live demo, who presents which part (a draft the team can change), the slide rules, the style and the view-only link to the Canva deck.
- `f1cli driver --id ID --season YEAR` (or `--code XXX`) prints one driver's season: races, wins, podiums, DNFs, points, average finish and the win, podium and DNF rates (#60). Tests in `tests/test_cli.py`.
- `f1cli standings` (#59) prints driver or constructor championship positions, names, points and wins for one season. Use `--top N` to limit the number of rows. The 2007 and 2020 constructor tables end with a note, because championship penalties make the official table differ from the sum of the points. Tests in `tests/test_cli.py`.
- `f1cli driver --id ID` without `--season` prints the driver's profile and career totals, including championship titles; 2026 gives no title because the data does not cover it to the end (#69). `get_driver_career()` in `analytics.py` adds up the results. Tests in `tests/test_analytics.py` and `tests/test_cli.py`.
- `f1cli team --id ID` prints one team's name, nationality, seasons raced, races, wins, podiums and best championship position over all seasons; a race counts once for both cars, and a note gives the official best position of BMW Sauber, Super Aguri and Spyker (McLaren's 2007 exclusion) and Racing Point (2020 penalty) (#70). `get_team_career()` in `analytics.py` adds up the results. Tests in `tests/test_analytics.py` and `tests/test_cli.py`.
- `f1cli race --season YEAR --round N` (#62) prints one Grand Prix classification: position (`NC` if not classified), driver, team, points and finish status. `--sprint` shows the sprint and `--qualifying` the qualifying order with the last stage reached; the two flags use `action="store_const"` into one `session` value, so at most one can be given. A round that does not exist, or `--sprint` on a weekend without a sprint, exits with code 2. The new module `classification.py` returns the ordered results. Tests in `tests/test_classification.py` and `tests/test_cli.py`.

### Changed

- `load_data()` reports two more data problems as `DataError` with the file name and line number (#63): a row with fewer fields than the header (before, a raw `TypeError`), a row with more fields than the header (before, the extra fields were dropped without a word), and an id that appears twice in `driver.csv`, `team.csv`, `circuit.csv` or `race.csv` (before, the later row silently replaced the earlier one). Tests in `tests/test_loader.py`.
- `ROADMAP.md`: the `v0.4.0` line lists the CLI issues of the input tree (#58 to #62, #68 to #75), and the team agreed the code layers and owners on 19 Dec (#63).
- `README.md` and `CONTRIBUTING.md`: the single `pycodestyle` command checks the same paths as `scripts/check.py`, and the `cli.py` line says what the module does today; the `v0.3.0` release date is 17 Dec 2026, the day it merged into `main` (#57).

## [0.3.0] - 2026-12-17

### Added

- Domain classes in `src/f1_championship_analyzer/models/` (#6): `Driver`, `Team`, `Circuit`, `Race` and `RaceResult`, one per table of `data/cleaned/` with the same field names. They are frozen dataclasses that do not read files; `RaceResult` links a driver and team to a race and offers `is_dnf()` (not classified), `scored_points()`, `is_win()`, `is_podium()`, `has_fastest_lap()`, `started_from_pit_lane()` and `is_sprint()`. Invalid values (an unknown session, negative points, a sprint weekend without sprint laps) raise `ValueError`. Tests in `tests/test_models.py`.
- `src/f1_championship_analyzer/analytics.py` (#8) with `get_driver_metrics()` (races, wins, podiums, DNFs as not classified, points with sprints, average classified finish, win, podium and DNF rates in percent) and `compare_drivers()` (qualifying and race battles and points delta over the sessions two drivers shared in the same team; equal qualifying positions are a draw). The functions take a list of `RaceResult` objects and read no files. Tests in `tests/test_analytics.py`.
- CSV loader in `src/f1_championship_analyzer/loader.py` (#44): `load_data()` reads the five tables of `data/cleaned/` (drivers, teams, circuits, races, results) with the standard `csv` module and returns an `F1Data` object whose results point to the same `Race`, `Driver` and `Team` objects. Empty cells become `None`, finish times become `timedelta`, and a missing file, missing column, unknown id or invalid value raises `DataError` with the file name and line number. Tests in `tests/test_loader.py`.
- `src/f1_championship_analyzer/standings.py` (#7): `calculate_driver_standings()` and `calculate_constructor_standings()` sum the race and sprint points of one season and rank drivers and teams with the countback tie-break (more wins, then more second places, and so on). They take a list of `RaceResult` objects and return `DriverStanding` and `TeamStanding` objects with points, wins and podiums. The sums do not include championship penalties (Racing Point 2020: 210 points against the official 195). Tests in `tests/test_standings.py`, including the 2023 driver and constructor orders against the official tables.
- Tests that the standings match the official driver and constructor tables (`driver_standing_by_season.csv`, `team_standing_by_season.csv`) in every season from 2006 to 2026 (#49). The known differences are named in the tests: five one-race stand-ins without an official row, McLaren's exclusion in 2007 and Racing Point's 15-point penalty in 2020. Tests in `tests/test_standings_official.py`.

### Changed

- `CONTRIBUTING.md` step 6: the author or another member merges an approved pull request (#50).
- `README.md` and `ROADMAP.md`: `v0.3.0` holds the core of the object-oriented design (domain classes, loader, analytics, standings); the CLI moves to `v0.4.0` (#50).

## [0.2.0] - 2026-12-05

### Added

- The team's first cleaning notebook, kept as a record and not run: `tools/csv_Cleaner_notebook.html` (#39).
- `qualifying_position` and `qualifying_stage` on every race result (`result.csv` since #37): the final qualifying position and the last session reached (Q1, Q2 or Q3), with tests against the official classification of Abu Dhabi 2021 and Bahrain 2024 (#35).
- Tests that no cleaned table holds a season before 2006 and that sessions, results, standings, drivers, teams and circuits all belong to a kept season (#34).
- `driver_id` and `team_id` on every race and sprint result (`result.csv` since #37), so results link to their driver and team (#31).
- Cross-platform `scripts/check.py` helper running `ruff check`, `ruff format --check`, `pycodestyle` and `pytest` in one command (#26).
- Root `main.py` entry point calling `f1_championship_analyzer.cli.main()` so `python main.py -h` runs the CLI (#18).
- `pycodestyle` dev dependency and CI check across `main.py`, `src/` and `tests/` (#18).
- First cleaned tables in `data/cleaned/`, with readable column names and the driver, team and session tables merged, and `pandas` as a dev dependency to prepare them (#20).
- `require-testing-base` check: pull requests into `main` must come from `testing` (#27).

### Changed

- Project name shortened to Formula 1 Championship Analyzer in `README.md`, `AGENTS.md` and the package docstring: the data has no lap or pit-stop timing (#33).
- `CONTRIBUTING.md` (#33): releases in two pull requests (a preparation pull request into `testing`, then `testing` into `main`), `chore/` branches, the one-time `push.autoSetupRemote` setup and small pull requests; `AGENTS.md`: the assignee of an issue owns its module and `scripts/check.py` runs before every pull request.
- `data/cleaned/` is now nine tidy tables with whole-word column names and a column guide in `data/README.md`: `driver`, `team`, `circuit`, `race`, `result`, and the driver and team standings after each race and at the end of each season. They replace the 14 previous files, keep Jolpica's ids unchanged, add the driver code, the circuit latitude, each result's car number and its fastest lap rank, and keep only races with results and the drivers, teams and circuits they use; the qualifying columns from #35 move to `result.csv`. Tests check every id against `data/raw/`, the column guide against the files, and the race count and both champions of every season from 2006 to 2025 against formula1.com (#37).
- `data/cleaned/` keeps only the seasons from 2006 on (`FIRST_SEASON` in `scripts/clean_data.py`), the start of the Q1, Q2, Q3 qualifying format; drivers, teams and circuits are kept when a kept season uses them, and team standings follow the kept sessions. `README.md` and `data/README.md` explain the cut (#34).
- `data/README.md` records the sources of the hand-made files in `data/manual/` and explains how finish status works (`status` and `is_classified` since #37); `README.md` lists the Jolpica tables we keep (#31).
- Expanded `data/README.md` with the `data/` directory layout, cleaning and join rules from `scripts/clean_data.py`, and table guide (#29), and synced `README.md`, `ROADMAP.md` and `CONTRIBUTING.md` after `v0.1.0`.
- Aligned `ruff` to PEP 8's 79-character line limit (`line-length = 79` in `pyproject.toml`), reformatted the package and tests, added the English-only rule to `AGENTS.md`, and documented entry points and the Task 2 `argparse` checklist in `CONTRIBUTING.md`, `README.md` and `ROADMAP.md` (#18).
- Package and Google Doc rules (`AGENTS.md`, `CONTRIBUTING.md`): allow members to add third-party packages via `uv add --dev` (scripts/tests) or `uv add` (runtime) while keeping core `csv`/`argparse` stdlib-first, document `uv sync --locked`, and update the Google Doc tab list (`STEPS TO FOLLOW`) (#21).

### Fixed

- `data/README.md` now describes `status` and `finish_time` from 2023, when Jolpica writes `Lapped` without the number of laps, often `Retired` without a reason, and a time for lapped and retired drivers; tests guard both columns and check that no cell holds a placeholder such as `NA` or `None` (#37).
- Every `finish_time` in `result.csv` is now `HH:MM:SS.sss`: 603 times had fewer decimals because Jolpica drops trailing zeros, so `scripts/clean_data.py` pads them with zeros; a test checks the format and that only zeros were added (#37).
- Driver standings no longer leave out drivers who had not yet finished a race: 9 standings after 2026 races were missing, such as Piastri after round 1 (#37).
- `data/cleaned/` is rebuilt from the raw Jolpica tables by `scripts/clean_data.py` instead of being edited by hand; the raw tables moved to `data/raw/` and the hand-made `country_codes.csv` and the missing birth dates (`driver_birthdates.csv`) live in `data/manual/` (#26).
- Consistent names in `data/cleaned/`: lowercase file names after the Jolpica table (`Drivers_cleaned.csv` is now `driver.csv`) and `<table>_<field>` columns (whole-word names since #37) (`drivers_forename` is now `driver_forename`, `team_members_N_S_ID` is now `team_members`) (#26).
- Cleaned CSV files are UTF-8 without a byte order mark, so `encoding="utf-8"` reads the first column name correctly, and numbers keep Jolpica's format (`3`, not `3.0`) (#26).
- `merged_driver_championship_info.csv` (removed in #37) joins each standing with that driver's own result; before, every driver in a session got the first result of that session (#26).
- `session_entry_time` (`finish_time` since #37) keeps Jolpica's real times only: estimated times for lapped and retired drivers and the rounding to tenths are gone (#26).
- The SHA-256 checksum of `formula_one_session.csv` in `data/README.md` had lost one character; it matches the file again (#31).
- Moved `require-testing-base` to `.github/workflows/main-pr-guard.yml` so pull requests into `testing` no longer show it as skipped (#29).

## [0.1.0] - 2026-11-26

### Added

- Jolpica-F1 data in `data/` (#1, #3): 14 tables from the 2026-11-02 dump, with provenance, licence, checksums and a table guide in `data/README.md`.
- Team documentation: `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `ROADMAP.md` and this changelog.
- Issue and pull request templates in `.github/`.
- `.gitattributes` to keep line endings consistent across Windows, macOS and Linux.
- Branch protection on `main` and `testing`: changes arrive only through reviewed pull requests.
- Data source chosen and documented in `README.md`: the Jolpica-F1 CSV dump (CC BY-NC-SA 4.0).
- Package skeleton (#12): `src/` layout with the `f1_championship_analyzer` package, the `f1cli` command (`--help`, `--version`, `python -m` support) and its tests.
- Shared tooling: Python 3.12 pinned in `.python-version`, `uv` with a committed `uv.lock`, exact versions of `pytest` and `ruff` (PEP 8 checks and formatting).
- CI workflow running lint, formatting and tests on Windows, macOS and Linux for every pull request.
- Shared VS Code settings and recommended extensions in `.vscode/`.
- Merge rules enforced by GitHub (#16): `testing` accepts only squash merges and `main` only merge commits; merged branches are deleted from GitHub automatically. `CONTRIBUTING.md` explains the local clean-up after a squash merge and the optional auto-merge.
- `AGENTS.md` (#16): "Coding assistants" rules (assistants explain, members type every command and write their own code) and a "Where things live" list pointing to `CONTRIBUTING.md`, `README.md`, `ROADMAP.md`, `CHANGELOG.md` and the project board.
