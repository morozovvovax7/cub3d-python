from dataclasses import dataclass
from math import floor, inf

from .scene import Player, Scene


@dataclass
class Hit:
    distance: float
    side: int
    facing: str
    wall_x: float


def camera_x(x: int, width: int) -> float:
    return 2 * x / width - 1


def ray_direction(player: Player, cam: float) -> tuple[float, float]:
    a, b = player.plane
    return player.dx + a * cam, player.dy + b * cam


def cast_ray(scene: Scene, player: Player, rx: float, ry: float) -> Hit:
    x, y = floor(player.x), floor(player.y)
    dx, dy = abs(1 / rx) if rx else inf, abs(1 / ry) if ry else inf
    sx, sy = (-1 if rx < 0 else 1), (-1 if ry < 0 else 1)
    a = (player.x - x if sx < 0 else x + 1 - player.x) * dx if rx else inf
    b = (player.y - y if sy < 0 else y + 1 - player.y) * dy if ry else inf
    for _ in range(2 * (len(scene.grid) + len(scene.grid[0]))):
        if a < b:
            d = a
            a += dx
            x += sx
            side = 0
            face = "EA" if rx > 0 else "WE"
            h = player.y + d * ry
        else:
            d = b
            b += dy
            y += sy
            side = 1
            face = "SO" if ry > 0 else "NO"
            h = player.x + d * rx
        if scene.blocking(x, y):
            if (
                0 <= y < len(scene.grid)
                and 0 <= x < len(scene.grid[0])
                and scene.grid[y][x] == "D"
            ):
                face = "DO"
            return Hit(d, side, face, h - floor(h))
    raise ValueError("Луч вышел за пределы карты")
