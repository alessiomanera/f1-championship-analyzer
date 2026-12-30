"""Tests for ``f1_championship_analyzer.intro``.

``time.sleep`` is replaced in every test that plays the animation, so
the tests never wait.
"""

import os
import sys

import pytest

from f1_championship_analyzer import intro
from f1_championship_analyzer.intro import (
    COLOURS,
    HEIGHT,
    LIGHTS,
    WIDTH,
    build_scene,
    play_intro,
    render,
)

OFF_LEFT = -100
OFF_RIGHT = WIDTH + 100


@pytest.fixture
def pauses(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Record the pauses instead of waiting."""
    recorded: list[float] = []
    monkeypatch.setattr(intro.time, "sleep", recorded.append)
    return recorded


def set_terminal(
    monkeypatch: pytest.MonkeyPatch, columns: int, lines: int
) -> None:
    """Make the captured output look like a terminal of this size."""
    size = os.terminal_size((columns, lines))
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    monkeypatch.setattr(intro.shutil, "get_terminal_size", lambda: size)


@pytest.mark.parametrize("car_x", [OFF_LEFT, -10, 20, WIDTH - 5, OFF_RIGHT])
def test_every_scene_has_the_same_size_and_known_colours(car_x: int) -> None:
    scene = build_scene(0, car_x)

    assert len(scene) == HEIGHT
    assert {len(row) for row in scene} == {WIDTH}
    assert {pixel for row in scene for pixel in row} <= set(COLOURS)


def test_lights_turn_on_one_by_one() -> None:
    red = [
        build_scene(lights, OFF_LEFT)[2].count("r")
        for lights in range(LIGHTS + 1)
    ]

    assert red == [0, 4, 8, 12, 16, 20]


def test_title_appears_only_behind_the_car() -> None:
    before = build_scene(0, OFF_LEFT)
    after = build_scene(0, OFF_RIGHT)

    assert set(before[6]) == {"."}
    assert set(after[6]) == {".", "r", "w"}


def test_render_draws_two_pixels_in_one_character() -> None:
    assert render([["r"], ["w"]]) == "\x1b[38;5;196;48;5;255m\u2580\x1b[0m\n"


def test_intro_is_skipped_outside_a_terminal(
    pauses: list[float], capsys: pytest.CaptureFixture[str]
) -> None:
    play_intro()

    assert capsys.readouterr().out == ""
    assert pauses == []


def test_intro_is_skipped_in_a_small_window(
    pauses: list[float],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    set_terminal(monkeypatch, WIDTH - 1, 40)

    play_intro()

    assert capsys.readouterr().out == ""
    assert pauses == []


def test_intro_in_a_terminal_ends_with_the_title(
    pauses: list[float],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    set_terminal(monkeypatch, 80, 24)

    play_intro()

    output = capsys.readouterr().out
    last_frame = output.split(f"\x1b[{HEIGHT // 2}A")[-1]
    title_line = last_frame.splitlines()[3]
    expected = render(build_scene(0, OFF_RIGHT)).splitlines()[3]
    assert title_line == expected
    assert output.endswith("\x1b[?25h")
    assert 1.5 < sum(pauses) < 2.5
