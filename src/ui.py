"""Modern lo-fi dark UI components, spectrum visualizer, and audio device dropdown for MusicPet."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np
import pygame

from .audio_engine import AudioDevice, AudioFrame
from .sprite_loader import SpriteCharacter

# Color theme (midnight synth / lo-fi studio)
BG_TOP = (15, 16, 30)
BG_BOTTOM = (26, 22, 46)
PANEL_BG = (24, 25, 44)
PANEL_BORDER = (56, 58, 92)
BTN_BG = (36, 38, 66)
BTN_HOVER = (50, 54, 92)
BTN_ACTIVE = (92, 74, 212)
BTN_ACTIVE_BORDER = (138, 122, 255)
TEXT_MAIN = (242, 244, 255)
TEXT_MUTED = (156, 162, 198)
ACCENT_CYAN = (76, 238, 250)
ACCENT_PINK = (255, 98, 190)
ACCENT_GOLD = (255, 216, 92)
ACCENT_MINT = (104, 248, 174)


def lerp_color(c1: Tuple[int, int, int], c2: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def truncate_text(font: pygame.font.Font, text: str, max_width: int) -> str:
    if font.size(text)[0] <= max_width:
        return text
    ellipsis = "..."
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if font.size(text[:mid] + ellipsis)[0] <= max_width:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo] + ellipsis


@dataclass
class Button:
    rect: pygame.Rect
    label: str
    active: bool = False
    accent: Optional[Tuple[int, int, int]] = None
    enabled: bool = True

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, mouse_pos: Tuple[int, int]) -> None:
        hovered = self.enabled and self.rect.collidepoint(mouse_pos)
        if self.active:
            bg = self.accent if self.accent else BTN_ACTIVE
            border = BTN_ACTIVE_BORDER if not self.accent else lerp_color(self.accent, (255, 255, 255), 0.35)
        elif hovered:
            bg = BTN_HOVER
            border = (96, 102, 156)
        else:
            bg = BTN_BG
            border = PANEL_BORDER

        pygame.draw.rect(surface, bg, self.rect, border_radius=9)
        pygame.draw.rect(surface, border, self.rect, width=1, border_radius=9)

        label_str = truncate_text(font, self.label, self.rect.width - 14)
        txt_col = TEXT_MAIN if self.enabled else TEXT_MUTED
        txt = font.render(label_str, True, txt_col)
        surface.blit(txt, txt.get_rect(center=self.rect.center))

    def hit(self, pos: Tuple[int, int]) -> bool:
        return self.enabled and self.rect.collidepoint(pos)


class SensitivitySlider:
    """Horizontal slider for audio reactivity gain (0.3x - 3.0x)."""

    def __init__(self, rect: pygame.Rect, min_val: float = 0.3, max_val: float = 3.0, value: float = 1.0) -> None:
        self.rect = rect
        self.min_val = min_val
        self.max_val = max_val
        self.value = value
        self.dragging = False

    def _set_from_x(self, x: int) -> None:
        t = (x - self.rect.left) / max(1, self.rect.width)
        t = max(0.0, min(1.0, t))
        self.value = round(self.min_val + t * (self.max_val - self.min_val), 2)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            hit_rect = self.rect.inflate(14, 18)
            if hit_rect.collidepoint(event.pos):
                self.dragging = True
                self._set_from_x(event.pos[0])
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging:
                self.dragging = False
                return True
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._set_from_x(event.pos[0])
            return True
        return False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        t = (self.value - self.min_val) / max(0.001, (self.max_val - self.min_val))
        cy = self.rect.centery
        # Track background
        track = pygame.Rect(self.rect.left, cy - 3, self.rect.width, 6)
        pygame.draw.rect(surface, (42, 44, 72), track, border_radius=3)
        # Filled portion
        fill_w = max(4, int(self.rect.width * t))
        fill_rect = pygame.Rect(self.rect.left, cy - 3, fill_w, 6)
        pygame.draw.rect(surface, ACCENT_CYAN, fill_rect, border_radius=3)
        # Thumb
        knob_x = int(self.rect.left + self.rect.width * t)
        pygame.draw.circle(surface, (245, 248, 255), (knob_x, cy), 8)
        pygame.draw.circle(surface, ACCENT_CYAN, (knob_x, cy), 8, width=2)


class StageBackground:
    """Pre-rendered gradient background with dynamic beat-reactive glow and equalizer bars."""

    def __init__(self, width: int, height: int) -> None:
        self.width = 0
        self.height = 0
        self.grad = pygame.Surface((1, 1))
        self.resize(width, height)

    def resize(self, width: int, height: int) -> None:
        if width == self.width and height == self.height:
            return
        self.width = max(1, width)
        self.height = max(1, height)
        self.grad = pygame.Surface((self.width, self.height))
        for y in range(self.height):
            col = lerp_color(BG_TOP, BG_BOTTOM, y / max(1, self.height - 1))
            pygame.draw.line(self.grad, col, (0, y), (self.width, y))

    def draw(
        self,
        surface: pygame.Surface,
        audio: AudioFrame,
        beat_flash: float,
        ground_y: int,
        show_visualizer: bool,
    ) -> None:
        surface.blit(self.grad, (0, 0))

        # Soft reactive ambient halo behind the sprite
        glow_radius = int(115 + audio.bass * 55 + beat_flash * 28)
        glow_alpha = int(28 + audio.volume * 38 + beat_flash * 42)
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        glow_col = lerp_color((92, 74, 224), ACCENT_PINK, min(1.0, audio.bass * 0.8 + beat_flash * 0.4))
        for i in range(4, 0, -1):
            r = int(glow_radius * (i / 4.0))
            a = int(glow_alpha * (1.0 - (i - 1) * 0.22))
            pygame.draw.circle(glow_surf, (*glow_col, max(0, min(120, a))), (glow_radius, glow_radius), r)
        surface.blit(glow_surf, (self.width // 2 - glow_radius, ground_y - 95 - glow_radius))

        # Subtle stage floor horizon line
        floor_col = lerp_color((56, 58, 96), ACCENT_CYAN, beat_flash * 0.55)
        pygame.draw.line(surface, floor_col, (34, ground_y + 6), (self.width - 34, ground_y + 6), 2)

        if not show_visualizer:
            return

        # 24-bar lo-fi frequency visualizer colored by band: Pink (Bass) -> Gold (Mid) -> Mint/Cyan (High)
        spec: np.ndarray = audio.spectrum
        n = len(spec)
        if n == 0:
            return
        total_w = self.width - 76
        gap = 5
        bar_w = max(6, (total_w - gap * (n - 1)) // n)
        start_x = (self.width - (bar_w * n + gap * (n - 1))) // 2
        max_h = 128

        bar_layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for i, val in enumerate(spec):
            t = i / max(1, n - 1)
            if t < 0.5:
                col = lerp_color(ACCENT_PINK, ACCENT_GOLD, t * 2.0)
            else:
                col = lerp_color(ACCENT_GOLD, ACCENT_MINT, (t - 0.5) * 2.0)
            h = max(4, int(float(val) * max_h))
            x = start_x + i * (bar_w + gap)
            y = ground_y + 4 - h
            alpha = int(72 + float(val) * 145)
            pygame.draw.rect(bar_layer, (*col, alpha), (x, y, bar_w, h), border_radius=4)
            # Subtle reflection below floor
            refl_h = max(2, int(h * 0.22))
            pygame.draw.rect(bar_layer, (*col, int(alpha * 0.22)), (x, ground_y + 8, bar_w, refl_h), border_radius=3)
        surface.blit(bar_layer, (0, 0))


class DeviceDropdown:
    """Clean modal overlay menu to select any Windows WASAPI loopback or input device."""

    def __init__(self, width: int, height: int) -> None:
        self.is_open = False
        self.width = width
        self.height = height
        self.item_rects: List[Tuple[pygame.Rect, Optional[AudioDevice]]] = []
        self.panel_rect = pygame.Rect(34, 86, width - 68, 324)

    def open(self) -> None:
        self.is_open = True

    def close(self) -> None:
        self.is_open = False

    def draw(
        self,
        surface: pygame.Surface,
        devices: List[AudioDevice],
        current_device: Optional[AudioDevice],
        demo_mode: bool,
        font: pygame.font.Font,
        title_font: pygame.font.Font,
        mouse_pos: Tuple[int, int],
    ) -> None:
        if not self.is_open:
            return

        self.width, self.height = surface.get_size()
        # Dim stage behind menu
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((6, 6, 14, 175))
        surface.blit(dim, (0, 0))

        # Items: Demo mode + all discovered devices
        row_h = 34
        visible_count = min(8, len(devices) + 1)
        panel_h = 54 + visible_count * (row_h + 6) + 10
        self.panel_rect = pygame.Rect(34, max(62, (self.height - panel_h) // 2 - 20), self.width - 68, panel_h)

        pygame.draw.rect(surface, (26, 28, 50), self.panel_rect, border_radius=14)
        pygame.draw.rect(surface, BTN_ACTIVE_BORDER, self.panel_rect, width=1, border_radius=14)

        hdr = title_font.render("Choisir la source audio", True, TEXT_MAIN)
        surface.blit(hdr, (self.panel_rect.left + 16, self.panel_rect.top + 14))

        hint = font.render("Esc pour fermer", True, TEXT_MUTED)
        surface.blit(hint, (self.panel_rect.right - hint.get_width() - 16, self.panel_rect.top + 17))

        self.item_rects = []
        y = self.panel_rect.top + 48
        entries: List[Tuple[str, Optional[AudioDevice], bool]] = []
        for dev in devices[:7]:
            is_sel = (not demo_mode) and current_device is not None and dev.index == current_device.index
            suffix = " (Défaut)" if dev.is_default else ""
            entries.append((f"{dev.display_name}{suffix}", dev, is_sel))
        entries.append(("[Démo] Rythme synthétique 124 BPM (Test)", None, demo_mode))

        for label, dev, selected in entries:
            r = pygame.Rect(self.panel_rect.left + 14, y, self.panel_rect.width - 28, row_h)
            hovered = r.collidepoint(mouse_pos)
            if selected:
                bg = BTN_ACTIVE
                border = BTN_ACTIVE_BORDER
            elif hovered:
                bg = BTN_HOVER
                border = ACCENT_CYAN
            else:
                bg = (34, 36, 62)
                border = PANEL_BORDER
            pygame.draw.rect(surface, bg, r, border_radius=8)
            pygame.draw.rect(surface, border, r, width=1, border_radius=8)

            txt = font.render(truncate_text(font, label, r.width - 24), True, TEXT_MAIN)
            surface.blit(txt, (r.left + 12, r.centery - txt.get_height() // 2))
            self.item_rects.append((r, dev))
            y += row_h + 6

    def handle_click(
        self,
        pos: Tuple[int, int],
        on_select_device: Callable[[Optional[AudioDevice]], None],
    ) -> bool:
        if not self.is_open:
            return False
        for rect, dev in self.item_rects:
            if rect.collidepoint(pos):
                on_select_device(dev)
                self.close()
                return True
        if not self.panel_rect.collidepoint(pos):
            self.close()
            return True
        return True


class MascotGallery:
    """Visual 6x4 thumbnail grid modal showing all 23 pixel-art mascots + custom sprite option."""

    COLS = 6
    ROWS = 4

    def __init__(self, width: int, height: int) -> None:
        self.is_open = False
        self.width = width
        self.height = height
        self.panel_rect = pygame.Rect(24, 34, width - 48, height - 68)
        self.tile_rects: List[Tuple[pygame.Rect, str]] = []
        self._thumb_cache: Dict[Tuple[str, str], pygame.Surface] = {}

    def open(self) -> None:
        self.is_open = True

    def close(self) -> None:
        self.is_open = False

    def _get_thumb(self, char: SpriteCharacter, state: str, size: int = 56) -> pygame.Surface:
        cache_key = (char.key, state)
        if cache_key not in self._thumb_cache:
            src = char.get_frame(state)
            if char.is_pixel_art:
                self._thumb_cache[cache_key] = pygame.transform.scale(src, (size, size))
            else:
                self._thumb_cache[cache_key] = pygame.transform.smoothscale(src, (size, size))
        return self._thumb_cache[cache_key]

    def draw(
        self,
        surface: pygame.Surface,
        characters: List[SpriteCharacter],
        current_key: str,
        band_label: str,
        band_color: Tuple[int, int, int],
        font_small: pygame.font.Font,
        font_title: pygame.font.Font,
        mouse_pos: Tuple[int, int],
    ) -> None:
        if not self.is_open:
            return

        self.width, self.height = surface.get_size()
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((6, 6, 14, 195))
        surface.blit(dim, (0, 0))

        self.panel_rect = pygame.Rect(22, 32, self.width - 44, self.height - 64)
        pygame.draw.rect(surface, (24, 25, 46), self.panel_rect, border_radius=16)
        pygame.draw.rect(surface, band_color, self.panel_rect, width=2, border_radius=16)

        hdr = font_title.render(f"Mascottes ({len(characters)}) - {band_label}", True, TEXT_MAIN)
        surface.blit(hdr, (self.panel_rect.left + 18, self.panel_rect.top + 14))
        hint = font_small.render("Survole pour prévisualiser • Esc pour fermer", True, TEXT_MUTED)
        surface.blit(hint, (self.panel_rect.right - hint.get_width() - 18, self.panel_rect.top + 19))

        # 6x4 grid of tiles (23 built-in mascots + 1 "+ Perso" tile = 24 tiles)
        pad_x = 16
        top_y = self.panel_rect.top + 52
        gap = 8
        avail_w = self.panel_rect.width - pad_x * 2
        avail_h = self.panel_rect.bottom - top_y - 16
        tile_w = (avail_w - gap * (self.COLS - 1)) // self.COLS
        tile_h = (avail_h - gap * (self.ROWS - 1)) // self.ROWS

        self.tile_rects = []
        entries: List[Tuple[str, Optional[SpriteCharacter], str]] = [
            (c.key, c, c.name) for c in characters
        ]
        entries.append(("custom", None, "+ Perso"))

        for idx, (key, char, label) in enumerate(entries[: self.COLS * self.ROWS]):
            col = idx % self.COLS
            row = idx // self.COLS
            tx = self.panel_rect.left + pad_x + col * (tile_w + gap)
            ty = top_y + row * (tile_h + gap)
            rect = pygame.Rect(tx, ty, tile_w, tile_h)
            hovered = rect.collidepoint(mouse_pos)
            selected = key == current_key

            if selected:
                bg = lerp_color((36, 38, 68), band_color, 0.34)
                border = band_color
                bw = 2
            elif hovered:
                bg = BTN_HOVER
                border = ACCENT_CYAN
                bw = 2
            else:
                bg = (32, 34, 58)
                border = PANEL_BORDER
                bw = 1

            pygame.draw.rect(surface, bg, rect, border_radius=10)
            pygame.draw.rect(surface, border, rect, width=bw, border_radius=10)

            if char is not None:
                thumb_state = "hype" if hovered else "idle"
                thumb = self._get_thumb(char, thumb_state, size=min(62, tile_h - 32))
                surface.blit(thumb, thumb.get_rect(center=(rect.centerx, rect.top + (tile_h - 24) // 2 + 2)))
            else:
                # Vector "+" icon for custom PNG/GIF sprite
                cx, cy = rect.centerx, rect.top + (tile_h - 24) // 2 + 2
                pygame.draw.rect(surface, ACCENT_CYAN, (cx - 12, cy - 2, 24, 4), border_radius=2)
                pygame.draw.rect(surface, ACCENT_CYAN, (cx - 2, cy - 12, 4, 24), border_radius=2)

            lbl_str = truncate_text(font_small, label, rect.width - 8)
            txt = font_small.render(lbl_str, True, TEXT_MAIN if (selected or hovered) else TEXT_MUTED)
            surface.blit(txt, txt.get_rect(midbottom=(rect.centerx, rect.bottom - 6)))
            self.tile_rects.append((rect, key))

    def handle_click(self, pos: Tuple[int, int], on_select: Callable[[str], None]) -> bool:
        if not self.is_open:
            return False
        for rect, key in self.tile_rects:
            if rect.collidepoint(pos):
                self.close()
                on_select(key)
                return True
        if not self.panel_rect.collidepoint(pos):
            self.close()
            return True
        return True
