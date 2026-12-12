from __future__ import annotations

from dataclasses import dataclass
from math import ceil, cos, hypot, radians, sin, tan
from pathlib import Path


@dataclass
class Player:
    x: float
    y: float
    dx: float
    dy: float

    @property
    def plane(self) -> tuple[float, float]:
        k = tan(radians(33))
        return -self.dy * k, self.dx * k

    def rotate(self, a: float) -> None:
        self.dx, self.dy = (
            self.dx * cos(a) - self.dy * sin(a),
            self.dx * sin(a) + self.dy * cos(a),
        )

    def move(self, scene: Scene, dx: float, dy: float) -> None:
        n = max(1, ceil(hypot(dx, dy) / 0.1))
        for _ in range(n):
            for a, b in [(dx / n, 0), (0, dy / n)]:
                x, y = self.x + a, self.y + b
                if all(
                    not scene.blocking(int(x + i), int(y + j))
                    for i in (-0.2, 0.2)
                    for j in (-0.2, 0.2)
                ):
                    self.x, self.y = x, y


@dataclass
class Scene:
    grid: list[list[str]]
    player: Player
    textures: dict[str, Path]
    floor: tuple[int, int, int]
    ceiling: tuple[int, int, int]

    def toggle_door(self) -> bool:
        p = self.player
        x, y = int(p.x + p.dx), int(p.y + p.dy)
        if not (0 <= y < len(self.grid) and 0 <= x < len(self.grid[y])):
            return False
        cell = self.grid[y][x]
        if cell not in ("D", "d"):
            return False
        if cell == "d" and abs(p.x - x - 0.5) < 0.7 and abs(p.y - y - 0.5) < 0.7:
            return False
        self.grid[y][x] = "d" if cell == "D" else "D"
        return True

    def blocking(self, x: int, y: int) -> bool:
        return (
            not (0 <= y < len(self.grid) and 0 <= x < len(self.grid[0]))
            or self.grid[y][x] in "1 D"
        )
