# Roadmap

Every task and idea for the project, grouped by course requirement. Day-to-day status lives on the GitHub project board; this file is the overview.

## Releases

- **v0.1.0** (26 Nov 2026): repository, team workflow, package skeleton, Jolpica data.
- **v0.2.0** (5 Dec 2026): cleaned data complete. `scripts/clean_data.py` rebuilds nine tidy tables in `data/cleaned/` for the seasons from 2006 on; every race and sprint result links to its driver and team, and race results carry the qualifying position, so the classes can be built on it.
- **v0.3.0** (17 Dec 2026): the core of the object-oriented design. The CSV loader builds linked domain classes from `data/cleaned/`, and driver analytics and championship standings work on them, each with its tests.
- **Next, v0.4.0**: CLI commands with `argparse`, each with its tests, as planned in the input tree `docs/cli-input-tree.md` (#10): the subcommand skeleton (#58), standings (#59), driver (#60), compare (#61), race (#62), the drivers, teams and races lists (#68), the driver career (#69), the team view (#70) and the interactive menu (#71); the ASCII art in the views (#73) and, if time allows, the opening animation (#72), colour (#74) and the circuit, logo and flag images (#75).
- **Later, up to v1.0.0**: the remaining tests and the final documentation.

## Requirement 1: git and GitHub

- [x] Public repository with GPL-3.0 licence and Python `.gitignore`
- [x] All five members added as collaborators
- [x] Kanban project board
- [x] Branch workflow (`feature/*` into `testing` into `main`) and protection on `main`
- [x] Team docs: `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, issue and pull request templates
- [x] Labels and GitHub milestones for the five course requirements
- [x] Merge methods enforced per branch (squash into `testing`, merge commit into `main`) and merged branches deleted automatically
- [x] Agree code layers and who does what (team meeting, 19 Dec)
- [x] First release `v0.1.0` from `testing` into `main`, tagged
- [x] Every member merges at least one reviewed pull request
- [x] Every member reviews at least one teammate's pull request

## Data source (issues #1 and #3)

- [x] Compare candidate sources and choose one: Jolpica-F1 CSV dump (<https://github.com/jolpica/jolpica-f1>)
- [x] Choose the tables and seasons to keep: 14 raw tables with every season in `data/raw/`; laps and pit stops left out for now
- [x] Download the dump from <https://api.jolpi.ca/data/dumps/download/> into `data/raw/`
- [x] Write `data/README.md`: source URL, download date, licence, checksums, manual inputs and cleaning rules
- [x] Rebuild `data/cleaned/` from `data/raw/` and `data/manual/` with `scripts/clean_data.py` (#26)
- [x] Record the sources of the hand-made files in `data/manual/` (#31)
- [x] Add `driver_id` and `team_id` to every race and sprint result (#31)
- [x] Keep only the seasons from 2006 in `data/cleaned/` (#34)
- [x] Add the qualifying position and stage to every race result (#35)
- [x] Readable cleaned data: nine tidy tables with Jolpica's ids and a column guide in `data/README.md` (#37)

## Requirement 2: package structure

- [x] Choose the package name (`f1_championship_analyzer`)
- [x] `pyproject.toml`, root `main.py`, `src/f1_championship_analyzer/`, `tests/`, `f1cli` entry point
- [x] PEP 8 checks (`ruff` and `pycodestyle`, 79-char line limit) and shared tool versions (`uv.lock`)

## Requirement 3: `csv` and `argparse`

- [x] CSV loader with missing values (empty fields) and type conversion (#44)
- [ ] CLI commands (`argparse` flags with `required=True` where needed, `choices=[...]` from the data, `help=` on every option, English output; optional prompts never replace flags): standings, race, driver, compare, fastest laps

## Requirement 4: object-oriented design

- [x] Domain classes: driver, constructor, circuit, race, result (#6), standings (#7)
- [x] Standings summed from Jolpica's points per result (race and sprint), with the countback tie-break (#7), checked against the official season tables in `driver_standing_by_season.csv` and `team_standing_by_season.csv` (#49)
- [x] Driver season metrics and teammate head-to-head (#8)
- Scoring rules per era (`pointsystem`, `championshipsystem` in `data/raw/`, needed for seasons that counted only the best results) are left out for now: from 2006 on, summed points match the official driver standings in every season. Revisit if the data ever goes back before 1991, where 26 seasons differ.

## Requirement 5: tests

- [ ] Unit tests: time parsing, points, tie-breaks, missing data, CLI arguments (each member writes the tests for their own part)
- [x] Continuous integration running the tests on every pull request

## Ideas after the requirements

- Visual layer for championship progression and lap-time comparisons (framework to be chosen)
- Lap-by-lap data and pit stops from a second source, stored as a local snapshot
