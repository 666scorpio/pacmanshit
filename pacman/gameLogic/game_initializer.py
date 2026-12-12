from pacman.models.game_session import GameSession
from pacman.models.game_types import Player
from pacman.models.game_types import Position
from pacman.models.game_types import Ghost
from pacman.models.game_types import GameState
from pacman.models.game_types import GhostName
from math import dist

class GameInitializer():
    def __init__(self, game_configs):
        self.game_configs = game_configs
        self.width = 0
        self.height = 0

    def init_game(self, level):
        self.width = self.game_configs.levels[level].width
        self.height = self.game_configs.levels[level].height
        self.maze = self.game_configs.levels[level].maze
        player = self.create_player()
        ghosts = self.create_ghosts()
        pacgums = self.create_pacgums(player)
        game_state = GameState(self.game_configs.lives)
        remaining_pacgums = 0
        for i in range(len(pacgums)):
            for j in range(len(pacgums[0])):
                if pacgums[i][j]:
                    remaining_pacgums += 1
        timer = self.game_configs.level_max_time
        game_session = GameSession(self.maze, player, ghosts, pacgums, game_state, self.game_configs.points_per, timer, remaining_pacgums)
        return game_session

    def nearest_open_cell(self, tx, ty, taken=()):
        best = None
        best_d = None
        for y in range(self.height):
            for x in range(self.width):
                if self.maze[y][x] == 15 or (x, y) in taken:
                    continue
                d = dist((x, y), (tx, ty))
                if best_d is None or d < best_d:
                    best_d = d
                    best = (x, y)
        return best

    def create_player(self):
        x, y = self.nearest_open_cell(self.width // 2, self.height // 2)
        return Player(Position(x, y))

    def create_ghosts(self):
        w = self.width
        h = self.height
        positions = [
            (1, 0), (1, h-1), (w-1, 1), (w-2, h-1)
        ]
        ghosts = []
        for i, pos in enumerate(positions, 1):
            ghosts.append(Ghost(GhostName(i), Position(pos[0], pos[1])))
        return ghosts

    def create_pacgums(self, player):
        pacgums_positions = []
        corners = [
            (0, 0),
            (0, self.height - 1),
            (self.width - 1, 0),
            (self.width - 1, self.height - 1)
        ]
        superpacgums_positions = []
        taken = set()
        for cx, cy in corners:
            x, y = self.nearest_open_cell(cx, cy, taken)
            taken.add((x, y))
            superpacgums_positions.append((x, y))
        for y in range(self.height):
            for x in range(self.width):
                if self.maze[y][x] == 15:
                    continue
                if (x, y) == (player.coordinates.x, player.coordinates.y):
                    continue
                if (x, y) not in superpacgums_positions:
                    pacgums_positions.append(Position(x, y))
        pacgums_grid = [[0 for _ in range(self.width)]
                        for _ in range(self.height)]
        for position in pacgums_positions:
            pacgums_grid[position.y][position.x] = 1
        for x, y in superpacgums_positions:
            pacgums_grid[y][x] = 2
        return pacgums_grid