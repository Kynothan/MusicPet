"""Generates built-in 32x32 multi-frame pixel-art spritesheets for MusicPet.

Each spritesheet contains 6 horizontal frames (192x32 RGBA):
  0: idle
  1: blink
  2: sleep
  3: groove_left
  4: groove_right
  5: hype (beat jump)
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image

FRAME_SIZE = 32
NUM_FRAMES = 6
FRAME_NAMES = ("idle", "blink", "sleep", "groove_left", "groove_right", "hype")


class PixelCanvas:
    """Small helper for crisp pixel-art drawing on an RGBA Image."""

    def __init__(self, width: int = FRAME_SIZE, height: int = FRAME_SIZE):
        self.width = width
        self.height = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px: Any = self.img.load()

    def dot(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            self.px[x, y] = color

    def rect(self, x: int, y: int, w: int, h: int, color: tuple[int, int, int, int]) -> None:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.dot(xx, yy, color)

    def rounded_box(self, x: int, y: int, w: int, h: int, color: tuple[int, int, int, int]) -> None:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                is_corner = (xx in (x, x + w - 1)) and (yy in (y, y + h - 1))
                if not is_corner:
                    self.dot(xx, yy, color)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        if rx <= 0 or ry <= 0:
            return
        for yy in range(max(0, int(cy - ry - 1)), min(self.height, int(cy + ry + 2))):
            for xx in range(max(0, int(cx - rx - 1)), min(self.width, int(cx + rx + 2))):
                nx = (xx + 0.5 - cx) / rx
                ny = (yy + 0.5 - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.dot(xx, yy, color)

    def outline(self, color: tuple[int, int, int, int] = (28, 22, 38, 255)) -> None:
        """Add a crisp 1px dark outline around non-transparent pixels."""
        src = self.img.copy()
        spx: Any = src.load()
        for y in range(self.height):
            for x in range(self.width):
                if spx[x, y][3] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.width and 0 <= ny < self.height and spx[nx, ny][3] > 0:
                            self.px[x, y] = color
                            break


def _draw_neko_frame(state: str) -> Image.Image:
    """Cute pixel cat wearing neon DJ headphones."""
    c = PixelCanvas()

    # Palette
    fur = (252, 245, 232, 255)
    fur_shade = (228, 214, 196, 255)
    belly = (255, 252, 246, 255)
    ear_pink = (255, 148, 168, 255)
    blush = (255, 152, 174, 255)
    eye = (34, 26, 46, 255)
    eye_hi = (255, 255, 255, 255)
    star = (255, 224, 96, 255)
    hp_band = (74, 82, 118, 255)
    hp_cup = (46, 52, 82, 255)
    hp_glow = (66, 235, 245, 255) if state not in ("groove_right", "hype") else (255, 92, 198, 255)
    if state == "hype":
        hp_glow = (255, 224, 92, 255)
    outline_col = (26, 20, 38, 255)

    # Offsets per animation state
    dx = 0
    dy = 0
    if state == "groove_left":
        dx, dy = -1, 1
    elif state == "groove_right":
        dx, dy = 1, 1
    elif state == "hype":
        dx, dy = 0, -2
    elif state == "sleep":
        dx, dy = 0, 2

    # Tail (behind body)
    tail_points = {
        "idle": [(23, 24), (24, 23), (25, 22), (25, 20), (24, 19)],
        "blink": [(23, 24), (24, 23), (25, 22), (25, 21), (24, 20)],
        "sleep": [(23, 27), (25, 27), (26, 26), (25, 25)],
        "groove_left": [(23, 24), (25, 23), (26, 21), (26, 19), (27, 18)],
        "groove_right": [(22, 25), (24, 25), (25, 24), (26, 23)],
        "hype": [(23, 22), (25, 20), (26, 18), (25, 16), (24, 15)],
    }[state]
    for tx, ty in tail_points:
        c.rect(tx + dx, ty + dy, 2, 2, fur_shade)
        c.dot(tx + dx, ty + dy, fur)

    # Body
    if state == "sleep":
        c.ellipse(16, 25, 8, 4.5, fur)
        c.ellipse(16, 26, 7.2, 3.2, fur_shade)
        c.ellipse(16, 25, 5, 2.5, belly)
    else:
        c.rounded_box(10 + dx, 19 + dy, 12, 9, fur)
        c.rect(10 + dx, 25 + dy, 12, 3, fur_shade)
        c.rounded_box(12 + dx, 21 + dy, 8, 6, belly)

        # Feet / legs
        if state == "hype":
            c.rect(11 + dx, 27 + dy, 3, 2, fur)
            c.rect(18 + dx, 27 + dy, 3, 2, fur)
        elif state == "groove_left":
            c.rect(10 + dx, 27 + dy, 3, 2, fur)
            c.rect(18 + dx, 26 + dy, 3, 2, fur_shade)
        elif state == "groove_right":
            c.rect(11 + dx, 26 + dy, 3, 2, fur_shade)
            c.rect(19 + dx, 27 + dy, 3, 2, fur)
        else:
            c.rect(11 + dx, 27 + dy, 3, 2, fur)
            c.rect(18 + dx, 27 + dy, 3, 2, fur)

        # Paws / Arms
        if state == "groove_left":
            c.rect(7 + dx, 17 + dy, 3, 4, fur)  # left paw up!
            c.rect(21 + dx, 22 + dy, 3, 3, fur_shade)
        elif state == "groove_right":
            c.rect(8 + dx, 22 + dy, 3, 3, fur_shade)
            c.rect(22 + dx, 17 + dy, 3, 4, fur)  # right paw up!
        elif state == "hype":
            c.rect(6 + dx, 15 + dy, 3, 5, fur)
            c.rect(23 + dx, 15 + dy, 3, 5, fur)
        else:
            c.rect(8 + dx, 21 + dy, 2, 4, fur)
            c.rect(22 + dx, 21 + dy, 2, 4, fur)

    # Head
    hy = dy + (3 if state == "sleep" else 0)
    c.rounded_box(8 + dx, 9 + hy, 16, 11, fur)
    c.rect(8 + dx, 18 + hy, 16, 2, fur_shade)

    # Cat ears (triangular pixel ears)
    for ex in (9 + dx, 19 + dx):
        c.rect(ex, 6 + hy, 4, 3, fur)
        c.rect(ex + 1, 5 + hy, 2, 1, fur)
        c.rect(ex + 1, 7 + hy, 2, 2, ear_pink)

    # Headphone band over head
    c.rect(9 + dx, 4 + hy, 14, 2, hp_band)
    c.rect(8 + dx, 5 + hy, 2, 6, hp_band)
    c.rect(22 + dx, 5 + hy, 2, 6, hp_band)

    # Headphone ear cups
    for cx in (6 + dx, 23 + dx):
        c.rounded_box(cx, 11 + hy, 3, 7, hp_cup)
        c.rect(cx + 1, 12 + hy, 1, 5, hp_glow)

    # Forehead stripes (cute tabby detail)
    c.rect(15 + dx, 9 + hy, 2, 2, fur_shade)
    c.dot(13 + dx, 9 + hy, fur_shade)
    c.dot(18 + dx, 9 + hy, fur_shade)

    # Cheeks
    c.rect(10 + dx, 16 + hy, 2, 1, blush)
    c.rect(20 + dx, 16 + hy, 2, 1, blush)

    # Eyes & mouth by state
    if state == "idle":
        c.rect(11 + dx, 13 + hy, 2, 3, eye)
        c.rect(19 + dx, 13 + hy, 2, 3, eye)
        c.dot(11 + dx, 13 + hy, eye_hi)
        c.dot(19 + dx, 13 + hy, eye_hi)
        # Cute :3 mouth
        c.dot(14 + dx, 16 + hy, eye)
        c.dot(15 + dx, 17 + hy, eye)
        c.dot(16 + dx, 16 + hy, eye)
        c.dot(17 + dx, 17 + hy, eye)
    elif state == "blink":
        c.rect(11 + dx, 15 + hy, 3, 1, eye)
        c.rect(18 + dx, 15 + hy, 3, 1, eye)
        c.dot(15 + dx, 17 + hy, eye)
        c.dot(16 + dx, 17 + hy, eye)
    elif state == "sleep":
        c.rect(11 + dx, 15 + hy, 3, 1, eye)
        c.dot(12 + dx, 16 + hy, eye)
        c.rect(18 + dx, 15 + hy, 3, 1, eye)
        c.dot(19 + dx, 16 + hy, eye)
        c.dot(15 + dx, 17 + hy, ear_pink)
    elif state in ("groove_left", "groove_right"):
        # Happy ^ ^ eyes
        c.dot(11 + dx, 15 + hy, eye)
        c.dot(12 + dx, 14 + hy, eye)
        c.dot(13 + dx, 15 + hy, eye)
        c.dot(18 + dx, 15 + hy, eye)
        c.dot(19 + dx, 14 + hy, eye)
        c.dot(20 + dx, 15 + hy, eye)
        # Open happy mouth
        c.rect(15 + dx, 16 + hy, 2, 2, ear_pink)
        c.dot(14 + dx, 16 + hy, eye)
        c.dot(17 + dx, 16 + hy, eye)
    elif state == "hype":
        # Sparkling starry eyes!
        c.rect(11 + dx, 13 + hy, 3, 3, eye)
        c.rect(18 + dx, 13 + hy, 3, 3, eye)
        c.dot(12 + dx, 14 + hy, star)
        c.dot(19 + dx, 14 + hy, star)
        c.dot(11 + dx, 13 + hy, eye_hi)
        c.dot(18 + dx, 13 + hy, eye_hi)
        # Big excited grin
        c.rect(14 + dx, 16 + hy, 4, 2, ear_pink)
        c.dot(14 + dx, 16 + hy, eye)
        c.dot(17 + dx, 16 + hy, eye)

    c.outline(outline_col)
    return c.img


def _draw_robo_frame(state: str) -> Image.Image:
    """Retro CRT Boombox Robot with glowing LED equalizer face."""
    c = PixelCanvas()

    shell = (118, 214, 206, 255)
    shell_hi = (168, 240, 232, 255)
    shell_shade = (76, 156, 160, 255)
    metal = (96, 108, 132, 255)
    visor = (26, 28, 44, 255)
    led_cyan = (80, 248, 255, 255)
    led_pink = (255, 98, 186, 255)
    led_gold = (255, 224, 92, 255)
    led_green = (102, 255, 162, 255)
    outline_col = (20, 22, 34, 255)

    dx = -1 if state == "groove_left" else (1 if state == "groove_right" else 0)
    dy = 1 if state in ("groove_left", "groove_right") else (-2 if state == "hype" else (2 if state == "sleep" else 0))

    # Antenna
    ant_x = 15 + dx + (-1 if state == "groove_left" else (1 if state == "groove_right" else 0))
    c.rect(15 + dx, 5 + dy, 2, 4, metal)
    orb_col = (
        led_gold
        if state == "hype"
        else (led_pink if state == "groove_right" else (metal if state == "sleep" else led_cyan))
    )
    c.rect(ant_x, 3 + dy, 3, 3, orb_col)
    if state != "sleep":
        c.dot(ant_x, 3 + dy, (255, 255, 255, 255))

    # Head (retro CRT box)
    c.rounded_box(7 + dx, 8 + dy, 18, 12, shell)
    c.rect(8 + dx, 8 + dy, 16, 2, shell_hi)
    c.rect(8 + dx, 18 + dy, 16, 2, shell_shade)

    # Ear bolts / mini speakers
    c.rect(5 + dx, 12 + dy, 2, 5, metal)
    c.rect(25 + dx, 12 + dy, 2, 5, metal)

    # Screen / Visor
    c.rounded_box(9 + dx, 10 + dy, 14, 8, visor)

    # Visor LED expression
    if state == "idle":
        c.rect(11 + dx, 12 + dy, 3, 3, led_cyan)
        c.rect(18 + dx, 12 + dy, 3, 3, led_cyan)
        c.rect(14 + dx, 16 + dy, 4, 1, led_green)
    elif state == "blink":
        c.rect(11 + dx, 14 + dy, 3, 1, led_cyan)
        c.rect(18 + dx, 14 + dy, 3, 1, led_cyan)
        c.rect(14 + dx, 16 + dy, 4, 1, led_green)
    elif state == "sleep":
        c.rect(11 + dx, 14 + dy, 3, 1, (82, 102, 126, 255))
        c.rect(18 + dx, 14 + dy, 3, 1, (82, 102, 126, 255))
    elif state == "groove_left":
        # Mini equalizer bars + happy eyes
        c.dot(11 + dx, 13 + dy, led_cyan)
        c.dot(12 + dx, 12 + dy, led_cyan)
        c.dot(13 + dx, 13 + dy, led_cyan)
        c.dot(18 + dx, 13 + dy, led_cyan)
        c.dot(19 + dx, 12 + dy, led_cyan)
        c.dot(20 + dx, 13 + dy, led_cyan)
        heights = (3, 1, 2, 3, 1)
        for i, h in enumerate(heights):
            c.rect(11 + dx + i * 2, 17 + dy - h, 1, h, led_green if h < 3 else led_pink)
    elif state == "groove_right":
        c.dot(11 + dx, 13 + dy, led_pink)
        c.dot(12 + dx, 12 + dy, led_pink)
        c.dot(13 + dx, 13 + dy, led_pink)
        c.dot(18 + dx, 13 + dy, led_pink)
        c.dot(19 + dx, 12 + dy, led_pink)
        c.dot(20 + dx, 13 + dy, led_pink)
        heights = (1, 3, 2, 1, 3)
        for i, h in enumerate(heights):
            c.rect(11 + dx + i * 2, 17 + dy - h, 1, h, led_cyan if h < 3 else led_gold)
    elif state == "hype":
        # Full neon rainbow equalizer across visor!
        cols = (led_cyan, led_green, led_gold, led_pink, led_cyan, led_green)
        hype_heights = (5, 3, 6, 4, 6, 5)
        for i, (col, h) in enumerate(zip(cols, hype_heights, strict=True)):
            c.rect(10 + dx + i * 2, 17 + dy - h, 1, h, col)

    # Torso (boombox speaker chest)
    c.rounded_box(10 + dx, 20 + dy, 12, 7, shell_shade)
    c.rect(11 + dx, 21 + dy, 10, 5, shell)
    c.rect(13 + dx, 22 + dy, 6, 3, visor)
    c.dot(14 + dx, 23 + dy, led_pink if state in ("groove_right", "hype") else led_cyan)
    c.dot(17 + dx, 23 + dy, led_gold if state == "hype" else led_green)

    # Arms
    if state == "groove_left":
        c.rect(6 + dx, 17 + dy, 4, 3, metal)
        c.rect(22 + dx, 22 + dy, 3, 4, metal)
    elif state == "groove_right":
        c.rect(7 + dx, 22 + dy, 3, 4, metal)
        c.rect(22 + dx, 17 + dy, 4, 3, metal)
    elif state == "hype":
        c.rect(5 + dx, 15 + dy, 3, 5, metal)
        c.rect(24 + dx, 15 + dy, 3, 5, metal)
    else:
        c.rect(7 + dx, 21 + dy, 3, 4, metal)
        c.rect(22 + dx, 21 + dy, 3, 4, metal)

    # Feet
    if state == "sleep":
        c.rect(11 + dx, 27 + dy, 4, 2, metal)
        c.rect(17 + dx, 27 + dy, 4, 2, metal)
    elif state == "groove_left":
        c.rect(10 + dx, 27 + dy, 4, 2, metal)
        c.rect(18 + dx, 26 + dy, 4, 2, metal)
    elif state == "groove_right":
        c.rect(10 + dx, 26 + dy, 4, 2, metal)
        c.rect(18 + dx, 27 + dy, 4, 2, metal)
    else:
        c.rect(11 + dx, 27 + dy, 4, 2, metal)
        c.rect(17 + dx, 27 + dy, 4, 2, metal)

    c.outline(outline_col)
    return c.img


def _draw_slime_frame(state: str) -> Image.Image:
    """Expressive bouncy neon-violet/teal jelly slime wearing pixel shades."""
    c = PixelCanvas()

    body = (118, 98, 255, 255)
    body_hi = (164, 152, 255, 255)
    body_top = (212, 210, 255, 255)
    body_shade = (76, 56, 198, 255)
    shades = (24, 22, 36, 255)
    shades_glint = (96, 246, 255, 255)
    cheek = (255, 132, 196, 255)
    mouth = (255, 232, 128, 255)
    outline_col = (26, 18, 52, 255)

    # Slime blob shape morphs dramatically with state!
    if state == "sleep":
        cx, cy, rx, ry = 16, 25.5, 11.0, 4.2
    elif state == "groove_left":
        cx, cy, rx, ry = 15, 22.5, 10.5, 6.8
    elif state == "groove_right":
        cx, cy, rx, ry = 17, 22.5, 10.5, 6.8
    elif state == "hype":
        cx, cy, rx, ry = 16, 17.5, 7.8, 10.5
    else:
        cx, cy, rx, ry = 16, 21.5, 9.5, 7.8

    c.ellipse(cx, cy, rx, ry, body)
    # Flat jelly bottom except when jumping
    if state != "hype":
        bottom_y = int(cy + ry - 1)
        c.rect(int(cx - rx + 2), bottom_y - 2, int(rx * 2 - 3), 3, body_shade)
    else:
        c.ellipse(cx, cy + 4, rx * 0.85, ry * 0.55, body_shade)

    # Translucent glossy highlights
    c.ellipse(cx - rx * 0.35, cy - ry * 0.35, max(2.0, rx * 0.35), max(1.5, ry * 0.28), body_hi)
    c.rect(int(cx - rx * 0.45), int(cy - ry * 0.55), 3, 2, body_top)

    # Tiny jelly bounce droplets on hype
    if state == "hype":
        c.rect(6, 12, 2, 2, body_hi)
        c.rect(24, 11, 2, 2, body_hi)
        c.rect(25, 17, 1, 2, body_top)

    # Face position
    fx = int(cx)
    fy = int(cy - ry * 0.1)

    if state == "sleep":
        # Sleeping eyes without shades
        c.rect(fx - 5, fy, 3, 1, shades)
        c.rect(fx + 2, fy, 3, 1, shades)
        c.dot(fx, fy + 1, cheek)
    elif state == "blink":
        # Shades slightly lowered, cute grin
        c.rect(fx - 6, fy - 1, 5, 3, shades)
        c.rect(fx + 1, fy - 1, 5, 3, shades)
        c.rect(fx - 1, fy, 2, 1, shades)
        c.dot(fx - 5, fy, shades_glint)
        c.dot(fx + 2, fy, shades_glint)
        c.rect(fx - 1, fy + 3, 3, 1, shades)
    elif state == "hype":
        # Shades bouncing up above eyes with huge hype smile!
        c.rect(fx - 6, fy - 5, 5, 3, shades)
        c.rect(fx + 1, fy - 5, 5, 3, shades)
        c.rect(fx - 1, fy - 4, 2, 1, shades)
        c.rect(fx - 5, fy - 4, 2, 1, shades_glint)
        c.rect(fx + 2, fy - 4, 2, 1, shades_glint)
        # Wide starry eyes underneath
        c.rect(fx - 4, fy - 1, 2, 2, shades)
        c.rect(fx + 2, fy - 1, 2, 2, shades)
        c.dot(fx - 4, fy - 1, mouth)
        c.dot(fx + 2, fy - 1, mouth)
        # Big happy mouth
        c.rect(fx - 2, fy + 2, 5, 2, mouth)
    else:
        # Cool pixel sunglasses!
        tilt = -1 if state == "groove_left" else (1 if state == "groove_right" else 0)
        c.rect(fx - 6, fy - 2 + tilt, 5, 3, shades)
        c.rect(fx + 1, fy - 2 - tilt, 5, 3, shades)
        c.rect(fx - 1, fy - 1, 2, 1, shades)
        c.rect(fx - 5, fy - 1 + tilt, 2, 1, shades_glint)
        c.rect(fx + 2, fy - 1 - tilt, 2, 1, shades_glint)
        # Blush & grin
        c.rect(fx - 7, fy + 2, 2, 1, cheek)
        c.rect(fx + 5, fy + 2, 2, 1, cheek)
        if state in ("groove_left", "groove_right"):
            c.rect(fx - 2, fy + 2, 4, 2, mouth)
        else:
            c.rect(fx - 1, fy + 2, 3, 1, shades)

    c.outline(outline_col)
    return c.img


CHARACTER_BUILDERS = {
    "neko_beats": ("Neko Beats", _draw_neko_frame),
    "robo_dj": ("Robo-DJ", _draw_robo_frame),
    "slime_groove": ("Slime Groove", _draw_slime_frame),
}

from .mascots_pack import EXTRA_MASCOT_BUILDERS  # noqa: E402

CHARACTER_BUILDERS.update(EXTRA_MASCOT_BUILDERS)


def generate_all_sprites(output_dir: Path, force: bool = False) -> dict[str, Path]:
    """Generate PNG spritesheets in output_dir if they do not exist."""
    generated: dict[str, Path] = {}
    dir_created = output_dir.exists()

    for key, (_label, builder) in CHARACTER_BUILDERS.items():
        path = output_dir / f"{key}.png"
        if force or not path.exists():
            if not dir_created:
                output_dir.mkdir(parents=True, exist_ok=True)
                dir_created = True
            sheet = Image.new("RGBA", (FRAME_SIZE * NUM_FRAMES, FRAME_SIZE), (0, 0, 0, 0))
            for idx, state in enumerate(FRAME_NAMES):
                frame = builder(state)
                sheet.paste(frame, (idx * FRAME_SIZE, 0))
            sheet.save(path, format="PNG")
        generated[key] = path

    return generated


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets" / "sprites"
    paths = generate_all_sprites(out, force=True)
    for k, p in paths.items():
        print(f"Generated {k}: {p}")
