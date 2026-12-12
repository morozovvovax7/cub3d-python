from cub3d.app import Renderer
from cub3d.parser import parse_scene


def test_door() -> None:
    scene = parse_scene("maps/bonus.cub")
    assert scene.blocking(3, 6)
    assert scene.toggle_door()
    assert not scene.blocking(3, 6)
    assert scene.toggle_door()
    assert scene.blocking(3, 6)


def test_sprite_occlusion() -> None:
    scene = parse_scene("maps/bonus.cub")
    renderer = Renderer(scene)
    closed = renderer.render(160, 100)
    assert scene.toggle_door()
    opened = renderer.render(160, 100)
    scene.grid[6][4] = "0"
    without = renderer.render(160, 100)
    assert opened.tobytes() != without.tobytes()
    assert closed.tobytes() != opened.tobytes()
