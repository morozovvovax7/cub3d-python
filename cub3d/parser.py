from pathlib import Path

from .scene import Player, Scene


class CubError(Exception):
    pass


class SceneFormatError(CubError):
    pass


def parse_scene(path: str | Path) -> Scene:
    path = Path(path)
    if path.suffix != ".cub":
        raise SceneFormatError("Ожидается .cub")
    fields: dict[str, str] = {}
    rows: list[str] = []
    required = {"NO", "SO", "WE", "EA", "F", "C"}
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if rows:
            rows.append(line)
            continue
        if not line.strip():
            continue
        parts = line.split(maxsplit=1)
        if parts[0] in required | {"DO", "SP"}:
            if len(parts) != 2 or parts[0] in fields:
                raise SceneFormatError(f"строка {i}: повтор или нет значения")
            fields[parts[0]] = parts[1]
        elif required <= fields.keys():
            rows.append(line)
        else:
            raise SceneFormatError(f"строка {i}: неверный элемент")
    if not required <= fields.keys() or not rows:
        raise SceneFormatError("Нет обязательных элементов или карты")
    while rows and not rows[-1].strip():
        rows.pop()
    if not rows:
        raise SceneFormatError("Пустая карта")

    def color(k: str) -> tuple[int, int, int]:
        try:
            c = tuple(map(int, fields[k].split(",")))
            if len(c) != 3 or not all(0 <= v <= 255 for v in c):
                raise ValueError()
            return c[0], c[1], c[2]
        except ValueError:
            raise SceneFormatError("Неверный цвет " + k) from None

    textures = {}
    for k, v in fields.items():
        if k in {"F", "C"}:
            continue
        p = Path(v)
        if not p.is_file():
            p = path.parent / p
        if not p.is_file() or p.suffix.lower() != ".png":
            raise SceneFormatError("Нет PNG: " + v)
        textures[k] = p
    grid = [list(r.ljust(max(map(len, rows)))) for r in rows]
    players = []
    dirs = {"N": (0, -1), "S": (0, 1), "E": (1, 0), "W": (-1, 0)}
    for y, row in enumerate(grid):
        if not rows[y].strip():
            raise SceneFormatError("Пустая строка карты")
        for x, c in enumerate(row):
            if (
                c not in "01 NSEWDX"
                or (c == "D" and "DO" not in textures)
                or (c == "X" and "SP" not in textures)
            ):
                raise SceneFormatError(
                    f"строка карты {y + 1}, колонка {x + 1}: неверный символ"
                )
            if c in dirs:
                players.append(Player(x + 0.5, y + 0.5, *dirs[c]))
                row[x] = "0"
            if c not in "1 " and any(
                not (0 <= y + j < len(grid) and 0 <= x + i < len(row))
                or grid[y + j][x + i] == " "
                for i in (-1, 0, 1)
                for j in (-1, 0, 1)
            ):
                raise SceneFormatError("Карта не замкнута")
    if len(players) != 1:
        raise SceneFormatError("Нужен ровно один игрок")
    return Scene(grid, players[0], textures, color("F"), color("C"))
