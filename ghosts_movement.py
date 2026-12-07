from .models.game_types import Ghost
from .models.game_types import Position
from .models.game_types import GhostStatus
from .models.game_types import Status
from .models.game_types import PlayerPower
from .models.game_types import GhostName
from .models.game_types import Direction
from time import monotonic
from math import dist
from copy import copy
from .player_movement import WALL_BIT
from collections import deque

class GhostsMovement():
    def __init__(self, game_session):
        self.game_session = game_session
        self.player = game_session.player
        self.player_previous_coordinates = copy(self.player.coordinates)
        self.ghost_move_interval = 0.3

    def can_ghost_move(self, ghost):
        current_time = monotonic()
        if current_time - ghost.last_ghost_move >= self.ghost_move_interval:
            ghost.last_ghost_move = current_time
            return True
        return False
    
    def get_shortest_path(self, start, goal):
        begin = (start.x, start.y)
        target = (goal.x, goal.y)
        parents = {begin: None}
        quee = deque([begin])
        while quee and target not in parents:
            x, y = quee.popleft()
            for direction in Direction:
                if not self.can_step(Position(x, y), direction):
                    continue
                dx, dy = direction.value
                nxt = (x + dx, y + dy)
                if nxt not in parents:
                    parents[nxt] = (x, y)
                    quee.append(nxt)

        if target in parents:
            end = target
        else:
            end = min(parents, key=lambda c: dist(c, target))
        path = []
        node = end
        while node is not None:
            path.append(Position(*node))
            node = parents[node]
        path.reverse()
        return path

    def get_ghost_path(self, ghost):
        #blinky is the red ghost
        if ghost.name == GhostName.BLINKY:
            target = self.player.coordinates
        #pinky is the pink one lol
        elif ghost.name == GhostName.PINKY:
            player_direction_x, player_direction_y = self.player.direction.value
            target = Position(
                self.player.coordinates.x + (player_direction_x * 4),
                self.player.coordinates.y + (player_direction_y * 4)
            )
        #inky is the light blue ghost
        elif ghost.name == GhostName.INKY:
            player_direction_x, player_direction_y = self.player.direction.value
            pivot = Position(
                self.player.coordinates.x + (2 * player_direction_x),
                self.player.coordinates.y + (2 * player_direction_y)
                )
            blinky = self.game_session.ghosts[0]
            target = Position(
                pivot.x + (pivot.x - blinky.coordinates.x),
                pivot.y + (pivot.y - blinky.coordinates.y)
            )
        #clyde is the orange one
        elif ghost.name == GhostName.CLYDE:
            distance = dist(
                (ghost.coordinates.x, ghost.coordinates.y),
                (self.player.coordinates.x, self.player.coordinates.y)
                )
            if distance >= 8:
                target = Position(
                    self.player.coordinates.x,
                    self.player.coordinates.y)
            else:
                target = Position(
                    ghost.start_coordinates.x,
                    ghost.start_coordinates.y)
        return self.get_shortest_path(ghost.coordinates, target)

    def reset_ghost(self, ghost):
        ghost.coordinates = copy(ghost.start_coordinates)
        ghost.path = self.get_ghost_path(ghost)
        ghost.path_index = 1

    def can_step(self, coordinates, direction: Direction):
        dx, dy = direction.value
        move_position = Position(
            coordinates.x + dx,
            coordinates.y + dy
        )
        if (0 <= move_position.x < len(self.game_session.maze[0])) and\
            (0 <= move_position.y < len(self.game_session.maze)) and\
            self.game_session.maze[move_position.y][move_position.x] != 15 and\
            not self.game_session.maze[coordinates.y][coordinates.x]\
                & WALL_BIT[direction]:
            return True
        return False

    def flee(self, ghost):
        px, py = self.player.coordinates.x, self.player.coordinates.y
        best = None
        best_d = -1.0
        for direction in Direction:
            if not self.can_step(ghost.coordinates, direction):
                continue
            dx, dy = direction.value
            nx = ghost.coordinates.x + dx
            ny = ghost.coordinates.y + dy
            d = dist((nx, ny), (px, py))
            if d > best_d:
                best_d = d
                best = Position(nx, ny)
        if best is not None:
            ghost.coordinates = best

    def move_ghost(self, ghost): 
        if ghost.status == GhostStatus.EDIBLE:
            self.flee(ghost)
            return
        else:     
            if ghost.player_previous_coordinates != self.player.coordinates:
                ghost.player_previous_coordinates = Position(
                    self.player.coordinates.x,
                    self.player.coordinates.y)
                ghost.path = self.get_ghost_path(ghost)
                ghost.path_index = 1
            if ghost.path_index >= len(ghost.path):
                ghost.path = self.get_ghost_path(ghost)
                ghost.path_index = 1
            if len(ghost.path) < 2:
                return
            ghost.coordinates = Position(
                ghost.path[ghost.path_index].x,
                ghost.path[ghost.path_index].y)
            ghost.path_index += 1