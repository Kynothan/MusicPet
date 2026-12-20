"""20 additional 32x32 6-frame pixel-art mascots for MusicPet.

Each builder returns a 32x32 RGBA PIL Image for states:
  idle, blink, sleep, groove_left, groove_right, hype
"""

from __future__ import annotations

from typing import Callable, Dict, Tuple

from PIL import Image

from .sprite_generator import PixelCanvas

DARK = (26, 20, 38, 255)
WHITE = (255, 255, 255, 255)
STAR_GOLD = (255, 224, 92, 255)


def _state_offsets(state: str) -> Tuple[int, int]:
    if state == "groove_left":
        return -1, 1
    if state == "groove_right":
        return 1, 1
    if state == "hype":
        return 0, -2
    if state == "sleep":
        return 0, 2
    return 0, 0


def _draw_standard_eyes(
    c: PixelCanvas,
    lx: int,
    rx: int,
    y: int,
    state: str,
    eye: Tuple[int, int, int, int] = (32, 24, 44, 255),
    hi: Tuple[int, int, int, int] = WHITE,
    star: Tuple[int, int, int, int] = STAR_GOLD,
) -> None:
    if state == "idle":
        c.rect(lx, y, 2, 3, eye)
        c.rect(rx, y, 2, 3, eye)
        c.dot(lx, y, hi)
        c.dot(rx, y, hi)
    elif state == "blink":
        c.rect(lx, y + 1, 3, 1, eye)
        c.rect(rx - 1, y + 1, 3, 1, eye)
    elif state == "sleep":
        c.rect(lx, y + 1, 3, 1, eye)
        c.dot(lx + 1, y + 2, eye)
        c.rect(rx - 1, y + 1, 3, 1, eye)
        c.dot(rx, y + 2, eye)
    elif state in ("groove_left", "groove_right"):
        c.dot(lx, y + 1, eye)
        c.dot(lx + 1, y, eye)
        c.dot(lx + 2, y + 1, eye)
        c.dot(rx - 1, y + 1, eye)
        c.dot(rx, y, eye)
        c.dot(rx + 1, y + 1, eye)
    elif state == "hype":
        c.rect(lx, y, 3, 3, eye)
        c.rect(rx - 1, y, 3, 3, eye)
        c.dot(lx + 1, y + 1, star)
        c.dot(rx, y + 1, star)
        c.dot(lx, y, hi)
        c.dot(rx - 1, y, hi)


# 1. Kero Bass (Chubby Green Frog)
def draw_frog_bass(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    green = (102, 214, 114, 255)
    green_hi = (152, 240, 150, 255)
    green_sh = (66, 162, 82, 255)
    belly = (232, 248, 198, 255)
    cheek = (255, 134, 166, 255)
    mouth = (242, 92, 128, 255)

    # Frog eye bumps on top
    c.ellipse(11 + dx, 11 + dy, 3.6, 3.6, green)
    c.ellipse(21 + dx, 11 + dy, 3.6, 3.6, green)
    c.dot(10 + dx, 9 + dy, green_hi)
    c.dot(20 + dx, 9 + dy, green_hi)

    # Round frog body
    if state == "sleep":
        c.ellipse(16, 23, 10.5, 5.5, green)
        c.ellipse(16, 24.5, 7.5, 3.2, belly)
    else:
        c.ellipse(16 + dx, 20 + dy, 9.5 if state != "hype" else 8.8, 7.8 if state != "hype" else 8.6, green)
        c.ellipse(16 + dx, 23 + dy, 8.8, 4.5, green_sh)
        c.ellipse(16 + dx, 22.5 + dy, 6.5, 4.2, belly)
        # Feet
        c.rect(8 + dx, 27 + dy, 5, 2, green_sh)
        c.rect(19 + dx, 27 + dy, 5, 2, green_sh)
        # Little arms
        if state == "groove_left":
            c.rect(5 + dx, 16 + dy, 3, 4, green)
            c.rect(24 + dx, 21 + dy, 3, 3, green_sh)
        elif state == "groove_right":
            c.rect(5 + dx, 21 + dy, 3, 3, green_sh)
            c.rect(24 + dx, 16 + dy, 3, 4, green)
        elif state == "hype":
            c.rect(4 + dx, 13 + dy, 3, 5, green)
            c.rect(25 + dx, 13 + dy, 3, 5, green)

    # Eyes
    ey = 10 + dy + (4 if state == "sleep" else 0)
    _draw_standard_eyes(c, 10 + dx, 20 + dx, ey, state)

    # Rosy puffed cheeks + wide frog mouth
    c.rect(8 + dx, 16 + dy + (2 if state == "sleep" else 0), 3, 2, cheek)
    c.rect(21 + dx, 16 + dy + (2 if state == "sleep" else 0), 3, 2, cheek)
    if state == "hype":
        c.rounded_box(12 + dx, 16 + dy, 8, 4, mouth)
        c.rect(14 + dx, 18 + dy, 4, 2, (255, 166, 186, 255))
    elif state in ("groove_left", "groove_right"):
        c.rect(13 + dx, 16 + dy, 6, 2, mouth)
    else:
        c.rect(12 + dx, 17 + dy + (2 if state == "sleep" else 0), 8, 1, DARK)

    c.outline(DARK)
    return c.img


# 2. Boo Lo-Fi (Floating Studio Ghost)
def draw_ghost_lofi(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    body = (224, 240, 255, 255)
    shade = (168, 198, 242, 255)
    hi = WHITE
    cheek = (255, 142, 198, 255)
    hp = (118, 92, 232, 255)
    hp_glow = (92, 242, 255, 255) if state != "hype" else STAR_GOLD

    fy = dy - 1 if state != "sleep" else 2
    # Dome + floating skirt
    c.ellipse(16 + dx, 14 + fy, 8.2, 7.5, body)
    c.rect(8 + dx, 14 + fy, 16, 10, body)
    c.rect(8 + dx, 21 + fy, 16, 3, shade)
    # Wavy ghost tail lobes
    wave = 1 if state == "groove_right" else (-1 if state == "groove_left" else 0)
    for ix, lx in enumerate((9, 14, 19)):
        lobe_h = 3 if (ix + wave) % 2 == 0 else 2
        c.rect(lx + dx, 24 + fy, 4, lobe_h, shade)
    c.rect(10 + dx, 9 + fy, 4, 2, hi)

    # Studio headphones
    c.rect(9 + dx, 5 + fy, 14, 2, hp)
    c.rect(8 + dx, 6 + fy, 2, 6, hp)
    c.rect(22 + dx, 6 + fy, 2, 6, hp)
    c.rounded_box(6 + dx, 11 + fy, 3, 6, hp)
    c.rounded_box(23 + dx, 11 + fy, 3, 6, hp)
    c.rect(7 + dx, 12 + fy, 1, 4, hp_glow)
    c.rect(24 + dx, 12 + fy, 1, 4, hp_glow)

    # Little floaty arms
    if state == "hype":
        c.rect(5 + dx, 16 + fy, 3, 3, body)
        c.rect(24 + dx, 16 + fy, 3, 3, body)
    elif state == "groove_left":
        c.rect(5 + dx, 17 + fy, 3, 3, body)
    elif state == "groove_right":
        c.rect(24 + dx, 17 + fy, 3, 3, body)

    _draw_standard_eyes(c, 11 + dx, 19 + dx, 14 + fy, state)
    c.rect(9 + dx, 18 + fy, 2, 1, cheek)
    c.rect(21 + dx, 18 + fy, 2, 1, cheek)
    if state == "hype":
        c.rounded_box(14 + dx, 18 + fy, 4, 3, cheek)
    elif state in ("groove_left", "groove_right"):
        c.rect(15 + dx, 18 + fy, 2, 2, cheek)
    else:
        c.rect(15 + dx, 18 + fy, 2, 1, DARK)

    c.outline(DARK)
    return c.img


# 3. Shiba Funk (Happy Shiba Inu with Red Bandana)
def draw_shiba_funk(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    fur = (238, 162, 74, 255)
    fur_sh = (202, 122, 46, 255)
    cream = (255, 244, 224, 255)
    bandana = (236, 68, 86, 255)
    bandana_hi = (255, 118, 128, 255)
    tongue = (255, 126, 152, 255)

    # Curled tail
    c.ellipse(24 + dx, 21 + dy, 3.2, 3.2, fur)
    c.dot(24 + dx, 21 + dy, cream)

    # Body
    c.rounded_box(10 + dx, 19 + dy, 12, 9, fur)
    c.rounded_box(12 + dx, 21 + dy, 8, 6, cream)
    # Red funk bandana!
    c.rect(10 + dx, 19 + dy, 12, 2, bandana)
    c.rect(13 + dx, 21 + dy, 6, 2, bandana)
    c.rect(15 + dx, 23 + dy, 2, 1, bandana_hi)

    # Paws
    c.rect(11 + dx, 27 + dy, 3, 2, cream)
    c.rect(18 + dx, 27 + dy, 3, 2, cream)
    if state == "groove_left":
        c.rect(7 + dx, 17 + dy, 3, 4, fur)
        c.rect(7 + dx, 16 + dy, 3, 2, cream)
    elif state == "groove_right":
        c.rect(22 + dx, 17 + dy, 3, 4, fur)
        c.rect(22 + dx, 16 + dy, 3, 2, cream)
    elif state == "hype":
        c.rect(6 + dx, 15 + dy, 3, 5, fur)
        c.rect(23 + dx, 15 + dy, 3, 5, fur)

    # Head + white Shiba cheeks
    hy = dy + (2 if state == "sleep" else 0)
    c.rounded_box(8 + dx, 8 + hy, 16, 11, fur)
    c.ellipse(16 + dx, 16.5 + hy, 7.2, 3.4, cream)
    # Eyebrow dots (classic Shiba!)
    c.rect(11 + dx, 10 + hy, 2, 1, cream)
    c.rect(19 + dx, 10 + hy, 2, 1, cream)
    # Ears
    for ex in (8 + dx, 20 + dx):
        c.rect(ex, 5 + hy, 4, 3, fur)
        c.rect(ex + 1, 4 + hy, 2, 1, fur)
        c.rect(ex + 1, 6 + hy, 2, 2, fur_sh)

    _draw_standard_eyes(c, 11 + dx, 19 + dx, 12 + hy, state)
    # Nose & happy doggy mouth
    c.rect(15 + dx, 15 + hy, 2, 1, DARK)
    if state in ("groove_left", "groove_right", "hype"):
        c.rect(15 + dx, 16 + hy, 2, 3, tongue)
    else:
        c.dot(14 + dx, 16 + hy, DARK)
        c.dot(17 + dx, 16 + hy, DARK)

    c.outline(DARK)
    return c.img


# 4. Axo Pop (Kawaii Pink Axolotl)
def draw_axolotl_pop(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    pink = (255, 190, 214, 255)
    pink_sh = (238, 146, 184, 255)
    gill = (255, 86, 148, 255)
    gill_hi = (255, 138, 186, 255)
    belly = (255, 224, 236, 255)

    # Frilly external gills (3 on each side — wiggle on groove/hype!)
    g_lift = -1 if state == "hype" else (1 if state == "sleep" else 0)
    for row_i, gy in enumerate((10, 13, 16)):
        wiggle = (
            -1 if (state == "groove_left" and row_i == 0) else (1 if (state == "groove_right" and row_i == 2) else 0)
        )
        c.rect(4 + dx, gy + dy + g_lift + wiggle, 4, 2, gill)
        c.dot(4 + dx, gy + dy + g_lift + wiggle, gill_hi)
        c.rect(24 + dx, gy + dy + g_lift - wiggle, 4, 2, gill)
        c.dot(27 + dx, gy + dy + g_lift - wiggle, gill_hi)

    # Tail
    c.rect(22 + dx, 23 + dy, 5, 3, pink_sh)
    c.rect(24 + dx, 21 + dy, 3, 2, gill)

    # Body
    c.rounded_box(10 + dx, 19 + dy, 12, 8, pink)
    c.rounded_box(12 + dx, 21 + dy, 8, 5, belly)
    c.rect(11 + dx, 27 + dy, 3, 2, pink_sh)
    c.rect(18 + dx, 27 + dy, 3, 2, pink_sh)

    # Wide cute axolotl head
    c.rounded_box(8 + dx, 9 + dy, 16, 11, pink)
    c.rect(9 + dx, 18 + dy, 14, 2, pink_sh)

    _draw_standard_eyes(c, 10 + dx, 20 + dx, 13 + dy, state)
    # Wide signature axolotl smile
    if state == "hype":
        c.rounded_box(13 + dx, 16 + dy, 6, 3, gill)
    else:
        c.rect(13 + dx, 16 + dy, 6, 1, DARK)
        c.dot(12 + dx, 15 + dy, DARK)
        c.dot(19 + dx, 15 + dy, DARK)

    c.outline(DARK)
    return c.img


# 5. Pingo Chill (Chubby Penguin with Cyan Scarf)
def draw_penguin_chill(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    coat = (46, 56, 86, 255)
    coat_hi = (74, 88, 126, 255)
    belly = (246, 248, 255, 255)
    beak = (255, 178, 56, 255)
    scarf = (66, 224, 242, 255)
    scarf_sh = (42, 166, 204, 255)

    # Round body
    c.ellipse(16 + dx, 18 + dy, 9.0, 10.2, coat)
    c.ellipse(16 + dx, 13 + dy, 6.0, 3.0, coat_hi)
    c.ellipse(16 + dx, 21 + dy, 6.5, 6.8, belly)
    # Face white cheeks
    c.ellipse(12.5 + dx, 14 + dy, 3.2, 3.5, belly)
    c.ellipse(19.5 + dx, 14 + dy, 3.2, 3.5, belly)

    # Flapping flippers
    if state == "hype":
        c.rect(4 + dx, 14 + dy, 4, 4, coat)
        c.rect(24 + dx, 14 + dy, 4, 4, coat)
    elif state == "groove_left":
        c.rect(4 + dx, 15 + dy, 4, 4, coat)
        c.rect(24 + dx, 20 + dy, 3, 5, coat)
    elif state == "groove_right":
        c.rect(5 + dx, 20 + dy, 3, 5, coat)
        c.rect(24 + dx, 15 + dy, 4, 4, coat)
    else:
        c.rect(5 + dx, 18 + dy, 3, 6, coat)
        c.rect(24 + dx, 18 + dy, 3, 6, coat)

    # Cozy cyan scarf
    c.rect(9 + dx, 18 + dy, 14, 3, scarf)
    c.rect(19 + dx, 21 + dy, 3, 4, scarf_sh)

    # Orange webbed feet
    c.rect(10 + dx, 27 + dy, 4, 2, beak)
    c.rect(18 + dx, 27 + dy, 4, 2, beak)

    _draw_standard_eyes(c, 11 + dx, 19 + dx, 12 + dy, state)
    # Beak
    c.rect(14 + dx, 15 + dy, 4, 2, beak)
    if state == "hype":
        c.rect(15 + dx, 17 + dy, 2, 1, (238, 104, 72, 255))

    c.outline(DARK)
    return c.img


# 6. Pando Drum (Drumming Panda with Drumsticks)
def draw_panda_drum(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    white = (250, 250, 252, 255)
    shade = (220, 224, 234, 255)
    black = (44, 42, 56, 255)
    stick = (236, 186, 108, 255)
    tip = (255, 106, 162, 255)

    # Ears
    c.rect(8 + dx, 6 + dy, 4, 4, black)
    c.rect(20 + dx, 6 + dy, 4, 4, black)
    # Body
    c.rounded_box(10 + dx, 19 + dy, 12, 9, white)
    c.rect(10 + dx, 19 + dy, 12, 3, black)  # panda shoulder band
    c.rect(11 + dx, 27 + dy, 3, 2, black)
    c.rect(18 + dx, 27 + dy, 3, 2, black)
    # Head
    c.rounded_box(8 + dx, 8 + dy, 16, 11, white)
    c.rect(9 + dx, 17 + dy, 14, 2, shade)
    # Black eye patches
    c.rounded_box(10 + dx, 11 + dy, 4, 5, black)
    c.rounded_box(18 + dx, 11 + dy, 4, 5, black)

    # White pupils inside black patches
    if state in ("blink", "sleep"):
        c.rect(11 + dx, 13 + dy, 2, 1, white)
        c.rect(19 + dx, 13 + dy, 2, 1, white)
    elif state == "hype":
        c.rect(11 + dx, 12 + dy, 2, 2, STAR_GOLD)
        c.rect(19 + dx, 12 + dy, 2, 2, STAR_GOLD)
    else:
        c.rect(11 + dx, 12 + dy, 2, 2, white)
        c.rect(19 + dx, 12 + dy, 2, 2, white)

    c.rect(15 + dx, 15 + dy, 2, 1, black)
    if state == "hype":
        c.rect(14 + dx, 16 + dy, 4, 2, tip)

    # Arms + drumsticks beating!
    if state == "groove_left":
        c.rect(6 + dx, 18 + dy, 4, 3, black)
        c.rect(4 + dx, 12 + dy, 2, 6, stick)
        c.rect(4 + dx, 11 + dy, 2, 2, tip)
        c.rect(22 + dx, 22 + dy, 3, 3, black)
    elif state == "groove_right":
        c.rect(7 + dx, 22 + dy, 3, 3, black)
        c.rect(22 + dx, 18 + dy, 4, 3, black)
        c.rect(26 + dx, 12 + dy, 2, 6, stick)
        c.rect(26 + dx, 11 + dy, 2, 2, tip)
    elif state == "hype":
        c.rect(6 + dx, 17 + dy, 4, 3, black)
        c.rect(22 + dx, 17 + dy, 4, 3, black)
        c.rect(4 + dx, 10 + dy, 2, 7, stick)
        c.rect(4 + dx, 9 + dy, 2, 2, tip)
        c.rect(26 + dx, 10 + dy, 2, 7, stick)
        c.rect(26 + dx, 9 + dy, 2, 2, tip)
    else:
        c.rect(7 + dx, 21 + dy, 3, 4, black)
        c.rect(22 + dx, 21 + dy, 3, 4, black)
        c.rect(6 + dx, 17 + dy, 2, 4, stick)
        c.rect(24 + dx, 17 + dy, 2, 4, stick)

    c.outline(DARK)
    return c.img


# 7. Zorg Synth (3-Eyed Neon Alien)
def draw_alien_synth(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    skin = (122, 246, 134, 255)
    skin_sh = (72, 188, 96, 255)
    suit = (118, 86, 240, 255)
    belt = (76, 238, 250, 255)
    glow = (255, 98, 206, 255) if state != "hype" else STAR_GOLD

    # Twin antennae
    c.rect(11 + dx, 4 + dy, 2, 4, skin_sh)
    c.rect(19 + dx, 4 + dy, 2, 4, skin_sh)
    c.rect(10 + dx, 3 + dy, 3, 2, glow)
    c.rect(19 + dx, 3 + dy, 3, 2, glow)

    # Big pear-shaped alien head
    c.ellipse(16 + dx, 13 + dy, 8.5, 6.2, skin)
    c.rect(11 + dx, 17 + dy, 10, 3, skin_sh)

    # 3 expressive eyes!
    _draw_standard_eyes(c, 10 + dx, 20 + dx, 12 + dy, state)
    if state in ("blink", "sleep"):
        c.rect(15 + dx, 10 + dy, 2, 1, DARK)
    elif state == "hype":
        c.rect(15 + dx, 9 + dy, 2, 2, DARK)
        c.dot(15 + dx, 9 + dy, STAR_GOLD)
    else:
        c.rect(15 + dx, 9 + dy, 2, 2, DARK)
        c.dot(15 + dx, 9 + dy, WHITE)

    # Smile
    if state == "hype":
        c.rect(14 + dx, 16 + dy, 4, 2, DARK)
    else:
        c.rect(14 + dx, 16 + dy, 4, 1, DARK)

    # Space suit body
    c.rounded_box(11 + dx, 19 + dy, 10, 8, suit)
    c.rect(11 + dx, 23 + dy, 10, 2, belt)
    c.rect(12 + dx, 27 + dy, 3, 2, skin_sh)
    c.rect(17 + dx, 27 + dy, 3, 2, skin_sh)

    # Arms
    if state == "groove_left":
        c.rect(7 + dx, 17 + dy, 4, 3, suit)
        c.rect(21 + dx, 21 + dy, 3, 4, suit)
    elif state == "groove_right":
        c.rect(8 + dx, 21 + dy, 3, 4, suit)
        c.rect(21 + dx, 17 + dy, 4, 3, suit)
    elif state == "hype":
        c.rect(6 + dx, 15 + dy, 4, 4, suit)
        c.rect(22 + dx, 15 + dy, 4, 4, suit)
    else:
        c.rect(8 + dx, 20 + dy, 3, 4, suit)
        c.rect(21 + dx, 20 + dy, 3, 4, suit)

    c.outline(DARK)
    return c.img


# 8. Mochi Hop (Fluffy Bunny with Bouncy Long Ears)
def draw_bunny_hop(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    fur = (248, 240, 255, 255)
    fur_sh = (218, 204, 238, 255)
    inner = (255, 164, 204, 255)
    ribbon = (138, 114, 255, 255)

    # Long ears — bounce out/up on groove & hype!
    if state == "hype":
        c.rect(9 + dx, 2 + dy, 4, 9, fur)
        c.rect(19 + dx, 2 + dy, 4, 9, fur)
        c.rect(10 + dx, 4 + dy, 2, 6, inner)
        c.rect(20 + dx, 4 + dy, 2, 6, inner)
    elif state == "groove_left":
        c.rect(6 + dx, 4 + dy, 4, 7, fur)
        c.rect(7 + dx, 5 + dy, 2, 5, inner)
        c.rect(19 + dx, 4 + dy, 4, 8, fur)
        c.rect(20 + dx, 6 + dy, 2, 5, inner)
    elif state == "groove_right":
        c.rect(9 + dx, 4 + dy, 4, 8, fur)
        c.rect(10 + dx, 6 + dy, 2, 5, inner)
        c.rect(22 + dx, 4 + dy, 4, 7, fur)
        c.rect(23 + dx, 5 + dy, 2, 5, inner)
    elif state == "sleep":
        c.rect(5 + dx, 12 + dy, 5, 4, fur)
        c.rect(22 + dx, 12 + dy, 5, 4, fur)
    else:
        c.rect(10 + dx, 3 + dy, 4, 8, fur)
        c.rect(18 + dx, 3 + dy, 4, 8, fur)
        c.rect(11 + dx, 5 + dy, 2, 5, inner)
        c.rect(19 + dx, 5 + dy, 2, 5, inner)

    # Fluffy tail
    c.ellipse(23 + dx, 24 + dy, 2.8, 2.8, fur)

    # Body & ribbon
    c.rounded_box(10 + dx, 19 + dy, 12, 9, fur)
    c.rect(11 + dx, 26 + dy, 10, 2, fur_sh)
    c.rect(12 + dx, 20 + dy, 8, 2, ribbon)
    c.rect(11 + dx, 27 + dy, 3, 2, fur)
    c.rect(18 + dx, 27 + dy, 3, 2, fur)

    # Head
    c.rounded_box(9 + dx, 10 + dy, 14, 10, fur)
    _draw_standard_eyes(c, 11 + dx, 19 + dx, 13 + dy, state)
    c.rect(10 + dx, 16 + dy, 2, 1, inner)
    c.rect(20 + dx, 16 + dy, 2, 1, inner)
    c.rect(15 + dx, 15 + dy, 2, 1, inner)
    if state == "hype":
        c.rect(15 + dx, 17 + dy, 2, 2, inner)

    c.outline(DARK)
    return c.img


# 9. Kitsu Vinyl (Orange Fox with Big Fluffy Tail & Gold Headphones)
def draw_fox_vinyl(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    orange = (246, 124, 52, 255)
    cream = (255, 246, 232, 255)
    dark_paw = (52, 36, 48, 255)
    gold = (255, 214, 78, 255)

    # Giant fluffy fox tail!
    tx = 23 + dx
    ty = 21 + dy + (-2 if state == "hype" else 0)
    c.ellipse(tx, ty, 4.8, 4.2, orange)
    c.ellipse(tx + 2, ty - 1, 2.5, 2.5, cream)

    # Body
    c.rounded_box(10 + dx, 19 + dy, 11, 8, orange)
    c.rounded_box(12 + dx, 20 + dy, 7, 6, cream)
    c.rect(11 + dx, 27 + dy, 3, 2, dark_paw)
    c.rect(17 + dx, 27 + dy, 3, 2, dark_paw)

    # Pointy fox ears
    for ex in (8 + dx, 19 + dx):
        c.rect(ex, 5 + dy, 4, 4, orange)
        c.rect(ex + 1, 4 + dy, 2, 2, dark_paw)
        c.rect(ex + 1, 7 + dy, 2, 2, cream)

    # Head with fox cheek tufts
    c.rounded_box(8 + dx, 9 + dy, 15, 10, orange)
    c.rect(8 + dx, 15 + dy, 5, 4, cream)
    c.rect(18 + dx, 15 + dy, 5, 4, cream)
    c.rect(12 + dx, 16 + dy, 7, 3, cream)

    # Gold vinyl headphones
    c.rect(6 + dx, 11 + dy, 2, 5, gold)
    c.rect(23 + dx, 11 + dy, 2, 5, gold)

    _draw_standard_eyes(c, 11 + dx, 18 + dx, 12 + dy, state)
    c.rect(14 + dx, 15 + dy, 3, 1, dark_paw)
    if state == "hype":
        c.rect(14 + dx, 17 + dy, 3, 2, (255, 122, 146, 255))

    c.outline(DARK)
    return c.img


# 10. Octo Dub (Coral Octopus with Waving Tentacles)
def draw_octo_dub(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    coral = (255, 96, 134, 255)
    coral_hi = (255, 150, 178, 255)
    coral_sh = (198, 56, 98, 255)
    sucker = (255, 214, 224, 255)
    cap = (66, 218, 245, 255)

    # Big round octopus dome
    c.ellipse(16 + dx, 14 + dy, 9.2, 7.6, coral)
    c.ellipse(13 + dx, 11 + dy, 3.2, 2.2, coral_hi)
    # Cool backwards mini cap
    c.rect(11 + dx, 5 + dy, 10, 3, cap)
    c.rect(18 + dx, 7 + dy, 6, 2, cap)

    # 6 lively tentacles!
    wiggle_map = {
        "idle": [0, 0, 0, 0, 0, 0],
        "blink": [0, 1, 0, 0, 1, 0],
        "sleep": [2, 2, 2, 2, 2, 2],
        "groove_left": [-3, -1, 0, 1, 0, -2],
        "groove_right": [-2, 0, 1, 0, -1, -3],
        "hype": [-4, -2, -1, -1, -2, -4],
    }[state]
    xs = (7, 10, 13, 17, 20, 23)
    for tx, lift in zip(xs, wiggle_map, strict=True):
        c.rect(tx + dx, 21 + dy + lift, 3, 6 - max(0, lift), coral)
        c.dot(tx + 1 + dx, 25 + dy + lift, sucker)
        c.dot(tx + dx, 22 + dy + lift, coral_sh)

    _draw_standard_eyes(c, 11 + dx, 19 + dx, 13 + dy, state)
    if state == "hype":
        c.rounded_box(14 + dx, 17 + dy, 4, 3, (255, 224, 116, 255))
    else:
        c.rect(15 + dx, 17 + dy, 2, 2, coral_sh)

    c.outline(DARK)
    return c.img


# 11. Couac Disco (Funky Yellow Duck with Rainbow Disco Afro)
def draw_duck_disco(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    yellow = (255, 218, 66, 255)
    yellow_sh = (224, 168, 36, 255)
    beak = (255, 118, 46, 255)
    afro1 = (164, 78, 255, 255)
    afro2 = (255, 92, 186, 255)
    afro3 = (76, 232, 250, 255)

    # Big funky disco afro on top!
    c.ellipse(16 + dx, 8 + dy, 8.2, 4.8, afro1)
    c.ellipse(12 + dx, 7 + dy, 3.6, 3.0, afro2)
    c.ellipse(20 + dx, 7 + dy, 3.6, 3.0, afro3)
    if state == "hype":
        c.dot(16 + dx, 5 + dy, STAR_GOLD)
        c.dot(11 + dx, 6 + dy, WHITE)
        c.dot(21 + dx, 6 + dy, WHITE)

    # Duck body & wings
    c.ellipse(16 + dx, 22 + dy, 7.6, 5.8, yellow)
    c.rect(10 + dx, 24 + dy, 12, 3, yellow_sh)
    if state == "hype":
        c.rect(5 + dx, 16 + dy, 4, 4, yellow)
        c.rect(23 + dx, 16 + dy, 4, 4, yellow)
    elif state == "groove_left":
        c.rect(5 + dx, 18 + dy, 4, 4, yellow)
        c.rect(23 + dx, 22 + dy, 3, 4, yellow_sh)
    elif state == "groove_right":
        c.rect(6 + dx, 22 + dy, 3, 4, yellow_sh)
        c.rect(23 + dx, 18 + dy, 4, 4, yellow)
    else:
        c.rect(7 + dx, 20 + dy, 2, 5, yellow_sh)
        c.rect(23 + dx, 20 + dy, 2, 5, yellow_sh)

    # Feet
    c.rect(11 + dx, 27 + dy, 4, 2, beak)
    c.rect(17 + dx, 27 + dy, 4, 2, beak)

    # Duck head
    c.rounded_box(10 + dx, 10 + dy, 12, 9, yellow)
    _draw_standard_eyes(c, 11 + dx, 19 + dx, 12 + dy, state)
    # Duck bill
    c.rounded_box(13 + dx, 15 + dy, 6, 3, beak)
    if state == "hype":
        c.rect(14 + dx, 17 + dy, 4, 2, (206, 62, 46, 255))

    c.outline(DARK)
    return c.img


# 12. Rex Stomp (Cute Pixel T-Rex)
def draw_dino_stomp(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    green = (84, 204, 128, 255)
    green_sh = (50, 148, 92, 255)
    belly = (218, 248, 176, 255)
    spike = (255, 148, 66, 255)

    # Back spikes
    for sx, sy in ((8, 9), (7, 13), (7, 18), (6, 22)):
        c.rect(sx + dx, sy + dy, 3, 2, spike)

    # Tail
    c.rect(5 + dx, 22 + dy, 6, 4, green)
    c.rect(4 + dx, 21 + dy, 3, 3, green_sh)

    # Chunky dino body
    c.rounded_box(10 + dx, 16 + dy, 12, 11, green)
    c.rounded_box(15 + dx, 18 + dy, 6, 8, belly)

    # Stomping legs!
    l_foot = 26 if state == "groove_left" else 27
    r_foot = 26 if state == "groove_right" else 27
    c.rect(11 + dx, l_foot + dy, 4, 2, green_sh)
    c.rect(17 + dx, r_foot + dy, 4, 2, green_sh)

    # Tiny T-Rex arms
    ay = 18 if state == "hype" else 20
    c.rect(21 + dx, ay + dy, 4, 2, green)

    # Big cute dino snout head
    c.rounded_box(9 + dx, 6 + dy, 16, 10, green)
    c.rect(10 + dx, 14 + dy, 15, 2, green_sh)

    # Eyes (side-three-quarter cute look)
    _draw_standard_eyes(c, 13 + dx, 20 + dx, 9 + dy, state)
    # Teeth smile
    if state == "hype":
        c.rect(16 + dx, 13 + dy, 8, 3, (238, 86, 112, 255))
        c.dot(18 + dx, 13 + dy, WHITE)
        c.dot(21 + dx, 13 + dy, WHITE)
    else:
        c.rect(17 + dx, 14 + dy, 7, 1, DARK)
        c.dot(20 + dx, 15 + dy, WHITE)

    c.outline(DARK)
    return c.img


# 13. Hibou Night (Cozy Purple Owl)
def draw_owl_night(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    plum = (132, 92, 196, 255)
    plum_sh = (88, 56, 148, 255)
    cream = (244, 232, 206, 255)
    gold = (255, 202, 72, 255)

    # Ear tufts
    c.rect(8 + dx, 5 + dy, 3, 4, plum)
    c.rect(21 + dx, 5 + dy, 3, 4, plum)

    # Plump owl body
    c.ellipse(16 + dx, 18 + dy, 9.2, 9.8, plum)
    c.ellipse(16 + dx, 21.5 + dy, 5.8, 5.2, cream)
    # Feather chevron markings on belly
    c.dot(14 + dx, 20 + dy, plum_sh)
    c.dot(18 + dx, 20 + dy, plum_sh)
    c.dot(16 + dx, 22 + dy, plum_sh)
    c.dot(14 + dx, 24 + dy, plum_sh)
    c.dot(18 + dx, 24 + dy, plum_sh)

    # Wings
    if state == "hype":
        c.rect(3 + dx, 12 + dy, 5, 6, plum_sh)
        c.rect(24 + dx, 12 + dy, 5, 6, plum_sh)
    elif state == "groove_left":
        c.rect(4 + dx, 14 + dy, 4, 6, plum_sh)
        c.rect(24 + dx, 19 + dy, 3, 6, plum_sh)
    elif state == "groove_right":
        c.rect(5 + dx, 19 + dy, 3, 6, plum_sh)
        c.rect(24 + dx, 14 + dy, 4, 6, plum_sh)
    else:
        c.rect(6 + dx, 17 + dy, 3, 7, plum_sh)
        c.rect(23 + dx, 17 + dy, 3, 7, plum_sh)

    # Big facial eye discs
    c.ellipse(12 + dx, 13 + dy, 3.6, 3.6, cream)
    c.ellipse(20 + dx, 13 + dy, 3.6, 3.6, cream)
    _draw_standard_eyes(c, 11 + dx, 19 + dx, 12 + dy, state)

    # Beak & talons
    c.rect(15 + dx, 15 + dy, 2, 2, gold)
    c.rect(11 + dx, 27 + dy, 3, 2, gold)
    c.rect(18 + dx, 27 + dy, 3, 2, gold)

    c.outline(DARK)
    return c.img


# 14. Capy Vibe (Chill Capybara with Yuzu Orange on Head!)
def draw_capy_vibe(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    fur = (176, 124, 82, 255)
    fur_hi = (206, 154, 108, 255)
    fur_sh = (128, 84, 52, 255)
    yuzu = (255, 162, 42, 255)
    leaf = (92, 206, 102, 255)

    # Little bouncy tangerine/yuzu on top of head!
    yuzu_hop = -3 if state == "hype" else (-1 if state in ("groove_left", "groove_right") else 0)
    c.ellipse(16 + dx, 7 + dy + yuzu_hop, 3.2, 2.8, yuzu)
    c.rect(15 + dx, 3 + dy + yuzu_hop, 2, 2, leaf)
    c.dot(14 + dx, 6 + dy + yuzu_hop, (255, 218, 122, 255))

    # Loaf body
    c.rounded_box(8 + dx, 17 + dy, 16, 10, fur)
    c.rect(9 + dx, 24 + dy, 14, 3, fur_sh)
    c.rect(10 + dx, 27 + dy, 3, 2, fur_sh)
    c.rect(19 + dx, 27 + dy, 3, 2, fur_sh)

    # Classic blocky chill capybara head
    c.rounded_box(9 + dx, 9 + dy, 14, 10, fur)
    c.rect(10 + dx, 9 + dy, 12, 2, fur_hi)
    # Small round ears
    c.rect(8 + dx, 9 + dy, 2, 3, fur_sh)
    c.rect(22 + dx, 9 + dy, 2, 3, fur_sh)

    # Ultra-chill eyes (stays zen even while grooving, wide happy on hype!)
    if state == "hype":
        _draw_standard_eyes(c, 11 + dx, 19 + dx, 12 + dy, "hype")
    elif state == "sleep":
        _draw_standard_eyes(c, 11 + dx, 19 + dx, 12 + dy, "sleep")
    else:
        c.rect(11 + dx, 13 + dy, 3, 1, DARK)
        c.rect(18 + dx, 13 + dy, 3, 1, DARK)
        if state in ("groove_left", "groove_right"):
            c.rect(10 + dx, 15 + dy, 2, 1, (255, 148, 166, 255))
            c.rect(20 + dx, 15 + dy, 2, 1, (255, 148, 166, 255))

    # Broad snout
    c.rounded_box(13 + dx, 14 + dy, 6, 4, fur_sh)
    c.dot(14 + dx, 15 + dy, DARK)
    c.dot(17 + dx, 15 + dy, DARK)
    c.rect(15 + dx, 17 + dy, 2, 1, DARK)

    c.outline(DARK)
    return c.img


# 15. Buzzy Beat (Round Bumblebee — awesome for Highs!)
def draw_bee_buzz(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    fy = dy - 2 if state != "sleep" else 2
    yellow = (255, 218, 62, 255)
    yellow_hi = (255, 242, 148, 255)
    stripe = (46, 38, 58, 255)
    wing = (206, 246, 255, 255)
    cheek = (255, 132, 168, 255)

    # Fluttering wings!
    w_up = -2 if state in ("groove_left", "hype") else (1 if state == "sleep" else 0)
    c.ellipse(10 + dx, 10 + fy + w_up, 4.2, 3.0, wing)
    c.ellipse(22 + dx, 10 + fy - w_up, 4.2, 3.0, wing)

    # Antennae
    c.rect(12 + dx, 6 + fy, 1, 4, stripe)
    c.rect(19 + dx, 6 + fy, 1, 4, stripe)
    c.dot(11 + dx, 6 + fy, STAR_GOLD)
    c.dot(20 + dx, 6 + fy, STAR_GOLD)

    # Plump round bee body + black stripes
    c.ellipse(16 + dx, 18 + fy, 9.0, 7.6, yellow)
    c.rect(10 + dx, 12 + fy, 12, 2, yellow_hi)
    c.rect(8 + dx, 18 + fy, 16, 2, stripe)
    c.rect(10 + dx, 22 + fy, 12, 2, stripe)
    # Cute tiny stinger
    c.rect(15 + dx, 26 + fy, 2, 2, stripe)

    _draw_standard_eyes(c, 11 + dx, 19 + dx, 13 + fy, state)
    c.rect(9 + dx, 16 + fy, 2, 1, cheek)
    c.rect(21 + dx, 16 + fy, 2, 1, cheek)
    if state == "hype":
        c.rect(15 + dx, 16 + fy, 2, 2, cheek)
    else:
        c.rect(15 + dx, 16 + fy, 2, 1, DARK)

    c.outline(DARK)
    return c.img


# 16. Champi Jam (Bouncy Red Spotted Mushroom)
def draw_mushroom_jam(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    cap = (242, 68, 88, 255)
    cap_sh = (188, 42, 66, 255)
    spot = (255, 248, 238, 255)
    stem = (252, 236, 206, 255)
    stem_sh = (224, 198, 164, 255)
    cheek = (255, 146, 174, 255)

    # Stem body
    c.rounded_box(10 + dx, 16 + dy, 12, 11, stem)
    c.rect(11 + dx, 24 + dy, 10, 3, stem_sh)
    # Little stubby feet
    c.rect(11 + dx, 27 + dy, 3, 2, stem_sh)
    c.rect(18 + dx, 27 + dy, 3, 2, stem_sh)

    # Big bouncy spotted mushroom cap!
    cap_y = 12 + dy + (-1 if state == "hype" else 0)
    c.ellipse(16 + dx, cap_y, 11.2, 6.8, cap)
    c.rect(6 + dx, cap_y + 3, 20, 3, cap_sh)
    # White spots
    c.ellipse(10 + dx, cap_y - 1, 2.2, 2.0, spot)
    c.ellipse(16 + dx, cap_y - 3, 2.5, 2.0, spot)
    c.ellipse(22 + dx, cap_y - 1, 2.2, 2.0, spot)

    # Cute face on the stem
    _draw_standard_eyes(c, 12 + dx, 18 + dx, 19 + dy, state)
    c.rect(10 + dx, 22 + dy, 2, 1, cheek)
    c.rect(20 + dx, 22 + dy, 2, 1, cheek)
    if state == "hype":
        c.rect(14 + dx, 22 + dy, 4, 2, cap)
    else:
        c.rect(15 + dx, 22 + dy, 2, 1, DARK)

    c.outline(DARK)
    return c.img


# 17. Pico Rock (Potted Pixel Cactus with Pink Flower)
def draw_cactus_rock(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    green = (86, 198, 112, 255)
    green_hi = (132, 232, 146, 255)
    green_sh = (54, 144, 78, 255)
    pot = (218, 112, 72, 255)
    pot_sh = (168, 76, 48, 255)
    flower = (255, 102, 178, 255)

    # Cactus trunk
    c.rounded_box(11 + dx, 7 + dy, 10, 14, green)
    c.rect(13 + dx, 8 + dy, 2, 12, green_hi)
    c.rect(18 + dx, 8 + dy, 2, 12, green_sh)

    # Cactus arms (raise up on beats!)
    if state == "hype":
        c.rect(6 + dx, 9 + dy, 5, 3, green)
        c.rect(6 + dx, 6 + dy, 3, 5, green)
        c.rect(21 + dx, 9 + dy, 5, 3, green)
        c.rect(23 + dx, 6 + dy, 3, 5, green)
    elif state == "groove_left":
        c.rect(6 + dx, 11 + dy, 5, 3, green)
        c.rect(6 + dx, 7 + dy, 3, 5, green)
        c.rect(21 + dx, 14 + dy, 4, 3, green_sh)
    elif state == "groove_right":
        c.rect(7 + dx, 14 + dy, 4, 3, green_sh)
        c.rect(21 + dx, 11 + dy, 5, 3, green)
        c.rect(23 + dx, 7 + dy, 3, 5, green)
    else:
        c.rect(7 + dx, 13 + dy, 4, 3, green)
        c.rect(7 + dx, 10 + dy, 2, 4, green)
        c.rect(21 + dx, 13 + dy, 4, 3, green)
        c.rect(23 + dx, 10 + dy, 2, 4, green)

    # Little pink cactus flower on top
    c.rect(14 + dx, 4 + dy, 4, 3, flower)
    c.rect(15 + dx, 5 + dy, 2, 1, STAR_GOLD)

    # Terracotta pot
    c.rect(9 + dx, 20 + dy, 14, 3, pot)
    c.rect(10 + dx, 23 + dy, 12, 6, pot)
    c.rect(10 + dx, 27 + dy, 12, 2, pot_sh)

    _draw_standard_eyes(c, 12 + dx, 18 + dx, 12 + dy, state)
    if state == "hype":
        c.rect(15 + dx, 16 + dy, 2, 2, flower)
    else:
        c.rect(15 + dx, 16 + dy, 2, 1, DARK)

    c.outline(DARK)
    return c.img


# 18. Boba Swing (Kawaii Bubble Tea Cup with Bouncing Tapioca Pearls)
def draw_boba_swing(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    tea = (242, 204, 158, 255)
    tea_hi = (255, 228, 192, 255)
    lid = (255, 134, 186, 255)
    straw = (76, 228, 245, 255)
    pearl = (52, 36, 48, 255)
    cheek = (255, 136, 174, 255)

    # Fat boba straw
    c.rect(14 + dx, 3 + dy, 4, 7, straw)
    c.rect(15 + dx, 3 + dy, 1, 7, WHITE)

    # Dome lid
    c.rounded_box(9 + dx, 9 + dy, 14, 4, lid)
    # Cup body
    c.rect(10 + dx, 13 + dy, 12, 15, tea)
    c.rect(11 + dx, 13 + dy, 3, 14, tea_hi)

    # Tapioca pearls bouncing inside bottom of cup!
    hop = -2 if state == "hype" else (-1 if state in ("groove_left", "groove_right") else 0)
    for idx, (px, py) in enumerate(((11, 25), (15, 26), (19, 25), (13, 23), (18, 23))):
        ph = hop if (idx % 2 == 0 or state == "hype") else 0
        c.rect(px + dx, py + dy + ph, 2, 2, pearl)

    # Cute face
    _draw_standard_eyes(c, 12 + dx, 18 + dx, 15 + dy, state)
    c.rect(10 + dx, 18 + dy, 2, 1, cheek)
    c.rect(20 + dx, 18 + dy, 2, 1, cheek)
    if state == "hype":
        c.rect(15 + dx, 18 + dy, 2, 2, lid)
    else:
        c.rect(15 + dx, 19 + dy, 2, 1, DARK)

    c.outline(DARK)
    return c.img


# 19. Nova Spark (Glowing Cosmic Pixel Star)
def draw_star_spark(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    fy = dy - 1 if state != "sleep" else 2
    gold = (255, 218, 72, 255)
    gold_hi = (255, 246, 168, 255)
    gold_sh = (232, 164, 38, 255)
    cheek = (255, 122, 174, 255)

    # 5-point pixel star silhouette
    c.ellipse(16 + dx, 16 + fy, 6.8, 6.8, gold)
    # Top point
    c.rect(14 + dx, 5 + fy, 4, 6, gold)
    c.rect(15 + dx, 3 + fy, 2, 3, gold_hi)
    # Left & Right points
    c.rect(5 + dx, 13 + fy, 6, 4, gold)
    c.rect(3 + dx, 14 + fy, 3, 2, gold_hi)
    c.rect(21 + dx, 13 + fy, 6, 4, gold)
    c.rect(26 + dx, 14 + fy, 3, 2, gold_hi)
    # Bottom legs/points
    c.rect(8 + dx, 21 + fy, 5, 5, gold)
    c.rect(7 + dx, 24 + fy, 4, 3, gold_sh)
    c.rect(19 + dx, 21 + fy, 5, 5, gold)
    c.rect(21 + dx, 24 + fy, 4, 3, gold_sh)

    # Gloss highlight
    c.rect(12 + dx, 11 + fy, 3, 2, gold_hi)

    _draw_standard_eyes(c, 12 + dx, 18 + dx, 14 + fy, state)
    c.rect(10 + dx, 17 + fy, 2, 1, cheek)
    c.rect(20 + dx, 17 + fy, 2, 1, cheek)
    if state == "hype":
        c.rect(14 + dx, 17 + fy, 4, 2, cheek)
    else:
        c.rect(15 + dx, 18 + fy, 2, 1, DARK)

    c.outline(DARK)
    return c.img


# 20. K7 Retro (80s Dancing Audio Cassette Tape!)
def draw_cassette_retro(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    shell = (255, 104, 164, 255)
    shell_sh = (204, 58, 122, 255)
    label = (252, 244, 224, 255)
    stripe = (76, 232, 246, 255)
    window = (34, 32, 52, 255)
    reel = WHITE if state != "hype" else STAR_GOLD

    # Cassette rectangular shell
    c.rounded_box(6 + dx, 9 + dy, 20, 15, shell)
    c.rect(7 + dx, 21 + dy, 18, 3, shell_sh)
    # Retro sticker label
    c.rect(8 + dx, 11 + dy, 16, 8, label)
    c.rect(8 + dx, 11 + dy, 16, 2, stripe)
    # Tape window with 2 spinning reels (= cute eyes!)
    c.rect(10 + dx, 14 + dy, 12, 4, window)
    if state in ("blink", "sleep"):
        c.rect(11 + dx, 16 + dy, 3, 1, reel)
        c.rect(18 + dx, 16 + dy, 3, 1, reel)
    else:
        c.rect(11 + dx, 15 + dy, 3, 2, reel)
        c.rect(18 + dx, 15 + dy, 3, 2, reel)
        # Spinning spokes change between groove_left and groove_right!
        if state == "groove_left":
            c.dot(12 + dx, 15 + dy, window)
            c.dot(19 + dx, 16 + dy, window)
        elif state == "groove_right":
            c.dot(12 + dx, 16 + dy, window)
            c.dot(19 + dx, 15 + dy, window)
        elif state == "hype":
            c.rect(15 + dx, 15 + dy, 2, 2, (255, 104, 164, 255))

    # Bottom trapezoid tape bridge
    c.rect(11 + dx, 21 + dy, 10, 3, window)
    c.dot(13 + dx, 22 + dy, label)
    c.dot(18 + dx, 22 + dy, label)

    # Stick legs & arms!
    c.rect(11 + dx, 24 + dy, 3, 5, DARK)
    c.rect(18 + dx, 24 + dy, 3, 5, DARK)
    c.rect(10 + dx, 27 + dy, 4, 2, stripe)
    c.rect(18 + dx, 27 + dy, 4, 2, stripe)

    if state == "hype":
        c.rect(3 + dx, 11 + dy, 3, 5, DARK)
        c.rect(26 + dx, 11 + dy, 3, 5, DARK)
    elif state == "groove_left":
        c.rect(3 + dx, 12 + dy, 3, 4, DARK)
        c.rect(26 + dx, 17 + dy, 3, 4, DARK)
    elif state == "groove_right":
        c.rect(3 + dx, 17 + dy, 3, 4, DARK)
        c.rect(26 + dx, 12 + dy, 3, 4, DARK)

    c.outline(DARK)
    return c.img


# 21. Coin-Coin (Classic Cute Pixel Duck with Opening/Closing Quacking Beak!)
def draw_coin_coin(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    white = (255, 250, 236, 255)
    shade = (232, 222, 198, 255)
    beak = (255, 148, 38, 255)
    beak_sh = (218, 102, 22, 255)
    mouth_in = (232, 68, 96, 255)
    tongue = (255, 134, 158, 255)
    blush = (255, 142, 174, 255)
    eye = (30, 24, 42, 255)

    # Tail
    c.rect(22 + dx, 21 + dy, 4, 3, white)
    c.rect(24 + dx, 19 + dy, 3, 2, WHITE)

    # Plump duck body
    c.ellipse(16 + dx, 22 + dy, 8.2, 5.6, white)
    c.rect(10 + dx, 24 + dy, 12, 3, shade)

    # Flapping wings
    if state == "hype":
        c.rect(4 + dx, 15 + dy, 5, 4, white)
        c.rect(23 + dx, 15 + dy, 5, 4, white)
    elif state == "groove_left":
        c.rect(4 + dx, 17 + dy, 5, 4, white)
        c.rect(23 + dx, 21 + dy, 3, 4, shade)
    elif state == "groove_right":
        c.rect(6 + dx, 21 + dy, 3, 4, shade)
        c.rect(23 + dx, 17 + dy, 5, 4, white)
    else:
        c.rect(7 + dx, 20 + dy, 3, 5, shade)
        c.rect(22 + dx, 20 + dy, 3, 5, shade)

    # Orange webbed feet
    c.rect(11 + dx, 27 + dy, 4, 2, beak)
    c.rect(17 + dx, 27 + dy, 4, 2, beak)

    # Round head + top feather tuft
    c.ellipse(16 + dx, 12.5 + dy, 7.2, 6.2, white)
    c.rect(13 + dx, 7 + dy, 5, 2, WHITE)
    c.rect(14 + dx, 4 + dy, 2, 3, white)
    c.rect(16 + dx, 5 + dy, 2, 2, WHITE)

    # Expressive eyes
    if state == "blink":
        c.rect(11 + dx, 12 + dy, 3, 1, eye)
        c.rect(18 + dx, 12 + dy, 3, 1, eye)
    elif state == "sleep":
        c.rect(11 + dx, 12 + dy, 3, 1, eye)
        c.dot(12 + dx, 13 + dy, eye)
        c.rect(18 + dx, 12 + dy, 3, 1, eye)
        c.dot(19 + dx, 13 + dy, eye)
    elif state == "hype":
        c.rect(11 + dx, 10 + dy, 3, 3, eye)
        c.rect(18 + dx, 10 + dy, 3, 3, eye)
        c.dot(12 + dx, 11 + dy, STAR_GOLD)
        c.dot(19 + dx, 11 + dy, STAR_GOLD)
        c.dot(11 + dx, 10 + dy, WHITE)
        c.dot(18 + dx, 10 + dy, WHITE)
    else:
        c.rect(11 + dx, 10 + dy, 2, 3, eye)
        c.rect(19 + dx, 10 + dy, 2, 3, eye)
        c.dot(11 + dx, 10 + dy, WHITE)
        c.dot(19 + dx, 10 + dy, WHITE)

    c.rect(9 + dx, 14 + dy, 2, 1, blush)
    c.rect(21 + dx, 14 + dy, 2, 1, blush)

    # Opening & closing orange duck beak!
    by = 14 + dy
    if state == "groove_left":
        c.rect(13 + dx, by - 1, 6, 2, beak)
        c.rect(14 + dx, by + 1, 4, 2, mouth_in)
        c.rect(15 + dx, by + 2, 2, 1, tongue)
        c.rect(13 + dx, by + 3, 6, 1, beak_sh)
    elif state == "hype":
        c.rect(12 + dx, by - 2, 8, 2, beak)
        c.rect(13 + dx, by, 6, 3, mouth_in)
        c.rect(14 + dx, by + 1, 4, 2, tongue)
        c.rect(12 + dx, by + 3, 8, 2, beak_sh)
    else:
        c.rounded_box(13 + dx, by, 6, 3, beak)
        c.rect(14 + dx, by + 2, 4, 1, beak_sh)

    c.outline(DARK)
    return c.img


def _draw_cat_base(
    c: PixelCanvas,
    state: str,
    fur: Tuple[int, int, int, int],
    fur_sh: Tuple[int, int, int, int],
    belly: Tuple[int, int, int, int],
    ear_in: Tuple[int, int, int, int],
    tail_col: Tuple[int, int, int, int],
) -> Tuple[int, int, int]:
    """Cute pixel-cat silhouette shared by Félix & Mimi."""
    dx, dy = _state_offsets(state)
    hy = dy + (3 if state == "sleep" else 0)

    tail_pts = {
        "idle": [(23, 24), (24, 23), (25, 22), (25, 20), (24, 19)],
        "blink": [(23, 24), (24, 23), (25, 22), (25, 21), (24, 20)],
        "sleep": [(23, 27), (25, 27), (26, 26), (25, 25)],
        "groove_left": [(23, 24), (25, 23), (26, 21), (26, 19), (27, 18)],
        "groove_right": [(22, 25), (24, 25), (25, 24), (26, 23)],
        "hype": [(23, 22), (25, 20), (26, 18), (25, 16), (24, 15)],
    }[state]
    for tx, ty in tail_pts:
        c.rect(tx + dx, ty + dy, 2, 2, fur_sh)
        c.dot(tx + dx, ty + dy, tail_col)

    if state == "sleep":
        c.ellipse(16, 25, 8.0, 4.5, fur)
        c.ellipse(16, 26, 7.0, 3.0, fur_sh)
        c.ellipse(16, 25, 5.0, 2.4, belly)
    else:
        c.rounded_box(10 + dx, 19 + dy, 12, 9, fur)
        c.rect(10 + dx, 25 + dy, 12, 3, fur_sh)
        c.rounded_box(12 + dx, 21 + dy, 8, 6, belly)

        if state == "groove_left":
            c.rect(10 + dx, 27 + dy, 3, 2, fur)
            c.rect(18 + dx, 26 + dy, 3, 2, fur_sh)
        elif state == "groove_right":
            c.rect(11 + dx, 26 + dy, 3, 2, fur_sh)
            c.rect(19 + dx, 27 + dy, 3, 2, fur)
        else:
            c.rect(11 + dx, 27 + dy, 3, 2, fur)
            c.rect(18 + dx, 27 + dy, 3, 2, fur)

        if state == "groove_left":
            c.rect(7 + dx, 17 + dy, 3, 4, fur)
            c.rect(21 + dx, 22 + dy, 3, 3, fur_sh)
        elif state == "groove_right":
            c.rect(8 + dx, 22 + dy, 3, 3, fur_sh)
            c.rect(22 + dx, 17 + dy, 3, 4, fur)
        elif state == "hype":
            c.rect(6 + dx, 15 + dy, 3, 5, fur)
            c.rect(23 + dx, 15 + dy, 3, 5, fur)
        else:
            c.rect(8 + dx, 21 + dy, 2, 4, fur)
            c.rect(22 + dx, 21 + dy, 2, 4, fur)

    c.rounded_box(8 + dx, 9 + hy, 16, 11, fur)
    c.rect(8 + dx, 18 + hy, 16, 2, fur_sh)
    for ex in (9 + dx, 19 + dx):
        c.rect(ex, 6 + hy, 4, 3, fur)
        c.rect(ex + 1, 5 + hy, 2, 1, fur)
        c.rect(ex + 1, 7 + hy, 2, 2, ear_in)

    return dx, dy, hy


# 22. Félix (Ginger Tabby Cat with Blue Bandana & Cap)
def draw_cat_felix(state: str) -> Image.Image:
    c = PixelCanvas()
    fur = (244, 154, 66, 255)
    fur_sh = (204, 110, 38, 255)
    stripe = (176, 82, 24, 255)
    belly = (255, 232, 194, 255)
    ear_in = (255, 168, 164, 255)
    blue = (64, 162, 246, 255)
    blue_sh = (42, 118, 202, 255)
    green_eye = (54, 186, 108, 255)

    dx, dy, hy = _draw_cat_base(c, state, fur, fur_sh, belly, ear_in, fur)

    # Ginger tabby stripes
    c.rect(15 + dx, 9 + hy, 2, 2, stripe)
    c.dot(13 + dx, 9 + hy, stripe)
    c.dot(18 + dx, 9 + hy, stripe)

    # Cute blue cap tucked between ears + blue bandana
    c.rounded_box(12 + dx, 5 + hy, 8, 4, blue)
    c.rect(10 + dx, 7 + hy, 6, 2, blue_sh)
    if state != "sleep":
        c.rect(10 + dx, 19 + dy, 12, 2, blue)
        c.rect(13 + dx, 21 + dy, 6, 2, blue_sh)

    _draw_standard_eyes(c, 11 + dx, 19 + dx, 13 + hy, state, eye=green_eye)
    c.rect(10 + dx, 16 + hy, 2, 1, ear_in)
    c.rect(20 + dx, 16 + hy, 2, 1, ear_in)
    if state == "hype":
        c.rect(14 + dx, 16 + hy, 4, 2, (242, 104, 126, 255))
    else:
        c.dot(14 + dx, 16 + hy, DARK)
        c.dot(15 + dx, 17 + hy, DARK)
        c.dot(16 + dx, 16 + hy, DARK)
        c.dot(17 + dx, 17 + hy, DARK)

    c.outline(DARK)
    return c.img


# 23. Mimi (Cream/White Calico Cat with Pink Ear Bow & Eyelashes)
def draw_cat_mimi(state: str) -> Image.Image:
    c = PixelCanvas()
    fur = (255, 248, 242, 255)
    fur_sh = (232, 218, 210, 255)
    peach = (255, 192, 146, 255)
    choco = (128, 88, 76, 255)
    ear_in = (255, 152, 186, 255)
    pink = (255, 108, 174, 255)
    pink_hi = (255, 172, 210, 255)

    dx, dy, hy = _draw_cat_base(c, state, fur, fur_sh, WHITE, ear_in, peach)

    # Soft calico patches
    c.rect(8 + dx, 10 + hy, 4, 4, peach)
    c.rect(20 + dx, 10 + hy, 4, 3, choco)

    # Cute pink ribbon bow on right ear + pink collar with gold bell!
    c.rect(18 + dx, 5 + hy, 5, 3, pink)
    c.dot(20 + dx, 6 + hy, pink_hi)
    if state != "sleep":
        c.rect(10 + dx, 19 + dy, 12, 2, pink)
        c.rect(15 + dx, 20 + dy, 2, 2, STAR_GOLD)
        c.rect(10 + dx, 25 + dy, 12, 2, pink_hi)  # cute skirt trim

    # Pretty eyes + eyelashes!
    _draw_standard_eyes(c, 11 + dx, 19 + dx, 13 + hy, state)
    if state not in ("blink", "sleep"):
        c.dot(10 + dx, 13 + hy, DARK)
        c.dot(21 + dx, 13 + hy, DARK)

    c.rect(10 + dx, 16 + hy, 2, 1, ear_in)
    c.rect(20 + dx, 16 + hy, 2, 1, ear_in)
    if state == "hype":
        c.rect(14 + dx, 16 + hy, 4, 2, pink)
    else:
        c.dot(14 + dx, 16 + hy, DARK)
        c.dot(15 + dx, 17 + hy, DARK)
        c.dot(16 + dx, 16 + hy, DARK)
        c.dot(17 + dx, 17 + hy, DARK)

    c.outline(DARK)
    return c.img


def _draw_duck_body(
    c: PixelCanvas,
    state: str,
    body_col: Tuple[int, int, int, int],
    body_hi: Tuple[int, int, int, int],
    body_sh: Tuple[int, int, int, int],
    lashes: bool,
) -> Tuple[int, int]:
    """Shared cute pixel duck with opening/closing orange quacking beak."""
    dx, dy = _state_offsets(state)
    beak = (255, 148, 38, 255)
    beak_sh = (218, 102, 22, 255)
    mouth_in = (232, 68, 96, 255)
    tongue = (255, 134, 158, 255)
    blush = (255, 142, 174, 255)
    eye = (30, 24, 42, 255)

    # Tail
    c.rect(22 + dx, 21 + dy, 4, 3, body_col)
    c.rect(24 + dx, 19 + dy, 3, 2, body_hi)

    # Body & wings
    c.ellipse(16 + dx, 22 + dy, 8.2, 5.6, body_col)
    c.rect(10 + dx, 24 + dy, 12, 3, body_sh)
    if state == "hype":
        c.rect(4 + dx, 15 + dy, 5, 4, body_col)
        c.rect(23 + dx, 15 + dy, 5, 4, body_col)
    elif state == "groove_left":
        c.rect(4 + dx, 17 + dy, 5, 4, body_col)
        c.rect(23 + dx, 21 + dy, 3, 4, body_sh)
    elif state == "groove_right":
        c.rect(6 + dx, 21 + dy, 3, 4, body_sh)
        c.rect(23 + dx, 17 + dy, 5, 4, body_col)
    else:
        c.rect(7 + dx, 20 + dy, 3, 5, body_sh)
        c.rect(22 + dx, 20 + dy, 3, 5, body_sh)

    # Feet
    c.rect(11 + dx, 27 + dy, 4, 2, beak)
    c.rect(17 + dx, 27 + dy, 4, 2, beak)

    # Head & feather tuft
    c.ellipse(16 + dx, 12.5 + dy, 7.2, 6.2, body_col)
    c.rect(13 + dx, 7 + dy, 5, 2, body_hi)
    c.rect(14 + dx, 4 + dy, 2, 3, body_col)
    c.rect(16 + dx, 5 + dy, 2, 2, body_hi)

    # Eyes (+ eyelashes for girl duck)
    if state == "blink":
        c.rect(11 + dx, 12 + dy, 3, 1, eye)
        c.rect(18 + dx, 12 + dy, 3, 1, eye)
    elif state == "sleep":
        c.rect(11 + dx, 12 + dy, 3, 1, eye)
        c.dot(12 + dx, 13 + dy, eye)
        c.rect(18 + dx, 12 + dy, 3, 1, eye)
        c.dot(19 + dx, 13 + dy, eye)
    elif state == "hype":
        c.rect(11 + dx, 10 + dy, 3, 3, eye)
        c.rect(18 + dx, 10 + dy, 3, 3, eye)
        c.dot(12 + dx, 11 + dy, STAR_GOLD)
        c.dot(19 + dx, 11 + dy, STAR_GOLD)
        c.dot(11 + dx, 10 + dy, WHITE)
        c.dot(18 + dx, 10 + dy, WHITE)
    else:
        c.rect(11 + dx, 10 + dy, 2, 3, eye)
        c.rect(19 + dx, 10 + dy, 2, 3, eye)
        c.dot(11 + dx, 10 + dy, WHITE)
        c.dot(19 + dx, 10 + dy, WHITE)
        if lashes:
            c.dot(10 + dx, 10 + dy, eye)
            c.dot(21 + dx, 10 + dy, eye)

    c.rect(9 + dx, 14 + dy, 2, 1, blush)
    c.rect(21 + dx, 14 + dy, 2, 1, blush)

    # Opening & closing orange beak!
    by = 14 + dy
    if state == "groove_left":
        c.rect(13 + dx, by - 1, 6, 2, beak)
        c.rect(14 + dx, by + 1, 4, 2, mouth_in)
        c.rect(15 + dx, by + 2, 2, 1, tongue)
        c.rect(13 + dx, by + 3, 6, 1, beak_sh)
    elif state == "hype":
        c.rect(12 + dx, by - 2, 8, 2, beak)
        c.rect(13 + dx, by, 6, 3, mouth_in)
        c.rect(14 + dx, by + 1, 4, 2, tongue)
        c.rect(12 + dx, by + 3, 8, 2, beak_sh)
    else:
        c.rounded_box(13 + dx, by, 6, 3, beak)
        c.rect(14 + dx, by + 2, 4, 1, beak_sh)

    return dx, dy


# 24. Loulou (Sunny Yellow Duck with Blue Cap & Bowtie)
def draw_duck_loulou(state: str) -> Image.Image:
    c = PixelCanvas()
    yellow = (255, 224, 78, 255)
    yellow_hi = (255, 244, 152, 255)
    yellow_sh = (224, 178, 42, 255)
    blue = (64, 162, 246, 255)
    blue_sh = (42, 118, 202, 255)

    dx, dy = _draw_duck_body(c, state, yellow, yellow_hi, yellow_sh, lashes=False)
    # Little blue backwards cap & bowtie
    c.rect(12 + dx, 5 + dy, 9, 3, blue)
    c.rect(19 + dx, 7 + dy, 4, 2, blue_sh)
    c.rect(13 + dx, 19 + dy, 6, 2, blue)
    c.rect(15 + dx, 19 + dy, 2, 2, blue_sh)
    c.outline(DARK)
    return c.img


# 25. Daisy (Snowy White Duck with Pink Head Bow & Necklace)
def draw_duck_daisy(state: str) -> Image.Image:
    c = PixelCanvas()
    white = (255, 250, 242, 255)
    shade = (234, 222, 212, 255)
    pink = (255, 112, 178, 255)
    pink_hi = (255, 182, 216, 255)

    dx, dy = _draw_duck_body(c, state, white, WHITE, shade, lashes=True)
    # Cute pink ribbon bow on head + pink necklace!
    c.rect(12 + dx, 4 + dy, 8, 3, pink)
    c.rect(15 + dx, 5 + dy, 2, 2, pink_hi)
    c.rect(11 + dx, 19 + dy, 10, 2, pink)
    c.rect(15 + dx, 20 + dy, 2, 2, pink_hi)
    c.outline(DARK)
    return c.img


def _draw_bunny_base(
    c: PixelCanvas,
    state: str,
    fur: Tuple[int, int, int, int],
    fur_sh: Tuple[int, int, int, int],
    inner: Tuple[int, int, int, int],
) -> Tuple[int, int]:
    """Shared bouncy long-eared pixel bunny silhouette."""
    dx, dy = _state_offsets(state)

    if state == "hype":
        c.rect(9 + dx, 2 + dy, 4, 9, fur)
        c.rect(19 + dx, 2 + dy, 4, 9, fur)
        c.rect(10 + dx, 4 + dy, 2, 6, inner)
        c.rect(20 + dx, 4 + dy, 2, 6, inner)
    elif state == "groove_left":
        c.rect(6 + dx, 4 + dy, 4, 7, fur)
        c.rect(7 + dx, 5 + dy, 2, 5, inner)
        c.rect(19 + dx, 4 + dy, 4, 8, fur)
        c.rect(20 + dx, 6 + dy, 2, 5, inner)
    elif state == "groove_right":
        c.rect(9 + dx, 4 + dy, 4, 8, fur)
        c.rect(10 + dx, 6 + dy, 2, 5, inner)
        c.rect(22 + dx, 4 + dy, 4, 7, fur)
        c.rect(23 + dx, 5 + dy, 2, 5, inner)
    elif state == "sleep":
        c.rect(5 + dx, 12 + dy, 5, 4, fur)
        c.rect(22 + dx, 12 + dy, 5, 4, fur)
    else:
        c.rect(10 + dx, 3 + dy, 4, 8, fur)
        c.rect(18 + dx, 3 + dy, 4, 8, fur)
        c.rect(11 + dx, 5 + dy, 2, 5, inner)
        c.rect(19 + dx, 5 + dy, 2, 5, inner)

    c.ellipse(23 + dx, 24 + dy, 2.8, 2.8, fur)
    c.rounded_box(10 + dx, 19 + dy, 12, 9, fur)
    c.rect(11 + dx, 26 + dy, 10, 2, fur_sh)
    c.rect(11 + dx, 27 + dy, 3, 2, fur)
    c.rect(18 + dx, 27 + dy, 3, 2, fur)
    c.rounded_box(9 + dx, 10 + dy, 14, 10, fur)
    return dx, dy


# 26. Lino (Warm Cocoa-Grey Bunny with Blue Overalls)
def draw_bunny_lino(state: str) -> Image.Image:
    c = PixelCanvas()
    fur = (188, 166, 152, 255)
    fur_sh = (150, 128, 116, 255)
    inner = (242, 184, 184, 255)
    blue = (64, 162, 246, 255)
    blue_sh = (42, 118, 202, 255)

    dx, dy = _draw_bunny_base(c, state, fur, fur_sh, inner)

    # Cute blue overalls + scarf
    c.rect(11 + dx, 20 + dy, 10, 2, blue)
    c.rect(12 + dx, 22 + dy, 2, 5, blue_sh)
    c.rect(18 + dx, 22 + dy, 2, 5, blue_sh)
    c.rect(11 + dx, 24 + dy, 10, 3, blue_sh)
    c.dot(13 + dx, 24 + dy, STAR_GOLD)
    c.dot(18 + dx, 24 + dy, STAR_GOLD)

    _draw_standard_eyes(c, 11 + dx, 19 + dx, 13 + dy, state)
    c.rect(10 + dx, 16 + dy, 2, 1, inner)
    c.rect(20 + dx, 16 + dy, 2, 1, inner)
    c.rect(15 + dx, 15 + dy, 2, 1, inner)
    if state == "hype":
        c.rect(15 + dx, 17 + dy, 2, 2, (242, 112, 134, 255))

    c.outline(DARK)
    return c.img


# 27. Lily (Snowy White Bunny with Pink Ear Bow, Dress & Eyelashes)
def draw_bunny_lily(state: str) -> Image.Image:
    c = PixelCanvas()
    fur = (255, 248, 252, 255)
    fur_sh = (232, 214, 228, 255)
    inner = (255, 164, 204, 255)
    pink = (255, 110, 178, 255)
    pink_hi = (255, 186, 222, 255)

    dx, dy = _draw_bunny_base(c, state, fur, fur_sh, inner)

    # Cute pink ribbon bow on ear + pink dress!
    c.rect(18 + dx, 7 + dy, 5, 3, pink)
    c.dot(20 + dx, 8 + dy, pink_hi)
    c.rounded_box(10 + dx, 20 + dy, 12, 6, pink)
    c.rect(11 + dx, 24 + dy, 10, 2, pink_hi)

    _draw_standard_eyes(c, 11 + dx, 19 + dx, 13 + dy, state)
    if state not in ("blink", "sleep"):
        c.dot(10 + dx, 13 + dy, DARK)
        c.dot(21 + dx, 13 + dy, DARK)

    c.rect(10 + dx, 16 + dy, 2, 1, inner)
    c.rect(20 + dx, 16 + dy, 2, 1, inner)
    c.rect(15 + dx, 15 + dy, 2, 1, inner)
    if state == "hype":
        c.rect(15 + dx, 17 + dy, 2, 2, pink)

    c.outline(DARK)
    return c.img


# 28. Floflo (Sunny Smiling Pixel Flower with Stem, Leaves & Sparkles)
def draw_floflo(state: str) -> Image.Image:
    c = PixelCanvas()
    dx, dy = _state_offsets(state)
    sway = -1 if state == "groove_left" else (1 if state == "groove_right" else 0)
    hx = dx
    hy = -1 if state == "hype" else dy

    yellow = (255, 216, 68, 255)
    yellow_hi = (255, 240, 140, 255)
    orange = (242, 136, 56, 255)
    cream = (255, 248, 220, 255)
    cream_sh = (255, 204, 198, 255)
    eye = (72, 46, 30, 255)
    eye_top = (132, 96, 74, 255)
    mouth = (104, 66, 44, 255)
    tongue = (255, 150, 140, 255)
    cheek = (255, 160, 148, 255)
    stem = (40, 112, 64, 255)
    stem_sh = (26, 82, 50, 255)
    leaf = (96, 176, 92, 255)
    leaf_hi = (156, 214, 124, 255)
    spark = (255, 244, 170, 255)

    # Leaves at the base (perk up on hype, sway on groove)
    leaf_dy = -1 if state == "hype" else 0
    l_dx = -1 if state == "groove_left" else 0
    r_dx = 1 if state == "groove_right" else 0
    c.ellipse(8.0 + l_dx, 27.0 + leaf_dy, 5.2, 2.2, leaf)
    c.ellipse(7.5 + l_dx, 26.3 + leaf_dy, 3.0, 1.0, leaf_hi)
    c.ellipse(24.0 + r_dx, 27.0 + leaf_dy, 5.2, 2.2, leaf)
    c.ellipse(24.5 + r_dx, 26.3 + leaf_dy, 3.0, 1.0, leaf_hi)
    c.ellipse(16, 28.0, 2.8, 1.5, stem)

    # Curved stem (hidden top behind flower head)
    if state == "sleep":
        c.rect(15, 20, 2, 9, stem)
        c.rect(16, 20, 1, 9, stem_sh)
    else:
        c.rect(15 + sway, 19, 2, 5, stem)
        c.rect(16 + sway, 19, 1, 5, stem_sh)
        c.rect(15, 23, 2, 6, stem)
        c.rect(16, 23, 1, 6, stem_sh)

    # Petal ring (orange rim behind, sunny yellow on top)
    petals = (
        (16.0, 6.4, 4.2, 2.8),
        (9.2, 8.4, 3.8, 3.2),
        (22.8, 8.4, 3.8, 3.2),
        (7.6, 13.2, 3.2, 3.2),
        (24.4, 13.2, 3.2, 3.2),
        (10.4, 18.2, 3.8, 3.0),
        (21.6, 18.2, 3.8, 3.0),
        (16.0, 20.4, 4.2, 2.6),
    )
    for px, py, rx, ry in petals:
        c.ellipse(px + hx, py + hy + 0.7, rx + 0.9, ry + 0.6, orange)
    for i, (px, py, rx, ry) in enumerate(petals):
        c.ellipse(px + hx, py + hy, rx, ry, yellow)
        if i in (0, 1, 3):
            c.ellipse(px + hx - 0.8, py + hy - 0.7, rx * 0.5, ry * 0.42, yellow_hi)

    # Round cream face with soft pink rim
    c.ellipse(16 + hx, 13.0 + hy, 7.9, 6.9, cream_sh)
    c.ellipse(16 + hx, 12.4 + hy, 7.4, 6.4, cream)

    # Cheeks
    if state != "sleep":
        c.rect(10 + hx, 16 + hy, 2, 1, cheek)
        c.rect(21 + hx, 16 + hy, 2, 1, cheek)

    # Tall brown eyes by state
    if state in ("idle", "blink", "sleep"):
        if state == "idle":
            c.rect(12 + hx, 10 + hy, 3, 4, eye)
            c.rect(18 + hx, 10 + hy, 3, 4, eye)
            c.rect(12 + hx, 10 + hy, 3, 1, eye_top)
            c.rect(18 + hx, 10 + hy, 3, 1, eye_top)
            c.dot(12 + hx, 11 + hy, WHITE)
            c.dot(18 + hx, 11 + hy, WHITE)
        elif state == "blink":
            c.rect(12 + hx, 12 + hy, 3, 1, eye)
            c.rect(18 + hx, 12 + hy, 3, 1, eye)
        else:  # sleep
            c.rect(12 + hx, 12 + hy, 3, 1, eye)
            c.dot(13 + hx, 13 + hy, eye)
            c.rect(18 + hx, 12 + hy, 3, 1, eye)
            c.dot(19 + hx, 13 + hy, eye)
    elif state in ("groove_left", "groove_right"):
        # Happy ^ ^ eyes
        for ex in (12 + hx, 18 + hx):
            c.dot(ex, 12 + hy, eye)
            c.dot(ex + 1, 11 + hy, eye)
            c.dot(ex + 2, 12 + hy, eye)
    else:  # hype: sparkling starry eyes
        c.rounded_box(12 + hx, 10 + hy, 3, 4, eye)
        c.rounded_box(18 + hx, 10 + hy, 3, 4, eye)
        c.dot(13 + hx, 11 + hy, STAR_GOLD)
        c.dot(19 + hx, 11 + hy, STAR_GOLD)
        c.dot(12 + hx, 10 + hy, WHITE)
        c.dot(18 + hx, 10 + hy, WHITE)

    # Cute "w" smile / expressions
    if state in ("idle", "blink"):
        for px, py in (
            (11, 15),
            (16, 15),
            (21, 15),
            (12, 16),
            (15, 16),
            (17, 16),
            (20, 16),
            (13, 17),
            (14, 17),
            (18, 17),
            (19, 17),
        ):
            c.dot(px + hx, py + hy, mouth)
    elif state == "sleep":
        c.rect(15 + hx, 17 + hy, 3, 1, mouth)
    elif state == "hype":
        c.rect(13 + hx, 15 + hy, 6, 2, mouth)
        c.rect(14 + hx, 16 + hy, 4, 1, tongue)
    else:
        c.rect(14 + hx, 16 + hy, 5, 2, mouth)
        c.rect(15 + hx, 17 + hy, 3, 1, tongue)

    # Sparkles around the flower on hype
    if state == "hype":
        for sx, sy in ((4, 5), (27, 5), (3, 18), (28, 17)):
            c.dot(sx, sy, spark)
            c.dot(sx - 1, sy, spark)
            c.dot(sx + 1, sy, spark)
            c.dot(sx, sy - 1, spark)
            c.dot(sx, sy + 1, spark)

    c.outline(DARK)
    return c.img


EXTRA_MASCOT_BUILDERS: Dict[str, Tuple[str, Callable[[str], Image.Image]]] = {
    "frog_bass": ("Kero Bass", draw_frog_bass),
    "ghost_lofi": ("Boo Lo-Fi", draw_ghost_lofi),
    "shiba_funk": ("Shiba Funk", draw_shiba_funk),
    "axolotl_pop": ("Axo Pop", draw_axolotl_pop),
    "penguin_chill": ("Pingo Chill", draw_penguin_chill),
    "panda_drum": ("Pando Drum", draw_panda_drum),
    "alien_synth": ("Zorg Synth", draw_alien_synth),
    "bunny_hop": ("Mochi Hop", draw_bunny_hop),
    "fox_vinyl": ("Kitsu Vinyl", draw_fox_vinyl),
    "octo_dub": ("Octo Dub", draw_octo_dub),
    "duck_disco": ("Couac Disco", draw_duck_disco),
    "dino_stomp": ("Rex Stomp", draw_dino_stomp),
    "owl_night": ("Hibou Night", draw_owl_night),
    "capy_vibe": ("Capy Vibe", draw_capy_vibe),
    "bee_buzz": ("Buzzy Beat", draw_bee_buzz),
    "mushroom_jam": ("Champi Jam", draw_mushroom_jam),
    "cactus_rock": ("Pico Rock", draw_cactus_rock),
    "boba_swing": ("Boba Swing", draw_boba_swing),
    "star_spark": ("Nova Spark", draw_star_spark),
    "cassette_retro": ("K7 Retro", draw_cassette_retro),
    "coin_coin": ("Coin-Coin", draw_coin_coin),
    "cat_felix": ("Félix", draw_cat_felix),
    "cat_mimi": ("Mimi", draw_cat_mimi),
    "duck_loulou": ("Loulou", draw_duck_loulou),
    "duck_daisy": ("Daisy", draw_duck_daisy),
    "bunny_lino": ("Lino", draw_bunny_lino),
    "bunny_lily": ("Lily", draw_bunny_lily),
    "floflo": ("Floflo", draw_floflo),
}
