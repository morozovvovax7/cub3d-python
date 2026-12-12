import pytest

from cub3d.parser import SceneFormatError, parse_scene
from cub3d.raycast import camera_x, cast_ray


@pytest.mark.parametrize("x,w,expected", [(0, 10, -1), (5, 10, 0), (10, 10, 1)])
def test_camera(x, w, expected):
    assert camera_x(x, w) == expected


@pytest.mark.parametrize(
    "dx,dy,face", [(1, 0, "EA"), (-1, 0, "WE"), (0, 1, "SO"), (0, -1, "NO")]
)
def test_ray(dx, dy, face):
    s = parse_scene("maps/simple.cub")
    h = cast_ray(s, s.player, dx, dy)
    assert h.facing == face and h.distance > 0


@pytest.mark.parametrize("name", ["simple", "maze"])
def test_map(name):
    s = parse_scene("maps/" + name + ".cub")
    assert not s.blocking(int(s.player.x), int(s.player.y))


def test_collision():
    s = parse_scene("maps/simple.cub")
    s.player.move(s, -100, 0)
    assert s.player.x >= 1.2


@pytest.mark.parametrize(
    "old,new",
    [
        ("F 60,60,70", "F 999,0,0"),
        ("1000N00101", "1000000101"),
        ("1111111111", "0111111111"),
    ],
)
def test_bad(tmp_path, old, new):
    from pathlib import Path

    p = tmp_path / "bad.cub"
    p.write_text(Path("maps/simple.cub").read_text().replace(old, new))
    with pytest.raises(SceneFormatError):
        parse_scene(p)
