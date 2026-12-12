"""Store validated settings and generated levels."""

import sys

from mazegenerator import MazeGenerator

DEFAULT_SIZE = 21


class Level:
    """Store the dimensions and wall grid of one maze."""

    def __init__(self, width: int, height: int, seed: int) -> None:
        """Generate the grid through the assigned package."""
        self.width = width
        self.height = height
        generator = MazeGenerator(
            size=(width, height),
            perfect=False,
            entry_cell=(0, 0),
            exit_cell=(-1, -1),
            seed=seed,
        )
        self.maze = generator.maze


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
        """Retry only the maze that exceeded the generator's limits."""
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
        for index, size in enumerate(self.level_array):
            try:
                level = Level(size["width"], size["height"], self.seed)
            except (RecursionError, ValueError, IndexError) as error:
                print(f"levels[{index}]: {error}. Using default dimensions.",
                      file=sys.stderr)
                level = Level(DEFAULT_SIZE, DEFAULT_SIZE, self.seed)
                self.level_array[index] = {
                    "width": DEFAULT_SIZE, "height": DEFAULT_SIZE,
                }
            self.levels.append(level)
