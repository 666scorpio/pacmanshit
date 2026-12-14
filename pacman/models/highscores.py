"""Persistent storage for Pacman top-ten scores."""

import json
import re
from pathlib import Path
from typing import Any


PLAYER_NAME_PATTERN = re.compile(r"^[A-Za-z0-9 ]+$")


class HighscoreStore:
    """Load, validate, update, and save top-ten high scores."""

    def __init__(self, filename: str) -> None:
        """Keep the validated score destination for this run."""
        self.path = Path(filename)

    def load(self) -> list[dict[str, Any]]:
        """Load valid entries from disk."""
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError):
            return []
        if not isinstance(data, list):
            return []

        valid: list[dict[str, Any]] = []
        for entry in data:
            if not isinstance(entry, dict):
                continue
            name = entry.get("name")
            score = entry.get("score")
            if not self.valid_name(name):
                continue
            if (
                not isinstance(score, int)
                or isinstance(score, bool)
                or score < 0
            ):
                continue
            valid.append({"name": name, "score": score})
        return sorted(valid, key=lambda item: item["score"], reverse=True)[:10]

    def save(self, entries: list[dict[str, Any]]) -> bool:
        """Save entries and report whether the operation succeeded."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps(entries[:10], indent=2),
                encoding="utf-8",
            )
            return True
        except OSError:
            return False

    def add_score(self, name: str, score: int) -> list[dict[str, Any]]:
        """Add a validated score and persist the top ten."""
        if (not self.valid_name(name) or type(score) is not int or score < 0):
            return self.load()
        entries = self.load()
        entries.append({"name": name[:10], "score": score})
        entries.sort(key=lambda item: item["score"], reverse=True)
        # entries = entries[:10]
        if not self.save(entries):
            raise OSError(f"Could not save scores to {self.path}")
        return entries

    @staticmethod
    def valid_name(name: object) -> bool:
        """Return whether a name is suitable for the highscore list."""
        if not isinstance(name, str):
            return False
        return (
            1 <= len(name) <= 10
            and PLAYER_NAME_PATTERN.fullmatch(name) is not None
            and any(character.isalnum() for character in name)
        )
