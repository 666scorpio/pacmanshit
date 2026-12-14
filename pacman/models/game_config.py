"""Store validated settings and generated levels."""

import sys
from importlib import import_module

try:
    MazeGenerator = import_module("mazegenerator").MazeGenerator
except ModuleNotFoundError as error:
    if error.name != "mazegenerator":
        raise
    from pacman.vendor.mazegenerator import MazeGenerator

DEFAULT_SIZE = 10


class Level:
    """Store the dimensions and wall grid of one maze."""

    def __init__(self, width: int, height: int, seed: int) -> None:
        """Generate the grid through the assigned package."""
        self.width = width
        self.height = height
        try:
            generator = MazeGenerator(
                size=(width, height),
                perfect=False,
                entry_cell=(0, 0),
                exit_cell=(-1, -1),
                seed=seed,
            )
            maze = generator.maze
            if (len(maze) != height or any(len(row) != width for row in maze)
                    or any(type(cell) is not int or not 0 <= cell <= 15
                           for row in maze for cell in row)):
                raise ValueError("Invalid maze dimensions or wall values")
            self.maze: list[list[int]] = maze
        except (RuntimeError, ValueError, LookupError, TypeError,
                AttributeError, OSError) as error:
            raise ValueError(f"Maze generation failed: {error}") from error


class Config:
    """Expose the game settings and levels used by the engine."""

    def __init__(
        self,
        highscore_filename: str,
        level_array: list[dict[str, int]],
        points_per_pacgum: int,
        points_per_super_pacgum: int,
        points_per_ghost: int,
        seed: int,
        level_max_time: int,
        lives: int,
    ) -> None:
        """Store validated settings until the next game starts."""
        self.highscore_filename = highscore_filename
        self.level_array = level_array.copy()
        self.points_per = {
            "pacgum": points_per_pacgum,
            "superpacgum": points_per_super_pacgum,
            "ghost": points_per_ghost,
        }
        self.seed = seed
        self.level_max_time = level_max_time
        self.lives = lives
        self.levels: list[Level] = []

    def generate_levels(self) -> None:
        """Keep level one reproducible and randomize later levels per run."""
        self.levels.clear()
        for index, size in enumerate(self.level_array):
            level_seed = self.seed if index == 0 else 0
            try:
                level = Level(size["width"], size["height"], level_seed)
            except ValueError as error:
                print(f"levels[{index}]: {error}. Using default dimensions.",
                      file=sys.stderr)
                level = Level(DEFAULT_SIZE, DEFAULT_SIZE, level_seed)
            self.levels.append(level)
