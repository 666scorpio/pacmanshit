"""Read commented JSON and recover from bad game settings."""

import json
import os
import sys
from pathlib import Path
from typing import Any

from pacman.models.game_config import Config, DEFAULT_SIZE

DEFAULT_SCORE_FILE = "highscores.json"
MIN_LEVELS = 10
MAX_LEVELS = 100
DEFAULTS = {
    "width": DEFAULT_SIZE,
    "height": DEFAULT_SIZE,
    "lives": 3,
    "level_max_time": 90,
    "seed": 42,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
}


class ConfigParser:
    """Validate each field independently before constructing a Config."""

    def __init__(self, path: str | Path) -> None:
        """Remember the source path to protect it from score writes."""
        self.path = Path(path)

    def read(self) -> dict[str, Any] | None:
        """Ignore full-line comments and recover from file and JSON errors."""
        try:
            if self.path.suffix.lower() != ".json" or not self.path.is_file():
                raise ValueError("expected an existing .json file")
            with self.path.open(encoding="utf-8-sig") as source:
                data = json.loads("".join(
                    line for line in source
                    if not line.lstrip().startswith("#")
                ))
            if not isinstance(data, dict):
                raise ValueError("expected a JSON object")
            return data
        except (OSError, ValueError, RecursionError) as error:
            print(f"{self.path}: {error}. Using defaults.", file=sys.stderr)
            return None

    @staticmethod
    def number(data: dict[str, Any], key: str, minimum: int = 1,
               maximum: int = 999999, prefix: str = "") -> int:
        """Reject booleans, floats and integers outside the allowed range."""
        value = data.get(key)
        if type(value) is int and minimum <= value <= maximum:
            return value
        default = DEFAULTS[key]
        print(f"Missing or invalid {prefix}{key}, using {default}",
              file=sys.stderr)
        return default

    def levels(self, value: object) -> list[dict[str, int]]:
        """Keep valid dimensions and supply missing levels independently."""
        if not isinstance(value, list) or len(value) > MAX_LEVELS:
            print("Invalid levels, using ten default levels", file=sys.stderr)
            value = []
        sizes: list[dict[str, int]] = []
        for index, level in enumerate(value):
            if not isinstance(level, dict):
                level = {}
            prefix = f"levels[{index}]."
            sizes.append({
                "width": self.number(level, "width", 5, 100, prefix),
                "height": self.number(level, "height", 5, 80, prefix),
            })
        if len(sizes) < MIN_LEVELS:
            print("Filling missing levels with defaults", file=sys.stderr)
        while len(sizes) < MIN_LEVELS:
            sizes.append({"width": DEFAULT_SIZE, "height": DEFAULT_SIZE})
        return sizes

    def safe_path(self, filename: object) -> bool:
        """Check the score destination without creating or truncating it."""
        if not isinstance(filename, str) or not filename.strip():
            return False
        if any(ord(char) < 32 for char in filename):
            return False
        try:
            path = Path(filename)
            if path.suffix.lower() != ".json" or filename.endswith("/"):
                return False
            if path.resolve() == self.path.resolve() or path.is_symlink():
                return False
            if len(os.fsencode(path.absolute())) >= 4096:
                return False
            if any(len(os.fsencode(part)) > 255 for part in path.parts):
                return False
            if path.exists():
                return (path.is_file() and path.stat().st_nlink == 1
                        and os.access(path, os.R_OK | os.W_OK))
            parent = path.parent
            while not parent.exists() and parent != parent.parent:
                parent = parent.parent
            return parent.is_dir() and os.access(parent, os.W_OK | os.X_OK)
        except (OSError, ValueError, RuntimeError):
            return False

    def score_file(self, value: object) -> str:
        """Avoid overwriting even a config named highscores.json."""
        if isinstance(value, str) and self.safe_path(value):
            return value
        alternatives = [DEFAULT_SCORE_FILE, "pacman-scores.json"]
        if os.environ.get("HOME"):
            alternatives.append(str(Path.home() / ".pacman-scores.json"))
        for name in alternatives:
            if self.safe_path(name):
                print(f"Invalid highscore_filename, using {name}",
                      file=sys.stderr)
                return name
        raise ValueError("No safe score destination in the working directory")

    def parse(self) -> Config:
        """Build a playable configuration and ignore unknown keys."""
        data = self.read()
        if data is None:
            data = dict(DEFAULTS)
            data["highscore_filename"] = DEFAULT_SCORE_FILE
            data["levels"] = [
                {"width": DEFAULT_SIZE, "height": DEFAULT_SIZE}
                for _ in range(MIN_LEVELS)
            ]
        return Config(
            highscore_filename=self.score_file(data.get("highscore_filename")),
            level_array=self.levels(data.get("levels")),
            points_per_pacgum=self.number(data, "points_per_pacgum", 0),
            points_per_super_pacgum=self.number(
                data, "points_per_super_pacgum", 0),
            points_per_ghost=self.number(data, "points_per_ghost", 0),
            seed=self.number(data, "seed"),
            level_max_time=self.number(data, "level_max_time"),
            lives=self.number(data, "lives"),
        )
