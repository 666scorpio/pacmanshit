*This project has been created as part of the 42 curriculum by aminel-h, aelhaoui.*

# Pacman

## Description

A Pygame implementation of Pacman with multiple generated levels, ghosts,
pacgums, super-pacgums, scoring, lives, a level timer, pause support,
highscores, and an evaluator cheat mode.

## General Software Architecture

The launcher calls `ConfigParser.parse()` and initializes the display and fonts.
`GameMonitor` owns the input loop, screen selection and highscore store.
Start Game creates a `GameEngine`. Its initializer builds one `GameSession`
per level, shared by the movement controllers and read by `GameDisplayer`.
The engine owns game rules. The displayer reads the current session and
caches board and sprite images until the maze or cell size changes.

### Project layout

- `main.py` launches the application.
- `pacman/ui/` handles input, screens and rendering.
- `pacman/gameLogic/` manages levels, movement and collisions.
- `pacman/models/` holds game data, configuration parsing and score storage.
- `pacman/res/` contains fonts, sprites and backgrounds.

## Instructions

Install [uv](https://docs.astral.sh/uv/) and Make. From the project root run

```sh
make install
make run
```

`make install` runs `uv sync --locked` to create or update `.venv` using
`uv.lock`. The project requires Python 3.10 or newer. The default dev group
includes Flake8 and mypy. No manual activation is needed.

To use another configuration, run `make run CONFIG=custom.json` or
`uv run --locked python main.py custom.json`.

The configuration file is JSON. Lines beginning with `#` are comments.
Supported keys are `highscore_filename`, `levels`, `lives`,
`points_per_pacgum`, `points_per_super_pacgum`, `points_per_ghost`, `seed`,
and `level_max_time`. Missing or invalid values use safe defaults.

Use `make debug` for pdb and `make lint` for Flake8 and mypy.

### Linux release for itch.io

Install the system zip utility, then run from the repository root:

```sh
make package
```

The root [packaging script](package.sh) uses the uv release group and builds a native Linux ZIP under
`dist/` for the current CPU. Extract it into a writable directory and run
`./Pacman config.json`. Keep config.json and [PLAY.txt](PLAY.txt) with the executable.
Both launchers require one JSON path. For the defense, upload the ZIP as a free restricted
Linux download on itch.io and verify access from the reviewer's account.

### Controls

- Arrow keys or WASD: move.
- P or Escape: pause/resume.
- Enable **Cheat Mode** in the main menu before **Start Game**. The choice
  stays fixed for the run. Ghosts cannot hurt or reset the player, and
  there is no time limit. Edible ghosts still award points. Finish all
  levels to win or return to the menu from pause to change modes.

Cheat Mode shortcuts

- N: skip the current level.
- G: freeze/unfreeze ghosts.
- L: add one life.
- X: toggle faster player movement.

Use the mouse or Up/Down and Enter to select menu actions. Escape returns
from Instructions and Highscores. After victory or defeat, type your name,
use Backspace to edit and press Enter or click Submit Score.

## Configuration

The launcher accepts a JSON object with lines starting with # as comments.
See `config.test.json` for an example. Each level uses a width (5–100) and
height (5–80), both defaulting to 10. Short lists are padded to ten levels.
Lists longer than 100 levels fall back to ten default levels to bound
startup work. If maze generation exceeds the recursion limit, only that
level is retried at 10 by 10. A second generator failure ends the run
with a diagnostic. The supplied example sets a five-minute limit for each
of its ten levels. The parser default remains 90 seconds.

`pacman/models/config_parser.py` reports bad settings on standard error. A missing,
unreadable or malformed JSON file uses all defaults. A missing or invalid
field uses its own default and unknown keys are ignored. Points accept
integers from 0 to 999999. Lives, time and seed accept integers from 1 to
999999. Strings, floats and booleans are never converted to integers.
Choose a separate writable JSON file for scores. If the default path
conflicts with the configuration, the parser tries `pacman-scores.json`
and then `~/.pacman-scores.json`.

Defaults are three lives, 90 seconds per level, seed 42, and 10, 50 and 200
points for dots, corner dots and ghosts respectively. The score path defaults
to `highscores.json` relative to the working directory.

## Highscore system

Highscores are stored as a JSON list in the file configured by
`highscore_filename`. The game keeps the highest ten valid entries. Player
names contain at most ten ASCII alphanumeric characters or spaces.

JSON makes ten local entries easy to inspect and back up without a database.
At startup the store filters malformed entries and sorts non-negative integer
scores in descending order. An unreadable file gives an empty ranking. After
victory or defeat, submitting a valid name merges the score with the latest
file and writes the best ten. A failed save keeps the name available for retry.
At least one character must be a letter or digit.

## Maze Generation

At each start, Config.generate_levels calls the assigned A-Maze-ing
MazeGenerator with (width, height), perfect=False and opposite entry and
exit corners. Level one gets the configured positive seed. Subsequent
levels use zero, which requests fresh randomness in the assigned 2.1.0
package. uv installs the assigned wheel from `pacman/res/` through
`[tool.uv.sources]`. To replace it, update the version and wheel path in
`pyproject.toml`, update the wheel exception in `.gitignore`, then run
`uv lock` and `make install`. Commit the wheel and lockfile together.
The loader checks dimensions and wall values before use.

## Implementation

The loop handles pending input, advances play, draws and presents up to
60 frames per second. Movement uses independent monotonic timers. Wall bits
1, 2, 4 and 8 encode north, east, south and west. The engine buffers turns
through the monitor and uses breadth-first search for ghost routes.
Power dots trigger ten seconds of fleeing. Eaten ghosts wait five seconds
before reappearing. The four existing spawn cells are adjacent to the corners.
Pausing shifts deadlines on resume. Clearing a level preserves lives and
score. Expired time ends the run.

## Project Management

The [project records](project_management/README.md) trace the model,
engine, UI and release work through Git history. They include technical
decisions, observed risks and acceptance checks for peer review.

## Resources

- Pygame: https://www.pygame.org/docs/
- Python JSON documentation: https://docs.python.org/3/library/json.html
- A-Maze-ing maze package: installed from the assigned wheel
- Graphical and font assets: project resource directory
- AI assistance was used to inspect the existing engine and implement the
  Pygame UI, configuration handling, and highscore persistence. AI also helped audit the subject, annotate the
  logic, adjust seed handling and rendering, package the Linux build,
  run checks and draft the project records from Git history.
