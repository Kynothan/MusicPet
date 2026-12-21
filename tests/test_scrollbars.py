"""Headless tests for clickable / draggable scrollbars in the What's New, Gallery and Audio Source modals."""

from __future__ import annotations

from pathlib import Path

import pygame

from src.audio_engine import AudioDevice
from src.i18n import set_language
from src.settings import AppSettings
from src.sprite_generator import FRAME_NAMES
from src.sprite_loader import SpriteCharacter
from src.themes import set_theme
from src.ui import DeviceDropdown, MascotGallery
from src.whats_new import WhatsNewModal

SAMPLE_CHANGELOG = "# Changelog\n\n## [1.0.14] - 2026-12-20\n\n### Added\n" + "".join(
    f"- Long feature line number {i} with enough words to wrap across the modal body nicely\n" for i in range(120)
)


def _setup() -> None:
    pygame.init()
    set_language("fr")
    set_theme("midnight")


def _fonts() -> dict[str, pygame.font.Font]:
    f = pygame.font.Font(None, 16)
    return {"title": f, "ui": f, "bold": f, "small": f, "small_bold": f}


def _characters(count: int) -> list[SpriteCharacter]:
    frames = [pygame.Surface((32, 32), pygame.SRCALPHA) for _ in range(6)]
    frames[0].fill((255, 120, 190, 255))
    return [
        SpriteCharacter(
            key=f"pet_{i}",
            name=f"Pet {i}",
            is_builtin=True,
            is_pixel_art=True,
            frames=frames,
            state_map=dict(zip(FRAME_NAMES, frames, strict=True)),
            frame_durations=[0.1] * 6,
        )
        for i in range(count)
    ]


def _btn_down(pos: tuple[int, int], button: int = 1) -> pygame.event.Event:
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"button": button, "pos": pos})


def _motion(pos: tuple[int, int]) -> pygame.event.Event:
    return pygame.event.Event(pygame.MOUSEMOTION, {"pos": pos, "rel": (0, 0), "buttons": (1, 0, 0)})


def _btn_up(pos: tuple[int, int]) -> pygame.event.Event:
    return pygame.event.Event(pygame.MOUSEBUTTONUP, {"button": 1, "pos": pos})


def test_whats_new_scrollbar_click_and_drag(tmp_path: Path) -> None:
    _setup()
    cl_path = tmp_path / "CHANGELOG.md"
    cl_path.write_text(SAMPLE_CHANGELOG, encoding="utf-8")
    modal = WhatsNewModal()
    assert modal.open(current_version="1.0.14", last_seen_version="", changelog_path=cl_path)
    screen = pygame.Surface((760, 560))
    modal.draw(screen, _fonts(), (0, 0))
    sb = modal._scrollbar
    assert sb.visible and modal._max_scroll > 0

    closed: list[bool] = []
    on_close = lambda: closed.append(True)  # noqa: E731

    # Single click on the track below the thumb jumps to the end (modal stays open)
    x = sb.track.centerx
    modal.handle_event(_btn_down((x, sb.track.bottom - 6)), on_close=on_close)
    assert modal.scroll_y == modal._max_scroll
    assert modal.is_open and not closed

    # Dragging the thumb back to the top follows the mouse and stops on release
    modal.draw(screen, _fonts(), (0, 0))
    modal.handle_event(_btn_down((x, sb.thumb.top + 4)), on_close=on_close)
    assert sb.dragging
    modal.handle_event(_motion((x, sb.track.top - 30)), on_close=on_close)
    assert modal.scroll_y == 0
    modal.handle_event(_btn_up((x, sb.track.top - 30)), on_close=on_close)
    assert not sb.dragging

    # Dragging to the middle gives an intermediate scroll value
    modal.handle_event(_btn_down((x, sb.thumb.top + 3)), on_close=on_close)
    mid_y = sb.track.top + (sb.track.height - sb.thumb.height) // 2 + 3
    modal.handle_event(_motion((x, mid_y)), on_close=on_close)
    modal.handle_event(_btn_up((x, mid_y)), on_close=on_close)
    assert 0 < modal.scroll_y < modal._max_scroll

    # Clicking inside the content still does not close, clicking outside still closes
    center = (modal._panel_rect.centerx, modal._panel_rect.centery)
    modal.handle_event(_btn_down(center), on_close=on_close)
    assert modal.is_open
    modal.handle_event(_btn_down((3, 3)), on_close=on_close)
    assert not modal.is_open and closed


def test_gallery_scrollbar_click_and_drag_preserves_tile_clicks() -> None:
    _setup()
    screen = pygame.Surface((820, 668))
    fonts = _fonts()
    settings = AppSettings(num_pets=1)
    settings.set_num_pets(1, preserve_existing=False)
    gal = MascotGallery(820, 668)
    gal.open()
    chars = _characters(31)
    gal.draw(
        screen,
        chars,
        [],
        settings.sprite_presets,
        "pet_0",
        "",
        "Pet 1",
        (255, 98, 190),
        fonts["small"],
        fonts["title"],
        (0, 0),
    )
    sb = gal._scrollbar
    assert sb.visible and gal.max_scroll_row > 0

    x = sb.track.centerx
    assert gal.handle_click(
        (x, sb.track.bottom - 6), 1, lambda k: None, lambda i: None, lambda i: None, lambda: None, lambda p: None
    )
    assert gal.scroll_row == gal.max_scroll_row

    gal.draw(
        screen,
        chars,
        [],
        settings.sprite_presets,
        "pet_0",
        "",
        "Pet 1",
        (255, 98, 190),
        fonts["small"],
        fonts["title"],
        (0, 0),
    )
    assert gal.handle_click(
        (x, sb.thumb.top + 4), 1, lambda k: None, lambda i: None, lambda i: None, lambda: None, lambda p: None
    )
    assert gal.handle_mouse_motion((x, sb.track.top - 30))
    gal.handle_mouse_up()
    assert gal.scroll_row == 0 and not sb.dragging

    # A tile click beside the scrollbar still selects the mascot
    gal.draw(
        screen,
        chars,
        [],
        settings.sprite_presets,
        "pet_0",
        "",
        "Pet 1",
        (255, 98, 190),
        fonts["small"],
        fonts["title"],
        (0, 0),
    )
    tile_rect, tile_key = gal.tile_rects[1]
    picked: list[str] = []
    assert gal.handle_click(
        tile_rect.center, 1, picked.append, lambda i: None, lambda i: None, lambda: None, lambda p: None
    )
    assert picked == [tile_key]


def test_audio_source_scrollbar_click_and_drag_preserves_row_clicks() -> None:
    _setup()
    screen = pygame.Surface((820, 668))
    fonts = _fonts()
    settings = AppSettings(num_pets=1)
    settings.set_num_pets(1, preserve_existing=False)
    devices = [
        AudioDevice(index=i, name=f"Speakers {i}", channels=2, sample_rate=48000, is_loopback=True, is_default=(i == 0))
        for i in range(30)
    ]
    dd = DeviceDropdown(820, 668)
    dd.open()
    dd.draw(
        screen,
        "global",
        devices,
        [],
        devices[0],
        False,
        settings.pets,
        0,
        fonts["ui"],
        fonts["title"],
        fonts["small"],
        (0, 0),
    )
    sb = dd._scrollbar
    assert sb.visible and dd.max_scroll > 0

    x = sb.track.centerx
    assert dd.handle_click((x, sb.track.bottom - 6), lambda m: None, lambda i: None, lambda k, o: None, lambda: None)
    assert dd.scroll_offset == dd.max_scroll

    dd.draw(
        screen,
        "global",
        devices,
        [],
        devices[0],
        False,
        settings.pets,
        0,
        fonts["ui"],
        fonts["title"],
        fonts["small"],
        (0, 0),
    )
    assert dd.handle_click((x, sb.thumb.top + 4), lambda m: None, lambda i: None, lambda k, o: None, lambda: None)
    assert dd.handle_mouse_motion((x, sb.track.top - 30))
    dd.handle_mouse_up()
    assert dd.scroll_offset == 0 and not sb.dragging

    # A source row click beside the scrollbar still selects the source
    row_rect, _payload = dd.item_rects[0]
    picked: list[tuple[str, object]] = []
    assert dd.handle_click(
        row_rect.center, lambda m: None, lambda i: None, lambda k, o: picked.append((k, o)), lambda: None
    )
    assert picked and picked[0][0] == "device"


def test_scrollbar_hidden_when_content_fits(tmp_path: Path) -> None:
    _setup()
    cl_path = tmp_path / "CHANGELOG.md"
    cl_path.write_text("# Changelog\n\n## [1.0.14] - 2026-12-20\n\n### Added\n- Short item\n", encoding="utf-8")
    modal = WhatsNewModal()
    assert modal.open(current_version="1.0.14", last_seen_version="", changelog_path=cl_path)
    modal.draw(pygame.Surface((760, 560)), _fonts(), (0, 0))
    assert modal._max_scroll == 0
    assert not modal._scrollbar.visible
