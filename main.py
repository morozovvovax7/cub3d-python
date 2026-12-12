import argparse
import sys
from time import perf_counter

from cub3d.app import Renderer, run
from cub3d.parser import CubError, parse_scene


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("scene")
    p.add_argument("--width", type=int, default=960)
    p.add_argument("--height", type=int, default=600)
    p.add_argument("--out")
    p.add_argument("--no-window", action="store_true")
    a = p.parse_args()
    if min(a.width, a.height) < 1:
        p.error("Размер должен быть положительным")
    try:
        s = parse_scene(a.scene)
        if a.out or a.no_window:
            r = Renderer(s)
            t = perf_counter()
            im = r.render(a.width, a.height)
            print(f"{perf_counter() - t:.4f} s", file=sys.stderr)
            if a.out:
                im.save(a.out)
        if not a.no_window:
            run(s, a.width, a.height)
    except (CubError, OSError, ValueError) as e:
        print("Error\n" + str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
