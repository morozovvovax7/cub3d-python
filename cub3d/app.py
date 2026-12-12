import tkinter as tk
from time import perf_counter

from PIL import Image, ImageDraw, ImageEnhance, ImageTk

from .raycast import camera_x, cast_ray, ray_direction
from .scene import Scene


class Renderer:
    def __init__(self, scene: Scene) -> None:
        self.scene = scene
        self.columns = {
            k: [im.crop((x, 0, x + 1, im.height)) for x in range(im.width)]
            for k, p in scene.textures.items()
            for im in [Image.open(p).convert("RGB")]
        }

    def render(
        self, w: int, h: int, shade: bool = False, minimap: bool = False
    ) -> Image.Image:
        s = self.scene
        p = s.player
        im = Image.new("RGB", (w, h), s.ceiling)
        draw = ImageDraw.Draw(im)
        draw.rectangle((0, h // 2, w, h), fill=s.floor)
        for x in range(w):
            hit = cast_ray(s, p, *ray_direction(p, camera_x(x, w)))
            cols = self.columns[hit.facing]
            tx = min(len(cols) - 1, int(hit.wall_x * len(cols)))
            if hit.facing in ("SO", "WE"):
                tx = len(cols) - 1 - tx
            height = max(1, int(h / max(hit.distance, 0.001)))
            top = (h - height) // 2
            lo = max(0, top)
            hi = min(h, top + height)
            col = cols[tx]
            strip = col.resize(
                (1, hi - lo),
                Image.Resampling.NEAREST,
                box=(
                    0,
                    (lo - top) * col.height / height,
                    1,
                    (hi - top) * col.height / height,
                ),
            )
            if shade:
                strip = ImageEnhance.Brightness(strip).enhance(
                    (0.85 if hit.side else 1) / (1 + 0.12 * hit.distance)
                )
            im.paste(strip, (x, lo))
        if minimap:
            k = min(8, 160 / max(len(s.grid), len(s.grid[0])))
            draw = ImageDraw.Draw(im)
            for y, row in enumerate(s.grid):
                for x, c in enumerate(row):
                    draw.rectangle(
                        (x * k, y * k, (x + 1) * k, (y + 1) * k),
                        fill="#555555" if c == "1" else "#dddddd",
                    )
            draw.ellipse(
                (p.x * k - 3, p.y * k - 3, p.x * k + 3, p.y * k + 3), fill="red"
            )
        return im


def run(scene: Scene, w: int, h: int) -> None:

    root = tk.Tk()
    label = tk.Label(root)
    label.pack()
    keys: set[str] = set()
    photo: ImageTk.PhotoImage | None = None

    def key(e: tk.Event[tk.Misc]) -> str:
        return {87: "w", 65: "a", 83: "s", 68: "d", 77: "m", 70: "f"}.get(
            e.keycode, e.keysym.lower()
        )

    r = Renderer(scene)
    last = perf_counter()
    shade = False
    mini = False

    def down(e: tk.Event[tk.Misc]) -> None:
        nonlocal shade, mini
        k = key(e)
        if k == "escape":
            root.destroy()
            return
        if k == "f" and k not in keys:
            shade = not shade
        if k == "m" and k not in keys:
            mini = not mini
        keys.add(k)

    root.bind("<KeyPress>", down)
    root.bind("<KeyRelease>", lambda e: keys.discard(key(e)))

    def frame() -> None:
        nonlocal last, photo
        now = perf_counter()
        dt = min(0.1, now - last)
        last = now
        p = scene.player
        p.rotate(2 * dt * (("right" in keys) - ("left" in keys)))
        a = ("w" in keys) - ("s" in keys)
        b = ("d" in keys) - ("a" in keys)
        p.move(scene, 2 * dt * (a * p.dx - b * p.dy), 2 * dt * (a * p.dy + b * p.dx))
        photo = ImageTk.PhotoImage(r.render(w, h, shade, mini))
        label.configure(image=photo)
        root.title(f"cub3D — {1 / max(dt, 0.0001):.1f} FPS")
        root.after(1, frame)

    frame()
    root.mainloop()
