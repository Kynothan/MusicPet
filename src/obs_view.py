"""Clean UI-free OBS / Chroma Key stage renderer for MusicPet."""

from __future__ import annotations

from typing import Dict, List, Tuple

import pygame

from .audio_engine import AudioFrame, PetAudioSignal
from .pet_animator import PetAnimator
from .settings import AppSettings
from .themes import get_theme
from .ui import truncate_text

OBS_BG_OPTIONS: Tuple[Tuple[str, Tuple[int, int, int]], ...] = (
    ("obs_bg_green", (0, 255, 0)),
    ("obs_bg_blue", (0, 0, 255)),
    ("obs_bg_magenta", (255, 0, 255)),
    ("obs_bg_dark", (14, 15, 30)),
)


def draw_obs_stage(
    screen: pygame.Surface,
    stage_size: Tuple[int, int],
    bg_color: Tuple[int, int, int],
    settings: AppSettings,
    animators: List[PetAnimator],
    audio: AudioFrame,
    fonts: Dict[str, pygame.font.Font],
    toast_text: str,
    toast_timer: float,
) -> List[pygame.Rect]:
    """Render UI-free Chroma Key / OBS Window Capture view and return per-pet hitboxes."""
    w, h = stage_size
    screen.fill(bg_color)
    pet_rects: List[pygame.Rect] = []

    for i, cfg in enumerate(settings.pets):
        sig = audio.pet_signals[i] if i < len(audio.pet_signals) else PetAudioSignal()
        ax = int(cfg.pos_x_rel * w)
        ay = int(cfg.pos_y_rel * h)
        if cfg.visible:
            r = animators[i].draw(
                screen,
                anchor_x=ax,
                ground_y=ay,
                cfg=cfg,
                sig=sig,
                show_effects=settings.show_visualizer,
                transparent_mode=True,
                selected=False,
            )
            pet_rects.append(r)
        else:
            pet_rects.append(pygame.Rect(0, 0, 0, 0))

    # Brief fade-out hint toast only right after entering OBS mode (disappears completely for clean capture)
    if toast_timer > 0.0 and toast_text:
        th = get_theme()
        alpha = min(220, int(220 * min(1.0, toast_timer * 2.0)))
        msg = truncate_text(fonts["small"], toast_text, w - 80)
        tw, th_px = fonts["small"].size(msg)
        toast_surf = pygame.Surface((tw + 24, th_px + 10), pygame.SRCALPHA)
        pygame.draw.rect(toast_surf, (*th.toast_bg, alpha), toast_surf.get_rect(), border_radius=10)
        txt = fonts["small"].render(msg, True, th.text_main)
        toast_surf.blit(txt, (12, 5))
        screen.blit(toast_surf, toast_surf.get_rect(midtop=(w // 2, 16)))

    return pet_rects
