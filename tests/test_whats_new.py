"""Unit and headless UI tests for CHANGELOG.md parsing and the What's New modal."""

from __future__ import annotations

from pathlib import Path

import pygame
import pytest

from src.settings import AppSettings
from src.whats_new import (
    WhatsNewModal,
    clean_markdown_inline,
    parse_changelog,
    select_changelog_sections,
    should_show_whats_new,
)

SAMPLE_CHANGELOG = """# Changelog

## [Unreleased]

### Added
- Unreleased WIP item

## [1.0.14] - 2026-12-20

### Added
- **What's New** modal using `CHANGELOG.md` ([docs](https://example.com))
  - Sub-item detail

### Fixed
- Fixed cross-OS import

## [1.0.13] - 2026-12-20

### Added
- Windows Jump List

## [1.0.12] - 2026-12-20

### Fixed
- Default audio output

[Unreleased]: https://github.com/Kynothan/MusicPet/compare/v1.0.14...HEAD
[1.0.14]: https://github.com/Kynothan/MusicPet/compare/v1.0.13...v1.0.14
"""


def test_clean_markdown_inline() -> None:
    raw = "**Durcissement** `AutoUpdater` via [GitHub](https://github.com) & *SHA-256*"
    assert clean_markdown_inline(raw) == "Durcissement AutoUpdater via GitHub & SHA-256"


def test_parse_changelog_extracts_sections_categories_and_indents() -> None:
    sections = parse_changelog(SAMPLE_CHANGELOG)
    assert [s.version for s in sections] == ["1.0.14", "1.0.13", "1.0.12"]
    assert sections[0].date == "2026-12-20"
    assert sections[0].categories[0][0] == "Added"
    items = sections[0].categories[0][1]
    assert len(items) == 2
    assert items[0].indent == 0
    assert items[0].text == "What's New modal using CHANGELOG.md (docs)"
    assert items[1].indent == 1
    assert items[1].text == "Sub-item detail"

    with_unreleased = parse_changelog(SAMPLE_CHANGELOG, include_unreleased=True)
    assert with_unreleased[0].version == "Unreleased"


def test_parse_real_repo_changelog() -> None:
    repo_changelog = Path(__file__).resolve().parent.parent / "CHANGELOG.md"
    sections = parse_changelog(repo_changelog.read_text(encoding="utf-8"))
    versions = [s.version for s in sections]
    assert "1.0.14" in versions
    assert "1.0.13" in versions
    assert "1.0.0" in versions


@pytest.mark.parametrize(
    ("current", "last_seen", "existed", "expected"),
    [
        ("1.0.14", "", False, False),  # Fresh install: do not show What's New
        ("1.0.14", "", True, True),  # Upgrade from pre-feature version
        ("1.0.14", "1.0.13", True, True),  # Normal upgrade
        ("1.0.14", "1.0.14", True, False),  # Already seen
        ("1.0.14", "1.0.15", True, False),  # Newer already seen
    ],
)
def test_should_show_whats_new(current: str, last_seen: str, existed: bool, expected: bool) -> None:
    assert should_show_whats_new(current, last_seen, settings_existed=existed) is expected


def test_select_changelog_sections_multi_version_jump() -> None:
    sections = parse_changelog(SAMPLE_CHANGELOG)
    missed = select_changelog_sections(sections, current_version="1.0.14", last_seen_version="1.0.12")
    assert [s.version for s in missed] == ["1.0.14", "1.0.13"]

    manual = select_changelog_sections(sections, current_version="1.0.14", last_seen_version="", max_sections=2)
    assert [s.version for s in manual] == ["1.0.14", "1.0.13"]


def test_whats_new_modal_renders_scrolls_and_dismisses(tmp_path: Path) -> None:
    pygame.init()
    cl_path = tmp_path / "CHANGELOG.md"
    cl_path.write_text(SAMPLE_CHANGELOG, encoding="utf-8")

    modal = WhatsNewModal()
    assert modal.open(current_version="1.0.14", last_seen_version="1.0.12", changelog_path=cl_path) is True
    assert modal.is_open is True

    screen = pygame.Surface((680, 620))
    fonts = {
        "title": pygame.font.Font(None, 24),
        "bold": pygame.font.Font(None, 18),
        "small": pygame.font.Font(None, 15),
        "small_bold": pygame.font.Font(None, 15),
    }
    modal.draw(screen, fonts, (0, 0))

    closed = []
    # Scroll event is consumed without closing
    wheel_ev = pygame.event.Event(pygame.MOUSEWHEEL, {"y": -1})
    assert modal.handle_event(wheel_ev, on_close=lambda: closed.append(True)) is True
    assert modal.is_open is True

    # Escape closes and invokes callback
    esc_ev = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_ESCAPE})
    assert modal.handle_event(esc_ev, on_close=lambda: closed.append(True)) is True
    assert modal.is_open is False
    assert closed == [True]


def test_settings_persists_last_seen_version(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    s = AppSettings(last_seen_version="1.0.14")
    s.save(path)
    loaded = AppSettings.load(path)
    assert loaded.last_seen_version == "1.0.14"
