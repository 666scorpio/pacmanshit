"""Coordinate Pygame input, the game engine and score storage."""

from math import ceil
from time import monotonic

import pygame as pg

from pacman.gameLogic.game_engine import GameEngine
from pacman.models.game_config import Config
from pacman.models.game_types import Direction, Status
from pacman.models.highscores import HighscoreStore
from pacman.ui.displayer import GameDisplayer

MOVES = {
    pg.K_UP: Direction.UP, pg.K_w: Direction.UP,
    pg.K_DOWN: Direction.DOWN, pg.K_s: Direction.DOWN,
    pg.K_LEFT: Direction.LEFT, pg.K_a: Direction.LEFT,
    pg.K_RIGHT: Direction.RIGHT, pg.K_d: Direction.RIGHT,
}
ENTER = (pg.K_RETURN, pg.K_KP_ENTER)


class GameMonitor:
    """Route events according to the visible screen and engine status."""

    def __init__(self, config: Config) -> None:
        """Load scores immediately but start the timer only on Start Game."""
        self.config = config
        self.display = GameDisplayer()
        self.store = HighscoreStore(config.highscore_filename)
        self.entries = self.store.load()
        self.engine: GameEngine
        self.running = True
        self.cheats = False
        self.fast = False
        self.direction: Direction | None = None
        self.name = ""
        self.error = ""
        self.screen = "menu"
        self.selected = 0

    def show(self, screen: str) -> None:
        """Reset keyboard focus when changing screens."""
        self.screen = screen
        self.selected = 0

    def labels(self) -> list[str]:
        """List the actions in their display order."""
        if self.screen == "menu":
            value = "ON" if self.cheats else "OFF"
            return ["Start Game", "View Highscores", "Instructions",
                    "Cheat Mode   " + value, "Exit"]
        if self.screen == "paused":
            return ["Resume Game", "Return to Main Menu"]
        if self.screen == "result":
            return ["Submit Score"]
        if self.screen == "playing":
            return []
        return ["Main Menu"]

    def activate(self, action: str) -> None:
        """Use identical actions for mouse clicks and Enter."""
        if action == "Start Game":
            self.engine = GameEngine(self.config)
            self.engine.invincible = self.cheats
            self.session = self.engine.game_session
            self.fast = False
            self.direction = None
            self.name = self.error = ""
            self.show("playing")
        elif action == "View Highscores":
            self.show("scores")
        elif action == "Instructions":
            self.show("instructions")
        elif action.startswith("Cheat Mode"):
            self.cheats = not self.cheats
        elif action == "Exit":
            self.running = False
        elif action == "Resume Game":
            self.engine.resume()
            self.show("playing")
        elif action == "Submit Score":
            self.submit()
        else:
            self.show("menu")

    def submit(self) -> None:
        """Leave the result screen only after a successful submission."""
        if self.screen != "result":
            return
        if not self.store.valid_name(self.name):
            self.error = "Enter a name with at least one letter or digit."
            return
        score = self.engine.game_session.game_state.score
        try:
            self.entries = self.store.add_score(self.name, score)
        except OSError:
            self.error = "Save failed. Retry or press Escape to leave."
            return
        self.show("menu")

    def play_key(self, key: int) -> None:
        """Buffer turns and delegate the evaluation actions to the engine."""
        engine = self.engine
        if key in MOVES:
            self.direction = MOVES[key]
        elif key in (pg.K_p, pg.K_ESCAPE):
            engine.pause()
            self.show("paused")
        elif self.cheats:
            if key == pg.K_g:
                engine.ghosts_frozen = not engine.ghosts_frozen
            elif key == pg.K_l:
                engine.add_life()
            elif key == pg.K_x:
                self.fast = not self.fast
                engine.set_player_speed(self.fast)
            elif key == pg.K_n:
                engine.skip_level()
                self.sync_session()

    def key(self, event: pg.event.Event, labels: list[str]) -> None:
        """Keep name entry separate from gameplay shortcuts."""
        key = event.key
        if self.screen == "playing":
            self.play_key(key)
        elif key in ENTER:
            self.activate(labels[self.selected])
        elif self.screen == "result":
            if not self.error.startswith("Save failed"):
                self.error = ""
            char = getattr(event, "unicode", "")
            if key == pg.K_BACKSPACE:
                self.name = self.name[:-1]
            elif key == pg.K_ESCAPE and self.error.startswith("Save failed"):
                self.show("menu")
            elif len(self.name) < 10 and len(char) == 1 and char.isascii():
                if char.isalnum() or char == " ":
                    self.name += char
        elif key == pg.K_ESCAPE or (self.screen == "paused" and key == pg.K_p):
            if self.screen == "paused":
                self.activate("Resume Game")
            else:
                self.show("menu")
        elif key in (pg.K_UP, pg.K_DOWN):
            step = 1 if key == pg.K_DOWN else -1
            self.selected = (self.selected + step) % len(labels)

    def handle(self, event: pg.event.Event) -> None:
        """Hit-test only visible buttons and accept left clicks."""
        labels = self.labels()
        if event.type == pg.QUIT:
            self.running = False
        elif event.type == pg.KEYDOWN:
            self.key(event, labels)
        elif event.type in (pg.MOUSEMOTION, pg.MOUSEBUTTONDOWN):
            for index, label in enumerate(labels):
                rect = self.display.button_rect(index, len(labels))
                if rect.collidepoint(event.pos):
                    self.selected = index
                    if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                        self.activate(label)
                    break

    def update(self) -> None:
        """Follow engine transitions, including a level loaded by a cheat."""
        if self.screen != "playing":
            return
        self.engine.update(self.direction)
        self.sync_session()

    def sync_session(self) -> None:
        """Refresh references immediately after a level change or finish."""
        session = self.engine.game_session
        if session is not self.session:
            self.session = session
            self.direction = None
            self.engine.set_player_speed(self.fast)
        if session.game_state.status in (Status.GAMEOVER, Status.VICTORY):
            self.show("result")

    def draw(self) -> None:
        """Freeze both animation and countdown at the pause instant."""
        view = self.display
        if self.screen == "menu":
            view.menu(self.cheats)
        elif self.screen == "instructions":
            view.instructions()
        elif self.screen == "scores":
            view.scores(self.entries)
        elif self.screen == "result":
            state = self.engine.game_session.game_state
            view.result(state.status == Status.VICTORY, state.score,
                        self.name, self.error)
        else:
            paused = self.screen == "paused"
            now = self.engine.paused_at if paused else monotonic()
            deadline = self.engine.start_time + self.engine.game_session.timer
            seconds = max(0, ceil(deadline - now))
            view.game(self.engine, now, seconds, self.cheats, self.fast)
            if paused:
                view.pause()
        view.buttons(self.labels(), self.selected)

    def run(self) -> None:
        """Limit drawing to 60 FPS while the engine controls movement."""
        clock = pg.time.Clock()
        while self.running:
            for event in pg.event.get():
                self.handle(event)
                if not self.running:
                    return
            self.update()
            self.draw()
            pg.display.flip()
            clock.tick(60)
