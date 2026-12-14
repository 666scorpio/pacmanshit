from pacman.models.game_types import Ghost, Player, GameState
from enum import Enum


class SessionState(Enum):
    """Identify session lifecycle states."""

    PAUSED = 0
    OVER = 1
    PLAYING = 2


class GameSession:
    """Group the mutable objects and counters for one level."""

    def __init__(
        self,
        maze: list[list[int]],
        player: Player,
        ghosts: list[Ghost],
        pacgums: list[list[int]],
        game_state: GameState,
        points_per: dict[str, int],
        timer: float,
        remaining_pacgums: int,
    ) -> None:
        """Group the mutable objects and counters for one level."""
        self.maze = maze
        self.player = player
        self.ghosts = ghosts
        self.pacgums = pacgums
        self.game_state = game_state
        self.points_per = points_per
        self.state = SessionState(0)
        self.timer = timer
        self.remaining_pacgums = remaining_pacgums
