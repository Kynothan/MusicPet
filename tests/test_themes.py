"""Headless tests for MusicPet graphical themes, UI rendering, Settings persistence, and Desktop Mode effects."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

import numpy as np
import pygame

from src.audio_engine import AudioFrame, PetAudioSignal
from src.i18n import set_language, t
from src.pet_animator import PetAnimator
from src.settings import AppSettings
from src.settings_ui import SettingsPage
from src.sprite_generator import FRAME_NAMES
from src.sprite_loader import SpriteCharacter
from src.stage_view import draw_pet_badge
from src.themes import (
    DEFAULT_THEME_KEY,
    THEME_ORDER,
    THEMES,
    get_pet_ui_color,
    get_theme,
    get_theme_by_key,
    is_valid_theme,
    next_theme_key,
    set_theme,
)
from src.ui import Button, DeviceDropdown, MascotGallery, StageBackground, draw_close_cross
from src.whats_new import WhatsNewModal


def _make_animator() -> PetAnimator:
    frames = [pygame.Surface((32, 32), pygame.SRCALPHA) for _ in range(6)]
    frames[0].fill((255, 120, 190, 255))
    char = SpriteCharacter(
        key="theme_test_pet",
        name="ThemePet",
        is_builtin=True,
        is_pixel_art=True,
        frames=frames,
        state_map=dict(zip(FRAME_NAMES, frames, strict=True)),
        frame_durations=[0.1] * 6,
    )
    return PetAnimator(char)


def _make_fonts() -> dict[str, pygame.font.Font]:
    f = pygame.font.Font(None, 16)
    return {"title": f, "ui": f, "bold": f, "small": f, "small_bold": f}


def test_theme_registry_and_cycling() -> None:
    assert DEFAULT_THEME_KEY == "midnight"
    assert len(THEME_ORDER) == 8
    assert set(THEME_ORDER) == set(THEMES.keys())
    assert is_valid_theme("cyberpunk")
    assert is_valid_theme("minimal_dark")
    assert is_valid_theme("win95")
    assert get_theme_by_key("win95").retro_bevel is True
    assert get_theme_by_key("minimal_dark").retro_bevel is False
    assert not is_valid_theme("does_not_exist")
    assert get_theme_by_key("invalid").key == DEFAULT_THEME_KEY

    cur = THEME_ORDER[0]
    visited = [cur]
    for _ in range(len(THEME_ORDER) - 1):
        cur = next_theme_key(cur)
        visited.append(cur)
    assert visited == list(THEME_ORDER)
    assert next_theme_key(cur) == THEME_ORDER[0]
    assert next_theme_key("unknown") == THEME_ORDER[0]

    try:
        raw = (255, 98, 190)
        set_theme("midnight")
        assert get_pet_ui_color(0, raw) == raw
        set_theme("minimal_dark")
        assert get_pet_ui_color(0, raw) != raw
        set_theme("win95")
        assert get_pet_ui_color(0, raw) == (0, 0, 128)
        for key in THEME_ORDER:
            th = set_theme(key)
            assert get_theme().key == key
            assert th.key == key
            for lang in ("fr", "en"):
                set_language(lang)
                assert t(th.name_key) != th.name_key
                assert t(th.short_name_key) != th.short_name_key
    finally:
        set_theme(DEFAULT_THEME_KEY)


def test_settings_theme_persistence_and_sanitization(tmp_path: Path) -> None:
    cfg_path = tmp_path / "settings.json"
    s = AppSettings(theme="sakura")
    s.save(cfg_path)

    loaded = AppSettings.load(cfg_path)
    assert loaded.theme == "sakura"

    bad = AppSettings(theme="nonexistent_theme")
    bad.sanitize()
    assert bad.theme == DEFAULT_THEME_KEY


def test_all_themes_render_ui_and_bureau_effects_headless() -> None:
    pygame.init()
    fonts = _make_fonts()
    screen = pygame.Surface((820, 668))
    bureau_surf = pygame.Surface((360, 380), pygame.SRCALPHA)
    audio = AudioFrame(
        bass=0.7,
        volume=0.65,
        beat=True,
        bpm=124.0,
        spectrum=np.linspace(0.1, 0.9, 24, dtype=np.float32),
        eq_spectrum=np.linspace(0.1, 0.9, 72, dtype=np.float32),
        pet_signals=[PetAudioSignal(energy=0.8, raw_level=0.85, active=True, peak_hit=True, peak_strength=0.9)],
    )
    settings = AppSettings(num_pets=1)
    settings.set_num_pets(1, preserve_existing=False)
    pet_cfg = settings.pets[0]
    anim = _make_animator()
    bg = StageBackground(820, 668)
    settings_page = SettingsPage()
    dd = DeviceDropdown(820, 668)
    dd.open()
    gal = MascotGallery(820, 668)
    gal.open()
    wn = WhatsNewModal()
    wn.open(current_version="1.0.15", last_seen_version="1.0.14")

    try:
        raw = (255, 98, 190)
        set_theme("midnight")
        assert get_pet_ui_color(0, raw) == raw
        set_theme("minimal_dark")
        assert get_pet_ui_color(0, raw) != raw
        set_theme("win95")
        assert get_pet_ui_color(0, raw) == (0, 0, 128)
        for key in THEME_ORDER:
            set_theme(key)
            settings.theme = key
            th = get_theme()

            # Stage backdrop + badge + buttons + modals
            bg.draw(screen, audio, beat_flash=0.8, ground_y=360, show_visualizer=True)
            draw_pet_badge(screen, pet_cfg, 200, 380, audio.pet_signals[0], True, 1, "global", fonts["small_bold"])
            btn = Button(pygame.Rect(10, 10, 100, 30), "Test", active=True)
            btn.draw(screen, fonts["bold"], (20, 20))
            draw_close_cross(screen, pygame.Rect(120, 10, 28, 28), hovered=True)
            dd.draw(
                screen,
                "global",
                [],
                [],
                None,
                True,
                settings.pets,
                0,
                fonts["ui"],
                fonts["title"],
                fonts["small"],
                (0, 0),
            )
            gal.draw(
                screen,
                [anim.character] if anim.character else [],
                [],
                settings.sprite_presets,
                "theme_test_pet",
                "",
                "Pet 1",
                pet_cfg.color,
                fonts["small"],
                fonts["title"],
                (0, 0),
            )
            wn.draw(screen, fonts, (0, 0))

            # Settings page with theme dropdown open + Help modal
            settings_page.theme_dropdown_open = True
            settings_page.draw(
                screen,
                0.016,
                settings,
                0,
                audio.pet_signals[0],
                "ThemePet",
                fonts,
                pet_animator=anim,
                spectrum=audio.eq_spectrum,
            )
            assert len(settings_page._theme_item_rects) == len(THEME_ORDER)
            settings_page.theme_dropdown_open = False
            settings_page.info_open = True
            settings_page.draw(
                screen,
                0.016,
                settings,
                0,
                audio.pet_signals[0],
                "ThemePet",
                fonts,
                pet_animator=anim,
                spectrum=audio.eq_spectrum,
            )
            settings_page.info_open = False

            # Desktop Mode (Mode Bureau) transparent rendering with themed effects + signature particles
            bureau_surf.fill((0, 0, 0, 0))
            anim.trigger_pet_poke(pet_cfg.color, allow_spin=True)
            if th.signature_particle:
                anim._spawn_particle(th.signature_particle, pet_cfg.color)
            anim.update(0.016, pet_cfg, audio.pet_signals[0], source_active=True, bpm=124.0)
            rect = anim.draw(
                bureau_surf,
                anchor_x=180,
                ground_y=354,
                cfg=pet_cfg,
                sig=audio.pet_signals[0],
                show_effects=True,
                transparent_mode=True,
                selected=False,
                bureau_rings=True,
            )
            assert rect.width > 0 and rect.height > 0
            # Verify pixels were drawn onto the per-pixel alpha Bureau surface
            assert bureau_surf.get_bounding_rect().width > 0
    finally:
        set_theme(DEFAULT_THEME_KEY)


def test_bureau_mode_draws_no_floor_ornament_under_pet() -> None:
    """Desktop Mode draws only the floating pet (+ soft aura behind it), never a floor ornament or waveform under it."""
    pygame.init()
    settings = AppSettings(num_pets=1)
    settings.set_num_pets(1, preserve_existing=False)
    pet_cfg = settings.pets[0]
    sig = PetAudioSignal(energy=0.6, raw_level=0.6, active=True, peak_hit=False, peak_strength=0.0)
    ground_y = 354
    try:
        for key in THEME_ORDER:
            set_theme(key)
            anim = _make_animator()
            surf = pygame.Surface((360, 380), pygame.SRCALPHA)
            surf.fill((0, 0, 0, 0))
            anim.draw(
                surf,
                anchor_x=180,
                ground_y=ground_y,
                cfg=pet_cfg,
                sig=sig,
                show_effects=True,
                transparent_mode=True,
                selected=False,
                bureau_rings=True,
            )
            # Nothing may be drawn under the pet's feet (floor bar, waveform ticks, ellipse, pedestal...)
            below = surf.subsurface((0, ground_y + 6, 360, 380 - ground_y - 6))
            assert below.get_bounding_rect().width == 0, f"floor ornament leaked in Bureau mode for theme {key}"
            assert surf.get_bounding_rect().width > 0
    finally:
        set_theme(DEFAULT_THEME_KEY)


def test_settings_page_theme_dropdown_click_triggers_callback() -> None:
    pygame.init()
    fonts = _make_fonts()
    screen = pygame.Surface((820, 668))
    settings = AppSettings(num_pets=1, theme="midnight")
    settings.set_num_pets(1, preserve_existing=False)
    page = SettingsPage()
    page.draw(screen, 0.016, settings, 0, PetAudioSignal(), "Neko", fonts)

    chosen: list[str] = []
    callbacks: dict[str, Callable[..., Any]] = {
        "on_set_theme": lambda k: chosen.append(k),
        "on_settings_changed": lambda: None,
    }
    # Step 1: click trigger to open the dropdown list
    ev_open = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": page._theme_dropdown_rect.center, "button": 1})
    assert page.handle_event(ev_open, settings, 0, callbacks) is True
    assert page.theme_dropdown_open is True

    # Redraw so dropdown option rects are computed
    page.draw(screen, 0.016, settings, 0, PetAudioSignal(), "Neko", fonts)
    cyber_rect = next(r for key, r in page._theme_item_rects if key == "cyberpunk")

    # Step 2: click option to select theme and auto-close dropdown
    ev_pick = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": cyber_rect.center, "button": 1})
    assert page.handle_event(ev_pick, settings, 0, callbacks) is True
    assert chosen == ["cyberpunk"]
    assert page.theme_dropdown_open is False


def test_settings_global_toggles_idle_walk_and_bureau_shockwave_clickable() -> None:
    """Both all-pets behaviour toggles are rendered inside the global card and dispatch their callbacks."""
    pygame.init()
    fonts = _make_fonts()
    screen = pygame.Surface((820, 668))
    settings = AppSettings(num_pets=2)
    settings.set_num_pets(2, preserve_existing=False)
    page = SettingsPage()
    page.draw(screen, 0.016, settings, 0, PetAudioSignal(), "Neko", fonts)

    fired: list[str] = []
    callbacks: dict[str, Callable[..., Any]] = {
        "on_toggle_idle_walk": lambda: fired.append("idle_walk"),
        "on_toggle_bureau_shockwave": lambda: fired.append("bureau_shockwave"),
        "on_settings_changed": lambda: None,
        "on_set_theme": lambda k: None,
    }
    for attr, expected in (("_btn_idle_walk", "idle_walk"), ("_btn_bureau_rings", "bureau_shockwave")):
        btn = getattr(page, attr)
        assert btn.rect.width > 0 and btn.enabled
        assert btn.rect.right <= 800  # stays inside the global card
        ev = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": btn.rect.center, "button": 1})
        assert page.handle_event(ev, settings, 0, callbacks) is True
        assert fired[-1] == expected
    # New row did not push the theme row / pet tabs off the global card
    assert page._theme_dropdown_rect.top >= 150
    assert page._theme_dropdown_rect.bottom <= page._pet_tabs[0][1].rect.top - 4
