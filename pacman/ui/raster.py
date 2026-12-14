"""Build shapes and oriented images using pixel buffers and image copies."""

from functools import lru_cache
from math import isqrt

import pygame as pg

from pacman.models.game_types import Direction

Point = tuple[int, int]


def sample(
    source: pg.Surface, size: Point, mirror: bool = False
) -> pg.Surface:
    """Sample source pixel centers into a new image of the requested size."""
    w, h = size
    sw, sh = source.get_size()
    result = pg.Surface(size, pg.SRCALPHA)
    columns = [(2 * x + 1) * sw // (2 * w) for x in range(w)]
    if mirror:
        columns.reverse()
    for y in range(h):
        row = (2 * y + 1) * sh // (2 * h)
        for x, column in enumerate(columns):
            result.set_at((x, y), source.get_at((column, row)))
    return result


def orientations(right: pg.Surface) -> dict[Direction, pg.Surface]:
    """Map each right-facing pixel into the other three orientations."""
    w, h = right.get_size()
    left = pg.Surface((w, h), pg.SRCALPHA)
    up = pg.Surface((h, w), pg.SRCALPHA)
    down = pg.Surface((h, w), pg.SRCALPHA)
    for y in range(h):
        for x in range(w):
            pixel = right.get_at((x, y))
            left.set_at((w - 1 - x, y), pixel)
            up.set_at((y, w - 1 - x), pixel)
            down.set_at((h - 1 - y, x), pixel)
    return {
        Direction.RIGHT: right,
        Direction.LEFT: left,
        Direction.UP: up,
        Direction.DOWN: down,
    }


@lru_cache(maxsize=64)
def shape(size: Point, color: str, radius: int, border: int) -> pg.Surface:
    """Rasterize a rounded box, leaving the interior clear for outlines."""
    w, h = size
    image = pg.Surface(size, pg.SRCALPHA)
    layers = [(0, color)]
    if border:
        layers.append((border, "#00000000"))
    for inset, ink in layers:
        r = max(0, radius - inset)
        for y in range(inset, h - inset):
            dy = max(0, r + inset - min(y, h - 1 - y))
            dx = inset + r - isqrt(r * r - dy * dy)
            image.fill(ink, (dx, y, w - 2 * dx, 1))
    return image


def rect(
    target: pg.Surface,
    color: str,
    bounds: pg.Rect,
    border: int = 0,
    border_radius: int = 0,
) -> None:
    """Copy a cached rounded panel or fill a square tile."""
    if border_radius:
        target.blit(
            shape(bounds.size, color, border_radius, border), bounds
        )
    else:
        target.fill(color, bounds)


def circle(
    target: pg.Surface, color: str, center: Point, radius: int
) -> None:
    """Place a cached disc at the given pixel center."""
    diameter = radius * 2 + 1
    image = shape((diameter, diameter), color, radius, 0)
    target.blit(image, (center[0] - radius, center[1] - radius))


def line(
    target: pg.Surface, color: str, start: Point, end: Point, width: int
) -> None:
    """Fill a horizontal or vertical wall between ordered endpoints."""
    x, y = start
    dx, dy = end[0] - x, end[1] - y
    target.fill(
        color,
        (
            x - (0 if dx else width // 2),
            y - (0 if dy else width // 2),
            dx + 1 if dx else width,
            dy + 1 if dy else width,
        ),
    )
