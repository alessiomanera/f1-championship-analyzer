# CLI input tree

How a user reaches each feature of `f1cli`. Each branch is one
`argparse` subcommand; the interactive menu (#71) is an optional layer
that calls the same functions.

```text
f1cli                         prints the help (#58)
f1cli menu                    interactive menu (#71)
├── Drivers
│   ├── List all drivers          f1cli drivers [--season YEAR]  (#68)
│   ├── Championship standings    f1cli standings --by drivers --season YEAR [--top N]  (#59)
│   └── Pick a driver             f1cli driver --id ID  (ASCII portrait #65, #73; profile #69)
│       ├── Season summary        f1cli driver --id ID --season YEAR  (#60)
│       ├── Teammate comparison   f1cli compare --driver1 ID --driver2 ID --season YEAR  (#61)
│       ├── Career, all seasons   f1cli driver --id ID  (#69)
│       └── Back
├── Constructors
│   ├── List all teams            f1cli teams  (#68)
│   ├── Championship standings    f1cli standings --by constructors --season YEAR [--top N]  (#59)
│   └── Pick a team               f1cli team --id ID  (profile #70; logo later #66, #75)
│       └── Back
├── Races
│   ├── Pick a season             f1cli races --season YEAR  (#68)
│   └── Pick a race               f1cli race --season YEAR --round N
│       ├── Race classification   (no flag, the default)  (#62)
│       ├── Sprint classification --sprint  (#62)
│       ├── Qualifying order      --qualifying  (#62)
│       ├── Circuit details       name, locality, country (#66, #75)
│       └── Back
└── Quit
```

Not in the tree because the data has none of it: weather, lap-by-lap
times and pit stops.

## Commands and options

Every value is a flag; the menu only asks for the same values and calls
the same functions. A value that is not valid (an unknown season, a
driver id that does not exist) prints a clear error and exits with
code 2. `choices=[...]` is used only for short fixed lists; years,
ids and rounds are checked in the code against the loaded data.

| Command | Option | Required | Values | `help=` text |
| --- | --- | --- | --- | --- |
| `drivers` | `--season` | no | a year in the data | Only drivers who raced in this season |
| `teams` | none | | | |
| `team` | `--id` | yes | a team id | Team id, as printed by `f1cli teams` |
| `races` | `--season` | yes | a year in the data | Season whose races are listed |
| `standings` | `--by` | yes | `choices=["drivers", "constructors"]` | Rank drivers or constructors |
| `standings` | `--season` | yes | a year in the data | Season of the championship |
| `standings` | `--top` | no | a positive integer, default all rows | Show only the first N positions |
| `driver` | `--id` | yes, unless `--code` | a driver id | Driver id, as printed by `f1cli drivers` |
| `driver` | `--code` | yes, unless `--id` | three letters, needs `--season` | Driver code, such as VER (codes are not unique) |
| `driver` | `--season` | no | a year in the data | Season summary; without it, the career profile |
| `compare` | `--driver1`, `--driver2` | yes | two driver ids | The two teammates to compare |
| `compare` | `--season` | yes | a year in the data | Season in which they were teammates |
| `race` | `--season`, `--round` | yes | a year, a round number | Which Grand Prix to show |
| `race` | `--sprint`, `--qualifying` | no, at most one | `action="store_const"` into `dest="session"`, default `race` | Show the sprint classification or the qualifying order instead of the race |

Open decision for the team: how a driver is named on the command line
(an id, or a code plus `--season`), see #58.
