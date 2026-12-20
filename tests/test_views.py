"""Headless rendering smoke tests for OBS view and Stage badge helpers."""

from __future__ import annotations

import pygame

from src.audio_engine import AudioFrame, PetAudioSignal
from src.obs_view import OBS_BG_OPTIONS, draw_obs_stage
from src.pet_animator import PetAnimator
from src.settings import AppSettings, PetConfig
from src.sprite_generator import FRAME_NAMES
from src.sprite_loader import SpriteCharacter
from src.stage_view import draw_pet_badge


def _dummy_animator() -> PetAnimator:
    frames = [pygame.Surface((32, 32), pygame.SRCALPHA) for _ in range(6)]
    frames[0].fill((255, 100, 180, 255))
    char = SpriteCharacter(
        key="test_pet",
        name="TestPet",
        is_builtin=True,
        is_pixel_art=True,
        frames=frames,
        state_map=dict(zip(FRAME_NAMES, frames, strict=True)),
        frame_durations=[0.1] * 6,
    )
    return PetAnimator(char)


def test_draw_obs_stage_renders_visible_and_hidden_pets() -> None:
    pygame.init()
    screen = pygame.Surface((640, 480))
    fonts = {"small": pygame.font.Font(None, 16)}
    settings = AppSettings(num_pets=2)
    settings.set_num_pets(2, preserve_existing=False)
    settings.pets[1].visible = False
    animators = [_dummy_animator(), _dummy_animator()]
    audio = AudioFrame(pet_signals=[PetAudioSignal(energy=0.6, active=True), PetAudioSignal()])

    _, bg_col = OBS_BG_OPTIONS[0]
    rects = draw_obs_stage(
        screen,
        (640, 480),
        bg_col,
        settings,
        animators,
        audio,
        fonts,
        toast_text="OBS Green",
        toast_timer=1.5,
    )
    assert len(rects) == 2
    assert rects[0].width > 0 and rects[0].height > 0
    assert rects[1] == pygame.Rect(0, 0, 0, 0)


def test_draw_pet_badge_global_and_per_pet_modes() -> None:
    pygame.init()
    screen = pygame.Surface((400, 200))
    font = pygame.font.Font(None, 16)
    cfg = PetConfig(name="Basses", source_label="[Fenêtre] Spotify")
    sig = PetAudioSignal(energy=0.75, active=True)

    r1 = draw_pet_badge(screen, cfg, 150, 80, sig, selected=True, num_pets=3, audio_mode="global", font_small_bold=font)
    r2 = draw_pet_badge(
        screen, cfg, 250, 80, sig, selected=False, num_pets=5, audio_mode="per_pet", font_small_bold=font
    )
    assert r1.width == 112 and r1.height == 32
    assert r2.width == 94 and r2.height == 32
