# Pacman

*This project has been created as part of the 42 curriculum.*

## Description

A Pygame implementation of Pacman with multiple generated levels, ghosts,
pacgums, super-pacgums, scoring, lives, a level timer, pause support,
highscores, and an evaluator cheat mode.

## Project layout

- `pac-man.py` launches the application.
- `pacman/ui/` handles input, screens and rendering.
- `pacman/gameLogic/` manages levels, movement and collisions.
- `pacman/models/` holds game data, configuration parsing and score storage.
- `pacman/res/` contains fonts, sprites and backgrounds.
- `mazegenerator/` contains the assigned maze package.

## Instructions

Install dependencies:

```sh
make install
```

Run the game:

```sh
python3 pac-man.py config.test.json
```

The configuration file is JSON. Lines beginning with `#` are comments.
Supported keys are `highscore_filename`, `levels`, `lives`,
`points_per_pacgum`, `points_per_super_pacgum`, `points_per_ghost`, `seed`,
and `level_max_time`. Missing or invalid values use safe defaults.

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
height (5–80), both defaulting to 21. Short lists are padded to ten levels.
Lists longer than 100 levels fall back to ten default levels to bound
startup work. If maze generation exceeds the recursion limit, only that
level is retried at 21 by 21.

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

## Highscores

Highscores are stored as a JSON list in the file configured by
`highscore_filename`. The game keeps the highest ten valid entries. Player
names contain at most ten ASCII alphanumeric characters or spaces.

## Resources

- Pygame: https://www.pygame.org/docs/
- Python JSON documentation: https://docs.python.org/3/library/json.html
- A-Maze-ing maze package: included locally in `mazegenerator/`
- Graphical and font assets: project resource directory
- AI assistance was used to inspect the existing engine and implement the
  Pygame UI, configuration handling, and highscore persistence.
