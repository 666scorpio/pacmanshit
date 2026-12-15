"""Draw the cemetery menus and the current session."""

from pathlib import Path
from typing import Any

import pygame as pg

from pacman.gameLogic.game_engine import GameEngine
from pacman.models.game_types import Direction, Ghost, GhostName, GhostStatus

RES = Path(__file__).resolve().parents[1] / "res"
CREAM = "#fff1dd"
AMBER = "#ffad50"
LILAC = "#c2a6ed"
INK = "#110c20"
COLORS = {GhostName.BLINKY: "red", GhostName.PINKY: "purple",
          GhostName.INKY: "blue", GhostName.CLYDE: "orange"}
SHORTCUTS = ["G   Freeze ghosts", "X   Fast movement",
             "N   Skip level", "L   Extra life"]


class GameDisplayer:
    """Keep loaded artwork and redraw only changing game elements."""

    def __init__(self) -> None:
        """Prepare the window before converting images to its pixel format."""
        self.window = pg.display.set_mode((1280, 720))
        pg.display.set_caption("Pacman")
        self.cx = self.window.get_width() // 2
        self.area = pg.Rect(20, 20, 976, 680)
        art = pg.image.load(RES / "themes/background.png").convert()
        self.background = pg.transform.smoothscale(art, self.window.get_size())
        self.shade = pg.Surface(self.window.get_size(), pg.SRCALPHA)
        self.shade.fill((8, 4, 17, 175))
        self.fonts = {size: pg.font.Font(None, size)
                      for size in (24, 30, 36, 48)}
        for size in (68, 110):
            self.fonts[size] = pg.font.Font(RES / "fonts/bloody.ttf", size)
        self.originals = {}
        names = ["pacman_open", "pacman_closed"]
        for color in COLORS.values():
            names.extend([color + "_ghost", color + "_ghost_edible"])
        for name in names:
            path = RES / "characters" / (name + ".png")
            self.originals[name] = pg.image.load(path).convert_alpha()
        self.maze: list[list[int]] | None = None
        self.cell = 0
        self.sprites: dict[tuple[str, Direction], pg.Surface] = {}
        self.ghost_moves: dict[GhostName, tuple[int, int, Direction]] = {}

    def text(self, value: str, x: int, y: int, size: int = 30,
             color: str = CREAM) -> None:
        """Center a label around a point."""
        label = self.fonts[size].render(value, True, color)
        self.window.blit(label, label.get_rect(center=(x, y)))

    def panel(self, rect: pg.Rect) -> None:
        """Draw a dark panel with a fine violet edge."""
        pg.draw.rect(self.window, INK, rect, border_radius=16)
        pg.draw.rect(self.window, "#69498a", rect, 2, border_radius=16)

    def buttons(self, labels: list[str], selected: int) -> None:
        """Highlight the mouse or keyboard selection."""
        for index, label in enumerate(labels):
            rect = self.button_rect(index, len(labels))
            active = selected == index
            fill = "#482151" if active else "#1e132e"
            color = AMBER if active else CREAM
            pg.draw.rect(self.window, fill, rect, border_radius=12)
            pg.draw.rect(self.window, AMBER if active else "#8759aa",
                         rect, 2, border_radius=12)
            self.text(label, *rect.center, 36, color)
            if active:
                for x in (rect.left + 24, rect.right - 24):
                    pg.draw.circle(self.window, AMBER, (x, rect.centery), 4)

    def button_rect(self, index: int, count: int) -> pg.Rect:
        """Share the exact button bounds with mouse handling."""
        top = {5: 252, 2: 354, 1: 594}[count]
        return pg.Rect(self.cx - 174, top + index * 74, 348, 58)

    def menu(self, cheats: bool) -> None:
        """Leave the cemetery visible around the title."""
        self.window.blit(self.background, (0, 0))
        self.text("PACMAN", self.cx + 4, 151, 110, INK)
        self.text("PACMAN", self.cx, 146, 110, AMBER)
        if cheats:
            self.text("Cheat Mode   /   Invincible with unlimited time",
                      self.cx, 645, 24)

    def page(self, heading: str) -> None:
        """Prepare the common frame for secondary screens."""
        self.window.blit(self.background, (0, 0))
        self.panel(pg.Rect(self.cx - 360, 48, 720, 624))
        self.text(heading, self.cx, 124, 68, AMBER)

    def instructions(self) -> None:
        """Describe the controls available through the monitor."""
        self.page("Instructions")
        lines = [
            "Use the arrows or WASD to turn at the next opening.",
            "Collect every dot before time runs out on each level.",
            "Avoid ghosts. Contact costs a life.",
            "Large corner dots let you eat glowing ghosts for 10 seconds.",
            "P or Escape pauses and resumes the game.",
            "Start in Cheat Mode for immunity and unlimited time.",
            "In Cheat Mode, G freezes ghosts and X boosts speed.",
            "N skips a level. L adds a life.",
        ]
        for index, line in enumerate(lines):
            self.text(line, self.cx, 213 + index * 45, 30,
                      LILAC if index in (0, 5) else CREAM)

    def scores(self, entries: list[dict[str, Any]]) -> None:
        """Show up to ten ranked scores."""
        self.page("Highscores")
        for x, title in zip((440, 640, 840), ("RANK", "PLAYER", "SCORE")):
            self.text(title, x, 203, 24, LILAC)
        if not entries:
            self.text("No scores yet", self.cx, 365, 36)
        for rank, entry in enumerate(entries, 1):
            y = 207 + rank * 34
            self.text(str(rank), 440, y, 30, AMBER)
            self.text(entry["name"], 640, y)
            self.text(str(entry["score"]), 840, y)

    def result(self, won: bool, score: int, name: str, error: str) -> None:
        """Draw a shared name field for both outcomes."""
        self.page("Victory" if won else "Game Over")
        message = "Congratulations! You won! " if won else "Run ended"
        self.text(message, self.cx, 222, 36)
        self.text(f"Final score   {score}", self.cx, 288, 48, AMBER)
        self.text("YOUR NAME", self.cx, 368, 24, LILAC)
        field = pg.Rect(self.cx - 175, 397, 350, 62)
        pg.draw.rect(self.window, LILAC, field, 2, border_radius=8)
        self.text(name + "|", *field.center, 36)
        self.text("Up to 10 letters, digits or spaces", self.cx, 488, 24)
        self.text(error or "Press Enter to submit", self.cx, 542, 30, AMBER)

    def pause(self) -> None:
        """Overlay the frozen game."""
        self.window.blit(self.shade, (0, 0))
        self.panel(pg.Rect(self.cx - 224, 210, 448, 320))
        self.text("Paused", self.cx, 285, 68, AMBER)

    def prepare_board(self, maze: list[list[int]]) -> None:
        """Fit square cells into the play area and cache the walls."""
        rows, columns = len(maze), len(maze[0])
        size = min(self.area.width // columns, self.area.height // rows)
        if size != self.cell:
            self.cell = size
            for name, sprite in self.originals.items():
                bounds = sprite.get_rect().fit(pg.Rect(0, 0, size, size))
                right = pg.transform.smoothscale(sprite, bounds.size)
                # Orange and purple ghosts face left in the original art.
                if name.startswith(("orange", "purple")):
                    right = pg.transform.flip(right, True, False)
                self.sprites[name, Direction.RIGHT] = right
                self.sprites[name, Direction.LEFT] = pg.transform.flip(
                    right, True, False)
                self.sprites[name, Direction.UP] = pg.transform.rotate(
                    right, 90)
                self.sprites[name, Direction.DOWN] = pg.transform.rotate(
                    right, -90)
        self.ghost_moves.clear()
        self.maze = maze
        self.board = pg.Surface((columns * size + 1, rows * size + 1))
        self.board.fill("#0b0816")
        self.bounds = self.board.get_rect(center=self.area.center)
        for y, row in enumerate(maze):
            for x, walls in enumerate(row):
                tile = pg.Rect(x * size, y * size, size, size)
                if walls == 15:
                    pg.draw.rect(self.board, "#412359", tile)
                    continue
                edges = [(1, tile.topleft, tile.topright),
                         (2, tile.topright, tile.bottomright),
                         (4, tile.bottomleft, tile.bottomright),
                         (8, tile.topleft, tile.bottomleft)]
                for bit, start, end in edges:
                    if walls & bit:
                        pg.draw.line(self.board, "#9968d6", start, end,
                                     max(1, size // 12))

    def center(self, x: int, y: int) -> tuple[int, int]:
        """Translate a maze column and row into a screen center."""
        return (self.bounds.left + x * self.cell + self.cell // 2,
                self.bounds.top + y * self.cell + self.cell // 2)

    def ghost_direction(self, ghost: Ghost) -> Direction:
        """Remember the last one-cell step, ignoring pauses and teleports."""
        x, y = ghost.coordinates.x, ghost.coordinates.y
        previous = self.ghost_moves.get(ghost.name)
        direction = Direction.RIGHT
        if previous is not None:
            old_x, old_y, direction = previous
            dx, dy = x - old_x, y - old_y
            if abs(dx) + abs(dy) == 1:
                direction = Direction((dx, dy))
        self.ghost_moves[ghost.name] = (x, y, direction)
        return direction

    def sprite(self, name: str, x: int, y: int, direction: Direction) -> None:
        """Place the artwork at the center of a cell."""
        image = self.sprites[name, direction]
        self.window.blit(image, image.get_rect(center=self.center(x, y)))

    def game(self, engine: GameEngine, now: float, seconds: int,
             cheats: bool, fast: bool) -> None:
        """Draw the cached board, live pieces and status panel."""
        session = engine.game_session
        if self.maze is not session.maze:
            self.prepare_board(session.maze)
        self.window.blit(self.background, (0, 0))
        self.window.blit(self.shade, (0, 0))
        self.window.blit(self.board, self.bounds)
        for y, row in enumerate(session.pacgums):
            for x, dot in enumerate(row):
                if dot == 1:
                    pg.draw.circle(self.window, CREAM, self.center(x, y),
                                   max(1, self.cell // 12))
                elif dot == 2:
                    pg.draw.circle(self.window, AMBER, self.center(x, y),
                                   max(2, self.cell // 4))
        for ghost in session.ghosts:
            if now < ghost.respawn_until:
                continue
            name = COLORS[ghost.name] + "_ghost"
            if ghost.status == GhostStatus.EDIBLE:
                name += "_edible"
            self.sprite(name, ghost.coordinates.x, ghost.coordinates.y,
                        self.ghost_direction(ghost))
        player = session.player
        name = "pacman_open" if int(now * 8) % 2 else "pacman_closed"
        self.sprite(name, player.coordinates.x, player.coordinates.y,
                    player.direction)
        self.hud(engine, seconds, cheats, fast)

    def hud(self, engine: GameEngine, seconds: int, cheats: bool,
            fast: bool) -> None:
        """Keep the timer and evaluation shortcuts outside the maze."""
        state = engine.game_session.game_state
        side = pg.Rect(self.area.right + 16, 20, 248, self.area.height)
        self.panel(side)
        x = side.centerx
        minutes, remainder = divmod(seconds, 60)
        total = len(engine.game_configs.levels)
        timer = "Unlimited" if cheats else f"{minutes:02}:{remainder:02}"
        values = [("SCORE", str(state.score)), ("LIVES", str(state.lives)),
                  ("LEVEL", f"{state.level} / {total}"),
                  ("TIME", timer)]
        for index, (label, value) in enumerate(values):
            y = 60 + index * 91
            self.text(label, x, y, 24, LILAC)
            warning = label == "TIME" and not cheats and seconds <= 10
            self.text(value, x, y + 36, 48, "#ff657a" if warning else CREAM)
        if cheats:
            self.text("CHEAT MODE", x, 437, 30, AMBER)
            self.text("Invincible", x, 477, 24, AMBER)
            active = [engine.ghosts_frozen, fast, False, False]
            for index, line in enumerate(SHORTCUTS):
                self.text(line, x, 507 + index * 30, 24,
                          AMBER if active[index] else CREAM)
        self.text("P   Pause", x, 660, 24, LILAC)
