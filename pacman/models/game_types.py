from dataclasses import dataclass
from enum import Enum
from time import monotonic


@dataclass
class Position:
    """Store a column and row in the maze."""

    x: int
    y: int


class Direction(Enum):
    """Represent a one-cell step as a coordinate offset."""

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class Status(Enum):
    """Identify the current stage of a game."""

    PLAYING = "playing"
    PAUSED = "paused"
    GAMEOVER = "gameover"
    VICTORY = "victory"


class GhostStatus(Enum):
    """Indicate whether contact with a ghost awards points."""

    NORMAL = "normal"
    EDIBLE = "edible"


class PlayerPower(Enum):
    """Describe the player's power state."""

    NORMAL = "normal"
    SUPERPOWER = "superpower"


class GhostName(Enum):
    """Identify each ghost independently of its position."""

    BLINKY = 1
    PINKY = 2
    INKY = 3
    CLYDE = 4


class Ghost:
    """Store a ghost's route, spawn point and movement timers."""

    def __init__(self, name: GhostName, coordinates: Position) -> None:
        """Store a ghost's route, spawn point and movement timers."""
        self.name = name
        self.coordinates: Position = coordinates
        self.start_coordinates = coordinates
        self.path: list[Position] = []
        self.path_index = 1
        self.last_ghost_move = monotonic()
        self.player_previous_coordinates: Position | None = None
        self.status = GhostStatus.NORMAL
        self.respawn_until = 0.0


class Player:
    """Track the player's position, heading and movement time."""

    def __init__(self, coordinates: Position) -> None:
        """Track the player's position, heading and movement time."""
        self.coordinates: Position = coordinates
        self.start_coordinates = Position(coordinates.x, coordinates.y)
        self.direction = Direction.UP
        self.status = PlayerPower.NORMAL
        self.last_move = monotonic()

    def move_player(self, direction: Direction) -> None:
        """Move one cell in the supplied direction."""
        x, y = direction.value
        self.coordinates.x += x
        self.coordinates.y += y


class GameState:
    """Keep score, lives, level number and game status."""

    def __init__(self, lives: int) -> None:
        """Keep score, lives, level number and game status."""
        self.score: int = 0
        self.lives: int = lives
        self.level: int = 1
        self.status: Status = Status.PLAYING
