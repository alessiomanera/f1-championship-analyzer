# Formula 1 Championship Analyzer

A Python command-line tool that loads Formula 1 race history from local CSV files, models it with classes and answers questions about races, drivers, constructors and championship standings.

Group project for **Lab of Software Project Development (ET7018)**, Ca' Foscari University of Venice @ H-Farm, academic year 2026-27.

## Team

- Alessio Manera
- Simone Angelo Vasilescu
- Alice Comino
- Andrea Graziano Gitto
- Francesco Domenico Saltarelli

## Status

Release `v0.3.0` is live on `main`. On top of the cleaned data of `v0.2.0` (nine tidy tables in `data/cleaned/` for the seasons from 2006 on), the CSV loader reads the tables with the standard `csv` module into linked domain classes, and the package computes driver season metrics, teammate head-to-heads and the driver and constructor championship standings, which match the official season tables. Next, toward `v0.4.0`: `argparse` subcommands that show these results in the terminal. Progress is tracked on the GitHub project board and in [ROADMAP.md](ROADMAP.md).

## Course requirements

| # | Requirement | Status |
| --- | --- | --- |
| 1 | git and GitHub: issues, Kanban board, branches, pull requests | In progress |
| 2 | Standard Python package structure | Done |
| 3 | `csv` data loading and `argparse` CLI | In progress (data and loader ready, commands next) |
| 4 | Object-oriented design | Core done (domain classes, loader, analytics, standings); the CLI will use them |
| 5 | Tests | In progress |

## Getting started

Requirements: [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs the right Python version by itself.

```bash
git clone https://github.com/alessiomanera/f1-championship-analyzer.git
cd f1-championship-analyzer
uv sync
uv run f1cli --help
uv run python main.py --help
```

To try the image-to-ASCII converter on a sample photo, run `uv run python -m f1_championship_analyzer.frontend.PNG_to_ASCII.all_to_ascii`; pass a PNG or JPEG path to convert another picture, `--orientation portrait` or `landscape` to change the shape, and `--output art.txt` to save the result.

The art is stored in `data/ASCII/`, keyed by the ids of `data/cleaned/`. To add or update pictures, name each image with its id first (`830_carlos_sainz.png`, `ITA_italy.png`), put it in the folder of its category and run `uv run python -m f1_championship_analyzer.frontend.PNG_to_ASCII.ascii_categories_runner --overwrite`: ids with an image are updated and the other rows stay. An image that cannot be read is logged and skipped.

Run all checks with `uv run python scripts/check.py` (which runs `uv run ruff check .`, `uv run ruff format --check .`, `uv run python -m pycodestyle main.py src tests scripts/check.py` and `uv run pytest` in that order, and stops at the first failure).

## Usage

`f1cli` works with subcommands: `f1cli <command> [options]`. With no command it prints the help, and `f1cli <command> --help` lists the options of one command. The planned commands are in [docs/cli-input-tree.md](docs/cli-input-tree.md); each command issue adds its own entry here.

Commands that take a driver use the same options: `--id ID` (the driver id, listed by `f1cli drivers`) or `--code XXX`. A code alone is not always unique (`VER` is both Vergne and Verstappen), so add `--season YEAR` or use `--id`. A value that cannot be used prints `f1cli: error: ...` and exits with code 2.

The opening animation for the interactive menu is ready in `intro.py` (start lights, a car and the title, about two seconds); the menu will play it once it exists (#71). To see it now, in a terminal at least 76 columns wide: `uv run python -c "from f1_championship_analyzer.intro import play_intro; play_intro()"`.

| Example | Output |
| --- | --- |
| `uv run f1cli drivers` | Driver IDs, codes, names and nationalities, sorted by last name |
| `uv run f1cli drivers --season 2023` | The same fields for drivers with a result in 2023 |
| `uv run f1cli teams` | IDs, names and nationalities of all teams |
| `uv run f1cli team --id 6` | One team's totals over all seasons since 2006: name, nationality, seasons raced, races, wins, podiums and best championship position (2026 included, though not over) |
| `uv run f1cli races --season 2023` | Round, race name, date and circuit in round order, with sprint weekends marked |
| `uv run f1cli driver --code VER --season 2023` | One driver's season: races, wins, podiums, DNFs, points, average finish and the win, podium and DNF rates (`--id ID` works too) |
| `uv run f1cli driver --id 831` | One driver's profile (name, code, number, date of birth, nationality) and totals over all seasons since 2006: seasons, races, wins, podiums, fastest laps, points and championship titles (none for 2026, which the data does not cover to the end) |
| `uv run f1cli standings --season 2023 --by drivers --top 5` | The top five drivers with position, points and wins; without `--top`, the full table |
| `uv run f1cli standings --season 2023 --by constructors` | The same table for teams; for 2007 and 2020 a note explains how the official table differs |
| `uv run f1cli race --season 2023 --round 1` | One Grand Prix classification: position (`NC` if not classified), driver, team, points and finish status; `--sprint` shows the sprint instead, `--qualifying` the qualifying order with the last stage reached |

## Project layout

```text
main.py                         thin root entry point calling f1cli
src/f1_championship_analyzer/   the package (cli.py holds the f1cli command)
  models/                       domain classes: Driver, Team, Circuit, Race, RaceResult
  analytics.py                  driver season metrics and teammate head-to-head
  classification.py             race, sprint and qualifying order of one Grand Prix
  loader.py                     reads data/cleaned/ into linked domain objects
  intro.py                      opening animation for the interactive menu
  standings.py                  driver and constructor standings with countback
  ascii_art.py                  finds the stored ASCII art of an id
  frontend/PNG_to_ASCII/        image-to-ASCII converters and CSV export (uses pillow)
  frontend/*_images/            sample images: drivers, circuits, flags and logos
tests/                          pytest tests
docs/                           design notes, such as the CLI input tree
data/                           CSV data: raw/ (Jolpica), manual/, cleaned/, ASCII/ (art by id)
scripts/check.py                runs lint, format, pycodestyle and pytest
scripts/clean_data.py           rebuilds data/cleaned/ from data/raw/ and data/manual/
tools/                          the first cleaning notebook, kept as a record (not run)
pyproject.toml                  project metadata, tool settings, pinned dev tools
uv.lock                         exact versions of every tool, shared by the team and CI
```

### How the package and entry points fit together

All three ways to launch the CLI call the same `main()` function in `src/f1_championship_analyzer/cli.py`:

| File or command | Purpose | How it runs |
| --- | --- | --- |
| `src/f1_championship_analyzer/__init__.py` | Marks the folder as a Python package and exposes `__version__` from `pyproject.toml` | `import f1_championship_analyzer` |
| `src/f1_championship_analyzer/cli.py` | Defines `build_parser()` and `main()` and registers the CLI subcommands | Imported by all entry points |
| `src/f1_championship_analyzer/__main__.py` | Standard Python hook for running an installed package as a module from any directory | `uv run python -m f1_championship_analyzer` |
| `main.py` | Thin top-level script for running directly from the repository root | `uv run python main.py -h` |
| `f1cli` (`[project.scripts]`) | Installed console command registered in `pyproject.toml` | `uv run f1cli -h` |

## Data

The tool reads relational CSV files stored in `data/`, so it runs fully offline. The data comes from **[Jolpica-F1](https://github.com/jolpica/jolpica-f1)**, the open-source successor to the Ergast Motor Racing database, which covers every championship season from 1950. We keep 14 of its tables (seasons, rounds, sessions, results, drivers, teams, circuits, standings and points systems); its lap times and pit stops are left out for now.

The team decided on 4 Dec 2026 to keep only the seasons from **2006** on in `data/cleaned/`. 2006 introduced the three-part knockout qualifying (Q1, Q2, Q3) that Formula 1 still uses, and two decades of races are enough for the project; earlier seasons followed other qualifying and points rules that the tool would have to model separately. `data/raw/` keeps the full history, so the cut can be moved by changing `FIRST_SEASON` in `scripts/clean_data.py`.

Each race result also records the driver's qualifying: the final qualifying position and the last session reached (Q1, Q2 or Q3), so the tool can compare where a driver qualified, started and finished. Jolpica has no qualifying lap times. `data/README.md` explains the two columns.

The tool reads nine tidy tables in `data/cleaned/`, one per thing in the domain: `driver.csv`, `team.csv`, `circuit.csv`, `race.csv`, `result.csv` (one row per driver in each race or sprint), and the driver and team standings after each race and at the end of each season (`driver_standing_by_race.csv`, `driver_standing_by_season.csv`, `team_standing_by_race.csv`, `team_standing_by_season.csv`). The tables keep Jolpica's ids unchanged and link by `driver_id`, `team_id`, `circuit_id` and `race_id`; `data/README.md` has a column guide for every file.

| Resource | Link |
| --- | --- |
| Project | <https://github.com/jolpica/jolpica-f1> |
| CSV dump download (metadata, URLs, SHA-256 hashes) | <https://api.jolpi.ca/data/dumps/download/> |
| Dump documentation | <https://github.com/jolpica/jolpica-f1/blob/main/docs/database_dumps.md> |
| Database schema | <https://dbdocs.io/jolpica/jolpica-f1> |
| Terms of use and licence | <https://github.com/jolpica/jolpica-f1/blob/main/TERMS.md> |

The Jolpica data is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) and free for non-commercial use. The source, download date, licence and checksums are documented in [data/README.md](data/README.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the branch workflow, commit style and review process, and [AGENTS.md](AGENTS.md) for the shared project rules.

The plan and the style of the exam slides are in [docs/presentation.md](docs/presentation.md).

## License

The source code is licensed under the GNU General Public License v3.0; see [LICENSE](LICENSE). Third-party data in `data/` keeps its own licence, stated in `data/README.md`.
