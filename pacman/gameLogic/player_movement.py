from pacman.models.game_session import GameSession
from pacman.models.game_types import Direction
from pacman.models.game_types import Position
from time import monotonic

WALL_BIT: dict[Direction, int] = {
    Direction.UP: 1,  # north
    Direction.RIGHT: 2,  # east
    Direction.DOWN: 4,  # south
    Direction.LEFT: 8,  # west
}


class PlayerMovement:
    """Check movement timing and corridor access for the player."""

    def __init__(self, game_session: GameSession) -> None:
        """Check movement timing and corridor access for the player."""
        self.game_session = game_session
        self.player = game_session.player
        self.player.last_move = monotonic()
        self.player_move_interval = 0.15

    def ready_move_again(self) -> bool:
        """Consume a movement interval if enough time has elapsed."""
        current_time = monotonic()
        if (
            current_time - self.player.last_move
            >= self.player_move_interval
        ):
            self.player.last_move = current_time
            return True
        return False

    def can_move(self, coordinates: Position, direction: Direction) -> bool:
        """Check bounds and walls for a proposed player step."""
        dx, dy = direction.value
        move_position = Position(coordinates.x + dx, coordinates.y + dy)
        if (
            (0 <= move_position.x < len(self.game_session.maze[0]))
            and (0 <= move_position.y < len(self.game_session.maze))
            and self.game_session.maze[move_position.y][move_position.x]
            != 15
            and not self.game_session.maze[coordinates.y][coordinates.x]
            & WALL_BIT[direction]
        ):
            return True
        return False

    def move_player(self, direction: Direction) -> bool:
        """Move one cell in the supplied direction."""
        if self.can_move(self.player.coordinates, direction):
            dx, dy = direction.value
            self.player.direction = direction
            self.player.coordinates = Position(
                self.player.coordinates.x + dx,
                self.player.coordinates.y + dy,
            )
            return True
        return False
