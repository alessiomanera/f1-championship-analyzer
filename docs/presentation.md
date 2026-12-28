# Exam presentation guide

How we build and give the exam presentation, so the parts of five people
read as one. The deck is made in Canva:
[view the slides](https://canva.link/f1-cli) (view only).

## Plan

The oral exam lasts up to 30 minutes. As a rule of thumb:

| Phase | Time |
| --- | --- |
| Presentation: 10 slides, 2 minutes per member | 10 minutes |
| Live demo | up to 10 minutes |
| Questions from the professor | 10 minutes |

Only the 2 minutes per member are fixed. The live demo is our flexible
time: it can last from 30 seconds to 10 minutes, depending on how much
time is left.

**This is a draft, and the parts are not fixed.** Swap them among
yourselves as you think best, then update this table and the name in the
slide's part chip.

| Slides | Part | Content | Presenter |
| --- | --- | --- | --- |
| 1, 2 | 1 | Title and introduction; git workflow and package structure | Alessio |
| 3, 4 | 2 | From raw to cleaned data; ASCII art | Andrea |
| 5 | 3 | Classes and how the loader links them; `race` | Francesco |
| 6, 7 | 4 | CLI structure with `argparse`; `compare` | Alice |
| 8, 9 | 5 | Driver and team statistics; menu and tests | Simone |
| 10 | Live demo | The program in the terminal | Francesco |

Simone ends part 5 by handing over to Francesco, and the live demo closes
the presentation.

Each member can explain the code behind their own part, because the
professor asks everyone questions.

## Screenshots and live demo

- Slides 2 to 9 use screenshots of `f1cli` where they help. They also
  cover us if the live demo does not work on the day.
- The demo follows one short story and does not repeat the screenshots: a
  season's standings, then its champion, then one race, and last an
  invalid request that shows a clear error message.
- The story can stop after any step, so it fits the time that is left.
  With only 30 seconds, show the standings.
- One person types and talks. Slide 10 stays on screen with the list of
  commands until the terminal opens.
- Before the exam: run `uv sync --locked` on the demo laptop, try every
  command with the Wi-Fi off, and make the terminal font large.

## Slide rules

- One idea per slide, at most four bullets of about ten words each.
- What you say goes in the speaker notes, not on the slide.
- Every number comes from the program or from this repository.
- Code is text copied from the repository, never a screenshot.
- To add a slide, duplicate one of the template pages. Never edit a
  template or start from a blank page.
- Edit only your own slides.
- Delete the style guide and the template pages before the export.

## Style

The font is Arimo everywhere, code included.

| Element | Weight | Size |
| --- | --- | --- |
| Title | bold | 64 |
| Body | normal | 34, or 30 next to a picture |
| Code | normal | 24 |
| Caption | italic | 22 |
| Footer | bold | 20, the smallest size allowed |

| Colour | Hex | Use |
| --- | --- | --- |
| Ink | `#000000` | text, borders, shadows |
| Paper | `#FFFDF5` | slide background |
| Terminal | `#0F172A` | box behind screenshots and code |
| Yellow | `#FFD23F` | part 1 and the title slide |
| Sky | `#74B9FF` | part 2 |
| Lavender | `#B8A9FA` | part 3 and the live demo |
| Orange | `#FFA552` | part 4 |
| Teal | `#7FDBDA` | part 5 |
| Coral | `#FF6B6B` | only an error or a failed test |
| Green | `#88D498` | only a correct result or a passed test |

Boxes have black borders, square corners and a hard black shadow.
