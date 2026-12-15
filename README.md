*This project has been created as part of the 42 curriculum by aminel-h, aelhaoui.*

# Pacman

## Description

Clear every dot in a Halloween-themed maze before time runs out. Four
ghosts patrol the corridors. Touching one costs a life, but eating a large
corner dot makes the ghosts flee for ten seconds. Catch them while they
glow to earn extra points.

Your score and remaining lives carry over between levels. Clear the last
maze to win. Running out of time or losing your last life ends the game.
The supplied configuration has ten levels and allows five minutes per level.

## Instructions

### Run from source

Install [uv](https://docs.astral.sh/uv/) and Make. The project requires
Python 3.10 or newer. The assigned MazeGenerator wheel is included in
`pacman/res/`. Keep it there so uv can verify it against the lockfile.

From the repository root, run

```sh
make install
make run
```

`make install` runs `uv sync --locked` to create or update `.venv` using
[uv.lock](uv.lock). The Makefile runs commands through uv, so you can
leave the environment inactive.

By default, `make run` loads [config.test.json](config.test.json).
With the project environment activated, the subject's launch command is
`python3 pac-man.py config.test.json`. To use your own file, run `make run CONFIG=custom.json` or
`uv run --locked python pac-man.py custom.json`. The launcher expects
exactly one configuration path.

### Controls

| Action | Control |
| --- | --- |
| Select a menu option | Click it or use Up/Down and Enter |
| Move | Arrow keys or WASD |
| Pause or resume | P or Escape |
| Leave a run | Pause and select **Return to Main Menu** |
| Save a score after victory or defeat | Type a name, edit with Backspace and press Enter |

For peer evaluation, enable **Cheat Mode** in the main menu before
selecting **Start Game**. This gives you unlimited time and immunity to
ghost collisions for the entire run. Press **G** to freeze or unfreeze
ghosts, **X** to toggle faster movement, **N** to skip a level or **L**
to add a life. Return to the menu to change modes.

### Development

| Command | Purpose |
| --- | --- |
| `make debug` | Start the game in Python's debugger |
| `make lint` | Run Flake8 and mypy with the required flags |
| `make lint-strict` | Run Flake8 and mypy in strict mode |
| `make clean` | Remove Python and mypy caches while keeping `.venv` |

### Build and play the Linux release

Install the system `zip` utility and run `make package` on the target Linux
architecture. [package.sh](package.sh) uses the uv release group to run
PyInstaller. It bundles the game, Python runtime, dependencies and artwork
into one executable. The configuration stays editable beside it.

The output filename includes the CPU architecture, for example
`dist/Pacman-Linux-x86_64.zip`. The archive contains three files.

| File | Purpose |
| --- | --- |
| `Pacman` | Linux executable |
| `config.json` | Copy of the build's `config.test.json` |
| [PLAY.txt](PLAY.txt) | Player instructions and controls |

Extract the archive into a writable directory. From that directory, run

```sh
./Pacman config.json
```

If extraction removed the executable permission, run `chmod +x Pacman`.
For the itch.io release, upload the ZIP as a free, restricted Linux
download and verify that the reviewer can access it.

## Configuration

The parser accepts a JSON object and ignores lines beginning with `#`.
An unreadable or malformed file uses all defaults. For a valid object,
the parser reports invalid or missing fields, replaces them individually
and ignores unknown keys.

| Key | Default | Meaning |
| --- | --- | --- |
| `levels` | Ten 10 × 10 mazes | List of objects with `width` and `height` |
| `lives` | 3 | Starting lives |
| `level_max_time` | 90 | Seconds per level |
| `seed` | 42 | First maze's random seed |
| `points_per_pacgum` | 10 | Points per small dot |
| `points_per_super_pacgum` | 50 | Points per corner dot |
| `points_per_ghost` | 200 | Points per edible ghost |
| `highscore_filename` | `highscores.json` | Writable JSON file for scores |

Widths range from 5 to 100 and heights from 5 to 80. Each missing or
invalid dimension defaults to 10. Short lists are padded to ten levels.
Lists longer than 100 use the default set. Points accept integers from
0 to 999999. Lives, time and seed accept integers from 1 to 999999.

## Highscore System

[HighscoreStore](pacman/models/highscores.py) keeps the ten highest valid
scores in JSON so players can inspect or back up the ranking easily.
Relative paths start in the directory where you launched the game.

Names accept up to ten ASCII letters, digits and spaces, with at least
one letter or digit. Scores must be non-negative integers. An unreadable
file produces an empty ranking. On submission, the store reloads the
latest scores, merges the new entry and saves the best ten. If saving
fails, the player can retry without retyping their name.

## Maze Generation

uv installs the assigned A-Maze-ing 2.1.0 wheel from `pacman/res/` using
the local source in [pyproject.toml](pyproject.toml). At the start of
each run, `Config.generate_levels()` requests a maze for each configured
size with `perfect=False` to allow loops. The first maze uses the configured
seed. Later mazes use zero, which requests fresh randomness in this package.

The loader checks the grid dimensions and wall values. If generation
fails, it retries that level at 10 × 10. A second failure ends the run
with an error message.

## General Software Architecture

- [pac-man.py](pac-man.py) parses the configuration and starts Pygame.
- [pacman/ui/](pacman/ui/) contains `GameMonitor`, which handles input and
  screen changes, and `GameDisplayer`, which renders the current session.
- [pacman/gameLogic/](pacman/gameLogic/) contains the engine, level
  initializer and movement controllers.
- [pacman/models/](pacman/models/) defines the shared session, configuration,
  character data and score storage.

## Implementation

The monitor targets 60 frames per second. Independent monotonic timers
control movement. Resuming shifts the deadlines by the time spent paused.

Each maze cell stores walls as bits. North, east, south and west use
1, 2, 4 and 8 respectively. Movement and rendering read the same bits.
The displayer caches the walls for each maze and prepares directional
sprites when the cell size changes. Ghosts use breadth-first search to
plan routes and wait five seconds to respawn after being eaten.

## Project Management

The [project records](project_management/README.md) include the development
timeline, technical decisions, acceptance checks and remaining manual tests.

## Resources

- [Pygame documentation](https://www.pygame.org/docs/)
- [Python JSON documentation](https://docs.python.org/3/library/json.html)
- [PyInstaller documentation](https://pyinstaller.org/en/stable/)
- [Project artwork, fonts and assigned maze package](pacman/res/)

AI assistance supported code review, UI development, configuration parsing,
score persistence, maze integration, packaging, testing and documentation.
