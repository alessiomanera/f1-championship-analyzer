"""The opening animation: lights out, and a car uncovers the title.

The scene is pixel art. A picture is a list of strings with one letter
per pixel, and :data:`COLOURS` gives the colour of each letter. The
terminal draws two pixels in one character: the upper half block has
the colour of the top pixel, its background the colour of the bottom
one.

Between two frames the cursor moves back up with an ANSI escape code,
so the new frame covers the old one.
"""

import os
import shutil
import sys
import time

COLOURS = {
    ".": 233,  # background
    "r": 196,  # red
    "m": 124,  # dark red
    "w": 255,  # white
    "g": 244,  # grey
    "d": 238,  # dark grey
    "y": 226,  # yellow
    "o": 208,  # orange
}
"""Pixel letters and their numbers in the 256-colour terminal palette."""

CAR = [
    "rrrrrrr.....................................",
    "rwwwwwr..............rrr....................",
    "rrrrrrr............rrrrrr..ggggg............",
    "..mm............rrrrrrrrr.gyyy.gg...........",
    "..mmddddd....rrrrrrrrrrrr.gyyyy.ggddddd.....",
    "..mddyyyddrrrrrrrrrrrrrrrrrrrrrrrddyyydd....",
    "..ddygggyddrrwwwwwwrrrrrrrrrrrrrddygggydd...",
    "..ddygwgyddrrrrwwwwwwwwrrrrrrrrrddygwgyddrr.",
    "..ddygggyddrrrrrrrrrrrrrrrrrrrrrddygggyddrrr",
    "...ddyyyddmmmmmmmmmmmmmmmmmmmmmmmddyyydd.rrr",
    "....ddddd..gggggggggggggggggggggg.ddddd.wwww",
]
"""The car, driving to the right."""

LETTERS = {
    " ": ["..", "..", "..", "..", ".."],
    "1": ["ww.", ".w.", ".w.", ".w.", "www"],
    "A": [".ww.", "w..w", "wwww", "w..w", "w..w"],
    "C": [".www", "w...", "w...", "w...", ".www"],
    "E": ["wwww", "w...", "www.", "w...", "wwww"],
    "F": ["wwww", "w...", "www.", "w...", "w..."],
    "H": ["w..w", "w..w", "wwww", "w..w", "w..w"],
    "I": ["w", "w", "w", "w", "w"],
    "L": ["w...", "w...", "w...", "w...", "wwww"],
    "M": ["w...w", "ww.ww", "w.w.w", "w...w", "w...w"],
    "N": ["w...w", "ww..w", "w.w.w", "w..ww", "w...w"],
    "O": [".ww.", "w..w", "w..w", "w..w", ".ww."],
    "P": ["www.", "w..w", "www.", "w...", "w..."],
    "R": ["www.", "w..w", "www.", "w.w.", "w..w"],
    "S": [".www", "w...", ".ww.", "...w", "www."],
    "Y": ["w.w", "w.w", ".w.", ".w.", ".w."],
    "Z": ["wwww", "..w.", ".w..", "w...", "wwww"],
}
"""The letters of the title, five pixels high."""

WIDTH = 76
"""Width of the scene, in pixels and in terminal columns."""

HEIGHT = 22
"""Height of the scene in pixels, twice the number of terminal lines."""

LIGHTS = 5
"""Red lights of the start, as in a real race."""

LIGHT_SECONDS = 0.15
"""Pause after each light."""

SPEED = 3
"""Pixels the car moves in one frame."""

FRAME_SECONDS = 0.03
"""Pause after each frame of the moving car."""


def draw(scene: list[list[str]], picture: list[str], x: int, y: int) -> None:
    """Draw a picture on the scene with its top left corner at (x, y).

    Background pixels are transparent, and pixels that fall outside
    the left or right edge are left out.
    """
    for row, line in enumerate(picture):
        for column, pixel in enumerate(line):
            if pixel != "." and 0 <= x + column < WIDTH:
                scene[y + row][x + column] = pixel


def write(text: str) -> list[str]:
    """Return a picture of the text, one pixel between letters."""
    return [".".join(LETTERS[c][row] for c in text) for row in range(5)]


def build_scene(lights: int, car_x: int) -> list[list[str]]:
    """Return one frame as rows of pixels.

    Args:
        lights: How many of the start lights are on.
        car_x: Column of the back of the car. The title is visible
            only behind it.
    """
    scene = [["."] * WIDTH for _ in range(HEIGHT)]
    title = write("F1 CHAMPIONSHIP")
    left = (WIDTH - len(title[0])) // 2
    draw(scene, title, left, 6)
    draw(scene, [line.replace("w", "r") for line in write("F1")], left, 6)
    subtitle = write("ANALYZER")
    draw(scene, subtitle, (WIDTH - len(subtitle[0])) // 2, 13)
    for row in scene:
        for column in range(max(car_x, 0), WIDTH):
            row[column] = "."
    for light in range(LIGHTS):
        colour = "r" if light < lights else "d"
        lamp = [f".{colour * 2}.", colour * 4, f".{colour * 2}."]
        draw(scene, lamp, WIDTH // 2 - 17 + light * 8, 1)
    kerb = "rrrrwwww" * (WIDTH // 8 + 2)
    draw(scene, [kerb] * 2, -(car_x % 8), HEIGHT - 2)
    sparks = ["..y...o..", "o...o..yy", ".y.o..yoy"]
    draw(scene, sparks, car_x - 7 - car_x % 4, 16)
    draw(scene, CAR, car_x, 8)
    return scene


def render(scene: list[list[str]]) -> str:
    """Return the scene as text, with colour codes and half blocks."""
    lines = []
    for top, bottom in zip(scene[::2], scene[1::2], strict=True):
        cells = [
            f"\x1b[38;5;{COLOURS[a]};48;5;{COLOURS[b]}m\u2580"
            for a, b in zip(top, bottom, strict=True)
        ]
        lines.append("".join(cells) + "\x1b[0m\n")
    return "".join(lines)


def play_intro() -> None:
    """Play the animation, or do nothing where it cannot be shown.

    Outside a terminal (a file, a pipe, a test) and in a window too
    small for the scene, nothing is printed and there is no wait.
    """
    size = shutil.get_terminal_size()
    if not sys.stdout.isatty():
        return
    if size.columns < WIDTH or size.lines <= HEIGHT // 2:
        return
    if os.name == "nt":
        os.system("")  # turns on ANSI codes in the old Windows console

    start = -len(CAR[0]) - 3
    frames = [(n, start, LIGHT_SECONDS) for n in range(1, LIGHTS + 1)]
    for car_x in range(start, WIDTH + 12, SPEED):
        frames.append((0, car_x, FRAME_SECONDS))

    print("\x1b[?25l", end="")  # hide the cursor
    try:
        for number, (lights, car_x, seconds) in enumerate(frames):
            back = f"\x1b[{HEIGHT // 2}A" if number else ""
            text = back + render(build_scene(lights, car_x))
            print(text, end="", flush=True)
            time.sleep(seconds)
    finally:
        print("\x1b[?25h", end="", flush=True)  # show it again
