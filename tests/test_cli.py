"""Tests for the command-line entry point and its subcommands."""

import subprocess
import sys
from pathlib import Path

import pytest

from f1_championship_analyzer import __version__, cli
from f1_championship_analyzer.cli import UsageError, build_parser, main


def test_version_flag_prints_package_version(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])

    assert exit_info.value.code == 0
    assert capsys.readouterr().out.strip() == f"f1cli {__version__}"


def test_no_arguments_prints_help_and_succeeds(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main([])

    assert exit_code == 0
    assert "usage: f1cli" in capsys.readouterr().out


def test_unknown_option_exits_with_usage_error() -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["--not-an-option"])

    assert exit_info.value.code == 2


def test_parser_uses_cli_name() -> None:
    assert build_parser().prog == "f1cli"


def test_package_runs_as_module() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "f1_championship_analyzer", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout.strip() == f"f1cli {__version__}"


def test_root_main_runs_as_script() -> None:
    root_main = Path(__file__).resolve().parents[1] / "main.py"
    result = subprocess.run(
        [sys.executable, str(root_main), "--version"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout.strip() == f"f1cli {__version__}"


def test_unknown_command_exits_with_usage_error() -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["nonsense"])

    assert exit_info.value.code == 2


def test_command_runs_with_the_loaded_data(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def register(subparsers) -> None:
        parser = subparsers.add_parser("hello", help="say hello")
        parser.set_defaults(run=lambda data, args: 7)

    monkeypatch.setattr(cli, "COMMANDS", [register])
    monkeypatch.setattr(cli, "load_data", lambda: "data")

    assert main(["hello"]) == 7


def test_usage_error_exits_with_code_2(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def fail(data, args) -> int:
        raise UsageError("bad value")

    def register(subparsers) -> None:
        parser = subparsers.add_parser("hello", help="say hello")
        parser.set_defaults(run=fail)

    monkeypatch.setattr(cli, "COMMANDS", [register])
    monkeypatch.setattr(cli, "load_data", lambda: "data")

    assert main(["hello"]) == 2
    assert "bad value" in capsys.readouterr().err


def test_races_prints_bahrain_first_for_2023(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["races", "--season", "2023"]) == 0

    rows = capsys.readouterr().out.splitlines()
    assert rows
    assert rows[0].split()[0] == "1"
    assert "Bahrain Grand Prix" in rows[0]
    assert "2023-03-05" in rows[0]
    assert "Bahrain International Circuit" in rows[0]
    assert any(
        "Azerbaijan Grand Prix" in row and "[sprint]" in row for row in rows
    )


@pytest.mark.parametrize(
    ("flags", "includes_schumacher"),
    [([], True), (["--season", "2023"], False)],
)
def test_drivers_lists_driver_ids_and_filters_by_season(
    flags: list[str],
    includes_schumacher: bool,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["drivers", *flags]) == 0

    output = capsys.readouterr().out
    assert "843  LEC  Charles Leclerc  Monegasque" in output
    assert ("Michael Schumacher" in output) == includes_schumacher


def test_teams_lists_ferrari_by_id(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["teams"]) == 0
    assert "6  Ferrari  Italian" in capsys.readouterr().out.splitlines()


@pytest.mark.parametrize("command", ["drivers", "races"])
def test_list_rejects_a_season_outside_the_data(
    command: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main([command, "--season", "2005"]) == 2
    assert "no data for season 2005" in capsys.readouterr().err


@pytest.mark.parametrize("driver_flags", [["--code", "VER"], ["--id", "831"]])
def test_driver_prints_the_season_metrics(
    driver_flags: list[str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["driver", *driver_flags, "--season", "2023"]) == 0

    assert capsys.readouterr().out.splitlines() == [
        "Max Verstappen, 2023",
        "Races: 22",
        "Wins: 19",
        "Podiums: 21",
        "DNFs: 0",
        "Points: 575",
        "Average finish: 1.27",
        "Win rate: 86.4%",
        "Podium rate: 95.5%",
        "DNF rate: 0.0%",
    ]


def test_driver_never_classified_has_no_average_finish(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["driver", "--id", "799", "--season", "2007"]) == 0
    assert "Average finish: -" in capsys.readouterr().out.splitlines()


@pytest.mark.parametrize(
    ("flags", "message"),
    [
        (["--id", "843", "--season", "2006"], "no race results for driver"),
        (["--id", "999999", "--season", "2023"], "unknown driver id"),
        (["--code", "VER", "--season", "2005"], "no data for season 2005"),
    ],
)
def test_driver_rejects_values_it_cannot_use(
    flags: list[str],
    message: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["driver", *flags]) == 2
    assert message in capsys.readouterr().err


def test_driver_requires_a_season(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["driver", "--id", "831"])

    assert exit_info.value.code == 2
    assert "--season" in capsys.readouterr().err
