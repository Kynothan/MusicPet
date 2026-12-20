"""Unit tests for PetAnimator spring stability (30-240 FPS) and state transitions."""

from __future__ import annotations

import math

import pygame
import pytest

from src.audio_engine import PetAudioSignal
from src.pet_animator import PetAnimator
from src.settings import PetConfig
from src.sprite_generator import FRAME_NAMES
from src.sprite_loader import SpriteCharacter


def _make_dummy_character() -> SpriteCharacter:
    pygame.init()
    frames = [pygame.Surface((32, 32), pygame.SRCALPHA) for _ in range(6)]
    state_map = dict(zip(FRAME_NAMES, frames, strict=True))
    return SpriteCharacter(
        key="test_pet",
        name="TestPet",
        is_builtin=True,
        is_pixel_art=True,
        frames=frames,
        state_map=state_map,
        frame_durations=[0.1] * len(frames),
    )


@pytest.mark.parametrize("fps", [30, 60, 144, 240])
def test_harmonic_spring_is_numerically_stable_at_max_freq(fps: int) -> None:
    char = _make_dummy_character()
    anim = PetAnimator(char)
    cfg = PetConfig(spring_freq=12.0, spring_damping=1.0, squash_amount=60.0, horizontal_link=150.0, dance_speed=1.5)
    dt = 1.0 / fps

    for step in range(fps * 2):
        peak = step % max(1, fps // 3) == 0
        sig = PetAudioSignal(
            raw_level=0.95 if peak else 0.55,
            energy=0.85 if peak else 0.45,
            peak_hit=peak,
            peak_strength=1.0 if peak else 0.0,
            active=True,
            source_active=True,
        )
        anim.update(dt, cfg, sig, source_active=True, bpm=140.0)
        for val in (anim.y_offset, anim.vy, anim.x_offset, anim.vx, anim.angle, anim.squash, anim.v_squash):
            assert math.isfinite(val), f"Non-finite physics value at {fps} fps step {step}"
        assert abs(anim.squash) < 2.0
        assert abs(anim.y_offset) < 600.0


def test_animator_transitions_idle_groove_hype_and_sleep() -> None:
    char = _make_dummy_character()
    anim = PetAnimator(char)
    cfg = PetConfig()

    # Strong peak triggers hype state
    hype_sig = PetAudioSignal(
        raw_level=1.0, energy=0.9, peak_hit=True, peak_strength=0.95, active=True, source_active=True
    )
    anim.update(1 / 60.0, cfg, hype_sig, source_active=True, bpm=128.0)
    assert anim.state == "hype"

    # Extended silence in this pet's band leads to sleep (> 8 seconds)
    silent_sig = PetAudioSignal(
        raw_level=0.0, energy=0.0, peak_hit=False, peak_strength=0.0, active=False, source_active=True
    )
    for _ in range(600):  # 10 seconds at 60 fps
        anim.update(1 / 60.0, cfg, silent_sig, source_active=True, bpm=0.0)
    assert anim.state == "sleep"


def test_poke_triggers_bounce_and_respects_allow_spin() -> None:
    char = _make_dummy_character()
    anim = PetAnimator(char)
    anim.trigger_pet_poke((255, 100, 200), allow_spin=False)
    assert anim.vy < 0.0
    assert anim.spin_timer == 0.0
    assert len(anim.particles) > 0
