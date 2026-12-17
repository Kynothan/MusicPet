"""Sprite loader supporting built-in 6-frame pixel spritesheets and custom PNG/GIF sprites."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

import pygame
from PIL import Image, ImageSequence

from .sprite_generator import CHARACTER_BUILDERS, FRAME_NAMES, FRAME_SIZE, NUM_FRAMES, generate_all_sprites


@dataclass
class SpriteCharacter:
    """Loaded 2D character ready for animated rendering."""

    key: str
    name: str
    is_builtin: bool
    is_pixel_art: bool
    frames: List[pygame.Surface]
    state_map: Dict[str, pygame.Surface]
    frame_durations: List[float]  # seconds per frame (for animated GIFs)

    def get_frame(self, state: str, anim_index: int = 0) -> pygame.Surface:
        if self.is_builtin and state in self.state_map:
            return self.state_map[state]
        return self.frames[anim_index % len(self.frames)]


def _pil_to_pygame(img: Image.Image) -> pygame.Surface:
    rgba = img.convert("RGBA")
    return pygame.image.fromstring(rgba.tobytes(), rgba.size, "RGBA").convert_alpha()


def _scale_surface_to_target(surf: pygame.Surface, target_size: int, pixel_art: bool) -> pygame.Surface:
    w, h = surf.get_size()
    if w == 0 or h == 0:
        return surf
    scale = target_size / max(w, h)
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))
    if pixel_art:
        return pygame.transform.scale(surf, (new_w, new_h))
    return pygame.transform.smoothscale(surf, (new_w, new_h))


def load_builtin_character(key: str, sprites_dir: Path, target_size: int = 192) -> SpriteCharacter:
    """Load one of the built-in 6-frame pixel-art spritesheets."""
    paths = generate_all_sprites(sprites_dir, force=False)
    path = paths[key]
    label = CHARACTER_BUILDERS[key][0]

    sheet = Image.open(path).convert("RGBA")
    frames: List[pygame.Surface] = []
    state_map: Dict[str, pygame.Surface] = {}

    for idx, state_name in enumerate(FRAME_NAMES):
        box = (idx * FRAME_SIZE, 0, (idx + 1) * FRAME_SIZE, FRAME_SIZE)
        crop = sheet.crop(box)
        surf = _pil_to_pygame(crop)
        surf = _scale_surface_to_target(surf, target_size, pixel_art=True)
        frames.append(surf)
        state_map[state_name] = surf

    return SpriteCharacter(
        key=key,
        name=label,
        is_builtin=True,
        is_pixel_art=True,
        frames=frames,
        state_map=state_map,
        frame_durations=[0.18] * NUM_FRAMES,
    )


def load_custom_sprite(file_path: str | Path, target_size: int = 192) -> SpriteCharacter:
    """Load a custom 2D sprite from PNG, animated GIF, WEBP, JPG, or horizontal spritesheet."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Sprite introuvable: {path}")

    img = Image.open(path)
    raw_frames: List[Image.Image] = []
    durations: List[float] = []

    is_animated = getattr(img, "is_animated", False) and getattr(img, "n_frames", 1) > 1

    if is_animated:
        for frame in ImageSequence.Iterator(img):
            raw_frames.append(frame.convert("RGBA"))
            dur_ms = frame.info.get("duration", 100) or 100
            durations.append(max(0.03, min(1.0, dur_ms / 1000.0)))
    else:
        rgba = img.convert("RGBA")
        w, h = rgba.size
        # Auto-detect horizontal spritesheet if width is an exact multiple of height (2..12 frames)
        if h > 0 and w >= h * 2 and w % h == 0 and 2 <= (w // h) <= 12:
            n = w // h
            for i in range(n):
                raw_frames.append(rgba.crop((i * h, 0, (i + 1) * h, h)))
            durations = [0.16] * n
        else:
            raw_frames.append(rgba)
            durations = [0.2]

    # Decide crisp pixel-art scaling vs smooth scaling based on original frame dimensions
    fw, fh = raw_frames[0].size
    is_pixel_art = max(fw, fh) <= 96

    # Trim transparent padding uniformly across all frames to keep alignment consistent
    bbox = None
    for rf in raw_frames:
        fb = rf.getbbox()
        if fb:
            if bbox is None:
                bbox = fb
            else:
                bbox = (
                    min(bbox[0], fb[0]),
                    min(bbox[1], fb[1]),
                    max(bbox[2], fb[2]),
                    max(bbox[3], fb[3]),
                )

    surfaces: List[pygame.Surface] = []
    for rf in raw_frames:
        cropped = rf.crop(bbox) if bbox else rf
        surf = _pil_to_pygame(cropped)
        surf = _scale_surface_to_target(surf, target_size, pixel_art=is_pixel_art)
        surfaces.append(surf)

    short_name = path.stem[:18]
    return SpriteCharacter(
        key=f"custom:{path.name}",
        name=short_name,
        is_builtin=False,
        is_pixel_art=is_pixel_art,
        frames=surfaces,
        state_map={"idle": surfaces[0]},
        frame_durations=durations,
    )


def load_all_builtin_characters(sprites_dir: Path, target_size: int = 192) -> List[SpriteCharacter]:
    generate_all_sprites(sprites_dir, force=False)
    return [load_builtin_character(k, sprites_dir, target_size) for k in CHARACTER_BUILDERS]
