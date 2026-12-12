from pacman.gameLogic.game_initializer import GameInitializer
from pacman.models.game_types import Position
from pacman.models.game_types import GhostStatus
from pacman.models.game_types import Status
from pacman.models.game_types import Direction
from pacman.gameLogic.ghosts_movement import GhostsMovement
from pacman.gameLogic.player_movement import PlayerMovement
from copy import copy
from time import monotonic
RESPAWN_DELAY = 5.0

class GameEngine():
    def __init__(self, game_configs):
        self.game_configs = game_configs
        self.game_initializer = GameInitializer(game_configs) 
        self.load_level(0)
        self.paused_at = 0.0
        self.invincible = False
        self.ghosts_frozen = False

    def load_level(self, index, previous_state=None):
        self.game_session = self.game_initializer.init_game(index)
        self.game_session.game_state.level = index + 1
        if previous_state is not None:
            self.game_session.game_state.score = previous_state.score
            self.game_session.game_state.lives = previous_state.lives
        self.player = self.game_session.player
        self.ghosts_movement = GhostsMovement(self.game_session)
        self.player_movement = PlayerMovement(self.game_session)
        self.edible_timer = 0.0
        self.start_time = monotonic()

    def skip_level(self):
        """Cheat: immediately satisfy the current level's win condition."""
        self.game_session.remaining_pacgums = 0
        self.check_win_condition()

    def add_life(self):
        """Cheat: add one remaining life."""
        self.game_session.game_state.lives += 1

    def set_player_speed(self, faster):
        """Cheat: change player movement interval."""
        self.player_movement.player_move_interval = 0.08 if faster else 0.15

    def check_win_condition(self):
        if self.game_session.remaining_pacgums > 0:
            return
        if self.game_session.game_state.level < len(self.game_configs.levels):
            self.load_level(self.game_session.game_state.level, self.game_session.game_state)
        else:
            self.game_session.game_state.status = Status.VICTORY
       
    def check_level_timer(self):
        if self.invincible:
            return
        if monotonic() >= self.start_time + self.game_session.timer:
            self.game_session.game_state.status = Status.GAMEOVER

    def pause(self):
        if self.game_session.game_state.status != Status.PLAYING:
            return
        self.game_session.game_state.status = Status.PAUSED
        self.paused_at = monotonic()

    def resume(self):
        if self.game_session.game_state.status != Status.PAUSED:
            return
        time_paused = monotonic() - self.paused_at
        self.player.last_move += time_paused
        if self.edible_timer:
            self.edible_timer += time_paused
        for ghost in self.game_session.ghosts:
            ghost.last_ghost_move += time_paused
            if ghost.respawn_until:
                ghost.respawn_until += time_paused
        self.game_session.timer += time_paused
        self.game_session.game_state.status = Status.PLAYING

    def lose_life(self):
        state = self.game_session.game_state
        if self.invincible:
            return
        state.lives = max(0, state.lives - 1)
        if state.lives == 0:
            state.status = Status.GAMEOVER

    def add_score(self, score):
        self.game_session.game_state.score += score

    def make_ghosts_edible(self):
        for ghost in self.game_session.ghosts:
            ghost.status = GhostStatus.EDIBLE
        self.edible_timer = monotonic() + 10.0

    def is_respawning(self, ghost):
        return monotonic() < ghost.respawn_until

    def check_edible_timer(self):
        if self.edible_timer and monotonic() >= self.edible_timer:
            for ghost in self.game_session.ghosts:
                ghost.status = GhostStatus.NORMAL
                ghost.path = self.ghosts_movement.get_ghost_path(ghost)
                ghost.path_index = 1
            self.edible_timer = 0.0

    def check_if_pacgum(self, position: Position):
        pacgum = self.game_session.pacgums[position.y][position.x]
        if pacgum:
            if pacgum == 1:
                self.add_score(self.game_session.points_per["pacgum"])
            elif pacgum == 2:
                self.add_score(self.game_session.points_per["superpacgum"])
                self.make_ghosts_edible()
            self.game_session.pacgums[position.y][position.x] = 0
            self.game_session.remaining_pacgums -= 1

    def handle_ghost_collision(self, ghost):
        if ghost.status == GhostStatus.EDIBLE:
            self.add_score(self.game_session.points_per["ghost"])
            ghost.status = GhostStatus.NORMAL
            self.ghosts_movement.reset_ghost(ghost)
            ghost.respawn_until = monotonic() + RESPAWN_DELAY
        elif not self.invincible:
            self.lose_life()
            self.edible_timer = 0.0
            for g in self.game_session.ghosts:
                g.status = GhostStatus.NORMAL
                g.respawn_until = 0.0
            self.player.coordinates = copy(self.player.start_coordinates)
            for g in self.game_session.ghosts:
                self.ghosts_movement.reset_ghost(g)

    def check_collisions(self):
        for ghost in self.game_session.ghosts:
            if self.is_respawning(ghost):
                continue
            if ghost.coordinates == self.player.coordinates:
                self.handle_ghost_collision(ghost)

    def update(self, player_next_direction: Direction | None):
        if self.game_session.game_state.status != Status.PLAYING:
            return
        if self.player_movement.ready_move_again():
            moved = False
            if player_next_direction is not None:
                moved = self.player_movement.move_player(player_next_direction)
            if not moved:
                moved = self.player_movement.move_player(self.player.direction)
            if moved:
                self.check_if_pacgum(self.player.coordinates)
                self.check_collisions()
                self.check_win_condition()
        if not self.ghosts_frozen:
            for ghost in self.game_session.ghosts:
                if self.is_respawning(ghost):
                    continue
                if self.ghosts_movement.can_ghost_move(ghost):
                    self.ghosts_movement.move_ghost(ghost)
        for ghost in self.game_session.ghosts:
            if ghost.status == GhostStatus.EDIBLE:
                self.check_edible_timer()
                break
        self.check_collisions()
        self.check_level_timer()