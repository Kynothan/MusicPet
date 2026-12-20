"""Changelog parser and scrollable 'What's New' modal displayed after MusicPet updates."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import pygame

from .i18n import t
from .logging_setup import get_logger
from .paths import get_changelog_path
from .ui import (
    ACCENT_CYAN,
    ACCENT_GOLD,
    ACCENT_MINT,
    ACCENT_PINK,
    PANEL_BG,
    PANEL_BORDER,
    TEXT_MAIN,
    TEXT_MUTED,
    Button,
    draw_close_cross,
    truncate_text,
)
from .version import APP_VERSION, is_newer_version, parse_version

logger = get_logger("whats_new")

_SECTION_RE = re.compile(r"^## \[([^\]]+)\](?:\s*-\s*([^\r\n]+))?\s*$")
_CATEGORY_RE = re.compile(r"^###\s+(.+?)\s*$")
_BULLET_RE = re.compile(r"^(\s*)-\s+(.+?)\s*$")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_MD_BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
_MD_ITALIC_RE = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")
_MD_CODE_RE = re.compile(r"`([^`]+)`")


@dataclass
class ChangelogItem:
    """Single bullet entry in a changelog category."""

    text: str
    indent: int = 0  # 0 = top-level bullet, 1 = nested sub-bullet


@dataclass
class ChangelogSection:
    """Parsed version section from CHANGELOG.md."""

    version: str
    date: str = ""
    categories: List[Tuple[str, List[ChangelogItem]]] = field(default_factory=list)

    @property
    def has_entries(self) -> bool:
        return any(items for _, items in self.categories)


def clean_markdown_inline(text: str) -> str:
    """Strip basic inline Markdown markers so entries render cleanly in Pygame fonts."""
    out = _MD_LINK_RE.sub(r"\1", text)
    out = _MD_BOLD_RE.sub(r"\1", out)
    out = _MD_ITALIC_RE.sub(r"\1", out)
    out = _MD_CODE_RE.sub(r"\1", out)
    return " ".join(out.split())


def parse_changelog(markdown_text: str, *, include_unreleased: bool = False) -> List[ChangelogSection]:
    """Parse Keep-a-Changelog Markdown into structured version sections (newest first)."""
    sections: List[ChangelogSection] = []
    cur_section: Optional[ChangelogSection] = None
    cur_cat_items: Optional[List[ChangelogItem]] = None

    for raw_line in markdown_text.splitlines():
        # Stop at bottom comparison link definitions (`[1.0.14]: https://...`)
        if re.match(r"^\[[^\]]+\]:\s+https?://", raw_line):
            break

        m_sec = _SECTION_RE.match(raw_line.strip())
        if m_sec:
            ver = m_sec.group(1).strip()
            date = (m_sec.group(2) or "").strip()
            if ver.lower() == "unreleased" and not include_unreleased:
                cur_section = None
                cur_cat_items = None
                continue
            cur_section = ChangelogSection(version=ver, date=date)
            sections.append(cur_section)
            cur_cat_items = None
            continue

        if cur_section is None:
            continue

        m_cat = _CATEGORY_RE.match(raw_line.strip())
        if m_cat:
            cat_name = m_cat.group(1).strip()
            cur_cat_items = []
            cur_section.categories.append((cat_name, cur_cat_items))
            continue

        m_bul = _BULLET_RE.match(raw_line)
        if m_bul:
            if cur_cat_items is None:
                cur_cat_items = []
                cur_section.categories.append(("Changed", cur_cat_items))
            indent = 1 if len(m_bul.group(1)) >= 2 else 0
            cleaned = clean_markdown_inline(m_bul.group(2))
            if cleaned:
                cur_cat_items.append(ChangelogItem(text=cleaned, indent=indent))

    return [sec for sec in sections if sec.has_entries]


def should_show_whats_new(
    current_version: str,
    last_seen_version: str,
    *,
    settings_existed: bool,
) -> bool:
    """Return True when the user upgraded from an earlier version and should see What's New."""
    if not settings_existed:
        return False
    prev = last_seen_version.strip()
    if not prev:
        return True
    return is_newer_version(current_version, prev)


def select_changelog_sections(
    sections: List[ChangelogSection],
    current_version: str,
    last_seen_version: str = "",
    *,
    max_sections: int = 4,
) -> List[ChangelogSection]:
    """Select the relevant changelog sections to display for an update or manual browse."""
    if not sections:
        return []

    cur_tuple = parse_version(current_version)
    prev = last_seen_version.strip()

    if prev and is_newer_version(current_version, prev):
        missed = [
            sec
            for sec in sections
            if sec.version.lower() != "unreleased"
            and is_newer_version(sec.version, prev)
            and parse_version(sec.version) <= cur_tuple
        ]
        if missed:
            return missed[:max_sections]

    # Prefer matching current_version first, otherwise the latest sections in CHANGELOG.md
    matching = [sec for sec in sections if parse_version(sec.version) <= cur_tuple]
    chosen = matching if matching else sections
    return chosen[:max_sections]


def load_changelog_sections(
    current_version: str = APP_VERSION,
    last_seen_version: str = "",
    *,
    changelog_path: Optional[Path] = None,
    max_sections: int = 4,
    include_unreleased: bool = False,
) -> List[ChangelogSection]:
    """Read and select changelog entries from disk safely (dev and PyInstaller frozen)."""
    path = changelog_path if changelog_path is not None else get_changelog_path()
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        logger.debug("CHANGELOG.md not readable at %s", path, exc_info=True)
        return []
    parsed = parse_changelog(text, include_unreleased=include_unreleased)
    return select_changelog_sections(parsed, current_version, last_seen_version, max_sections=max_sections)


def _category_style(raw_cat: str) -> Tuple[str, Tuple[int, int, int]]:
    low = raw_cat.strip().lower()
    if low.startswith("add"):
        return (t("whats_new_cat_added"), ACCENT_MINT)
    if low.startswith("fix"):
        return (t("whats_new_cat_fixed"), ACCENT_GOLD)
    if low.startswith("chang"):
        return (t("whats_new_cat_changed"), ACCENT_CYAN)
    if low.startswith("sec"):
        return (t("whats_new_cat_security"), (186, 146, 255))
    if low.startswith("rem"):
        return (t("whats_new_cat_removed"), ACCENT_PINK)
    return (raw_cat, ACCENT_CYAN)


def _wrap_text(font: pygame.font.Font, text: str, max_width: int) -> List[str]:
    """Word-wrap text cleanly to fit inside `max_width` pixels."""
    if max_width <= 30 or font.size(text)[0] <= max_width:
        return [text]
    words = text.split()
    lines: List[str] = []
    cur = ""
    for word in words:
        cand = f"{cur} {word}" if cur else word
        if font.size(cand)[0] <= max_width:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            if font.size(word)[0] > max_width:
                lines.append(truncate_text(font, word, max_width))
                cur = ""
            else:
                cur = word
    if cur:
        lines.append(cur)
    return lines or [text]


class WhatsNewModal:
    """Scrollable in-app modal displaying CHANGELOG.md entries after an update or on demand."""

    def __init__(self) -> None:
        self.is_open: bool = False
        self.sections: List[ChangelogSection] = []
        self.scroll_y: int = 0
        self._max_scroll: int = 0
        self._panel_rect = pygame.Rect(0, 0, 0, 0)
        self._close_rect = pygame.Rect(0, 0, 0, 0)
        self._btn_ok = Button(pygame.Rect(0, 0, 0, 0), "")
        self._btn_github = Button(pygame.Rect(0, 0, 0, 0), "")

    def open(
        self,
        current_version: str = APP_VERSION,
        last_seen_version: str = "",
        *,
        changelog_path: Optional[Path] = None,
        max_sections: int = 4,
    ) -> bool:
        """Load relevant changelog sections and open the modal. Returns False if nothing to show."""
        secs = load_changelog_sections(
            current_version=current_version,
            last_seen_version=last_seen_version,
            changelog_path=changelog_path,
            max_sections=max_sections,
        )
        if not secs:
            secs = load_changelog_sections(
                current_version=current_version,
                last_seen_version="",
                changelog_path=changelog_path,
                max_sections=max_sections,
                include_unreleased=True,
            )
        if not secs:
            return False
        self.sections = secs
        self.scroll_y = 0
        self._max_scroll = 0
        self.is_open = True
        return True

    def close(self) -> None:
        self.is_open = False

    def handle_scroll(self, delta_y: int) -> None:
        self.scroll_y = max(0, min(self._max_scroll, self.scroll_y - delta_y * 34))

    def handle_event(
        self,
        event: pygame.event.Event,
        *,
        on_close: Callable[[], None],
        on_open_releases: Optional[Callable[[], None]] = None,
    ) -> bool:
        """Consume input events while the modal is open."""
        if not self.is_open:
            return False

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER):
                self.close()
                on_close()
            elif event.key == pygame.K_DOWN:
                self.handle_scroll(-1)
            elif event.key == pygame.K_UP:
                self.handle_scroll(1)
            elif event.key == pygame.K_PAGEDOWN:
                self.handle_scroll(-5)
            elif event.key == pygame.K_PAGEUP:
                self.handle_scroll(5)
            return True

        if event.type == pygame.MOUSEWHEEL:
            self.handle_scroll(event.y)
            return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self._btn_github.hit(pos) and on_open_releases is not None:
                on_open_releases()
                return True
            if self._btn_ok.hit(pos) or self._close_rect.collidepoint(pos) or not self._panel_rect.collidepoint(pos):
                self.close()
                on_close()
                return True
            return True

        return True

    def draw(
        self,
        surface: pygame.Surface,
        fonts: Dict[str, pygame.font.Font],
        mouse_pos: Tuple[int, int],
    ) -> None:
        if not self.is_open:
            return

        w, h = surface.get_size()
        f_title = fonts["title"]
        f_bold = fonts["bold"]
        f_sm = fonts["small"]
        f_sm_b = fonts["small_bold"]

        # Dimmed backdrop
        dim = pygame.Surface((w, h), pygame.SRCALPHA)
        dim.fill((8, 10, 22, 185))
        surface.blit(dim, (0, 0))

        panel_w = min(650, max(440, w - 56))
        panel_h = min(520, max(360, h - 60))
        panel = pygame.Rect((w - panel_w) // 2, (h - panel_h) // 2, panel_w, panel_h)
        self._panel_rect = panel

        pygame.draw.rect(surface, PANEL_BG, panel, border_radius=16)
        pygame.draw.rect(surface, ACCENT_CYAN, panel, width=2, border_radius=16)

        # Header
        top_ver = self.sections[0].version if self.sections else APP_VERSION
        hdr_text = t("whats_new_title", ver=top_ver)
        hdr_surf = f_title.render(truncate_text(f_title, hdr_text, panel.width - 76), True, TEXT_MAIN)
        surface.blit(hdr_surf, (panel.left + 22, panel.top + 16))

        sub_text = t("whats_new_subtitle")
        sub_surf = f_sm.render(sub_text, True, TEXT_MUTED)
        surface.blit(sub_surf, (panel.left + 22, panel.top + 43))

        self._close_rect = pygame.Rect(panel.right - 44, panel.top + 14, 28, 28)
        draw_close_cross(surface, self._close_rect, hovered=self._close_rect.collidepoint(mouse_pos))

        div_y = panel.top + 66
        pygame.draw.line(surface, PANEL_BORDER, (panel.left + 18, div_y), (panel.right - 18, div_y), 1)

        # Scrollable content area
        footer_h = 54
        body_rect = pygame.Rect(panel.left + 18, div_y + 10, panel.width - 42, panel.bottom - footer_h - div_y - 14)

        # Render inside clipped viewport
        prev_clip = surface.get_clip()
        surface.set_clip(body_rect)

        y = body_rect.top - self.scroll_y
        content_left = body_rect.left + 4
        content_w = body_rect.width - 14

        for sec_idx, sec in enumerate(self.sections):
            if sec_idx > 0:
                y += 8
                pygame.draw.line(surface, (42, 46, 76), (content_left, y), (content_left + content_w, y), 1)
                y += 12

            # Version badge pill + release date
            ver_label = f"v{sec.version}" if sec.version.lower() != "unreleased" else sec.version
            badge_w = max(58, f_sm_b.size(ver_label)[0] + 18)
            badge_r = pygame.Rect(content_left, y, badge_w, 22)
            pygame.draw.rect(surface, (38, 44, 78), badge_r, border_radius=8)
            pygame.draw.rect(surface, ACCENT_CYAN, badge_r, width=1, border_radius=8)
            v_surf = f_sm_b.render(ver_label, True, ACCENT_CYAN)
            surface.blit(v_surf, v_surf.get_rect(center=badge_r.center))

            if sec.date:
                d_surf = f_sm.render(sec.date, True, TEXT_MUTED)
                surface.blit(d_surf, (badge_r.right + 10, y + 4))
            y += 29

            for cat_name, items in sec.categories:
                cat_label, cat_col = _category_style(cat_name)
                cat_surf = f_sm_b.render(cat_label, True, cat_col)
                surface.blit(cat_surf, (content_left + 4, y))
                y += 20

                for item in items:
                    indent_px = 18 if item.indent else 6
                    bullet_x = content_left + indent_px
                    text_x = bullet_x + 12
                    wrap_w = max(80, content_w - (text_x - content_left))
                    wrapped = _wrap_text(f_sm, item.text, wrap_w)
                    for line_i, line in enumerate(wrapped):
                        if body_rect.top - 24 <= y <= body_rect.bottom + 4:
                            if line_i == 0:
                                sym = "◦" if item.indent else "•"
                                b_surf = f_sm_b.render(sym, True, cat_col)
                                surface.blit(b_surf, (bullet_x, y))
                            t_surf = f_sm.render(line, True, TEXT_MAIN if not item.indent else TEXT_MUTED)
                            surface.blit(t_surf, (text_x, y))
                        y += 18
                    y += 3
                y += 6

        surface.set_clip(prev_clip)

        total_h = (y + self.scroll_y) - body_rect.top
        self._max_scroll = max(0, total_h - body_rect.height)
        self.scroll_y = max(0, min(self._max_scroll, self.scroll_y))

        # Subtle scrollbar when content exceeds viewport
        if self._max_scroll > 0:
            sb_x = panel.right - 16
            sb_track = pygame.Rect(sb_x, body_rect.top, 5, body_rect.height)
            pygame.draw.rect(surface, (36, 38, 66), sb_track, border_radius=3)
            ratio = body_rect.height / float(max(1, total_h))
            thumb_h = max(28, int(body_rect.height * ratio))
            thumb_y = body_rect.top + int((body_rect.height - thumb_h) * (self.scroll_y / float(self._max_scroll)))
            pygame.draw.rect(surface, ACCENT_CYAN, (sb_x, thumb_y, 5, thumb_h), border_radius=3)

        # Footer divider + action buttons
        foot_y = panel.bottom - footer_h
        pygame.draw.line(surface, PANEL_BORDER, (panel.left + 18, foot_y), (panel.right - 18, foot_y), 1)

        gh_lbl = t("whats_new_github")
        gh_w = max(116, f_sm_b.size(gh_lbl)[0] + 24)
        self._btn_github = Button(pygame.Rect(panel.left + 20, foot_y + 12, gh_w, 30), gh_lbl)
        self._btn_github.draw(surface, f_sm_b, mouse_pos)

        ok_lbl = t("whats_new_ok")
        ok_w = max(108, f_bold.size(ok_lbl)[0] + 28)
        self._btn_ok = Button(
            pygame.Rect(panel.right - 20 - ok_w, foot_y + 11, ok_w, 32),
            ok_lbl,
            active=True,
        )
        self._btn_ok.draw(surface, f_bold, mouse_pos)
