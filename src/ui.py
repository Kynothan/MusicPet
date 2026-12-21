"""Modern lo-fi dark UI components, spectrum visualizer, and audio device dropdown for MusicPet."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np
import pygame

from .audio_engine import AudioDevice, AudioFrame
from .i18n import t
from .process_loopback import WindowAudioTarget
from .settings import PetConfig, SpritePreset
from .sprite_loader import SpriteCharacter
from .themes import get_theme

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


def draw_themed_rect(
    surface: pygame.Surface,
    rect: pygame.Rect,
    bg: Tuple[int, int, int],
    border: Tuple[int, int, int],
    *,
    border_radius: int = 9,
    border_width: int = 1,
    sunken: bool = False,
) -> None:
    """Draw a rounded surface on modern themes, or a classic 3D beveled Win95 panel when `retro_bevel` is enabled."""
    th = get_theme()
    if not th.retro_bevel:
        pygame.draw.rect(surface, bg, rect, border_radius=border_radius)
        if border_width > 0:
            pygame.draw.rect(surface, border, rect, width=border_width, border_radius=border_radius)
        return

    pygame.draw.rect(surface, bg, rect)
    r_right = rect.right - 1
    r_bottom = rect.bottom - 1
    if sunken:
        tl_outer, tl_inner = (64, 64, 64), (128, 128, 128)
        br_outer, br_inner = (255, 255, 255), (223, 223, 223)
    else:
        tl_outer, tl_inner = (255, 255, 255), (223, 223, 223)
        br_outer, br_inner = (64, 64, 64), (128, 128, 128)

    pygame.draw.line(surface, tl_outer, (rect.left, rect.top), (r_right, rect.top), 1)
    pygame.draw.line(surface, tl_outer, (rect.left, rect.top), (rect.left, r_bottom), 1)
    pygame.draw.line(surface, br_outer, (rect.left, r_bottom), (r_right, r_bottom), 1)
    pygame.draw.line(surface, br_outer, (r_right, rect.top), (r_right, r_bottom), 1)
    if rect.width >= 6 and rect.height >= 6:
        pygame.draw.line(surface, tl_inner, (rect.left + 1, rect.top + 1), (r_right - 1, rect.top + 1), 1)
        pygame.draw.line(surface, tl_inner, (rect.left + 1, rect.top + 1), (rect.left + 1, r_bottom - 1), 1)
        pygame.draw.line(surface, br_inner, (rect.left + 1, r_bottom - 1), (r_right - 1, r_bottom - 1), 1)
        pygame.draw.line(surface, br_inner, (r_right - 1, rect.top + 1), (r_right - 1, r_bottom - 1), 1)


def draw_close_cross(surface: pygame.Surface, rect: pygame.Rect, hovered: bool = False) -> None:
    """Small rounded close button with a pixel-perfect centred × (used by the Gallery / Source / Help modals)."""
    th = get_theme()
    draw_themed_rect(
        surface,
        rect,
        th.accent_close_hover_bg if hovered else th.btn_bg,
        th.accent_close_hover_border if hovered else th.panel_border,
        border_radius=8,
        sunken=hovered and th.retro_bevel,
    )
    col = th.accent_close_hover_fg if hovered else th.text_main
    # Pixel-art × built from 2x2 blocks anchored on the true rect centre: pygame.draw.line rasterises
    # diagonals off-centre by (+0.5, +1) px, while this mask is exactly symmetric around the centre.
    size = max(8, rect.width - 18)
    thick = 2 if size >= 10 else 1
    x0 = rect.centerx - size // 2
    y0 = rect.centery - size // 2
    x1 = x0 + size - 1
    for i in range(size - thick + 1):
        pygame.draw.rect(surface, col, (x0 + i, y0 + i, thick, thick))
        pygame.draw.rect(surface, col, (x1 - i - thick + 1, y0 + i, thick, thick))


@dataclass
class Button:
    rect: pygame.Rect
    label: str
    active: bool = False
    accent: Optional[Tuple[int, int, int]] = None
    enabled: bool = True

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, mouse_pos: Tuple[int, int]) -> None:
        th = get_theme()
        hovered = self.enabled and self.rect.collidepoint(mouse_pos)
        if self.active:
            bg = self.accent if self.accent else th.btn_active
            border = (
                th.btn_active_border
                if not self.accent
                else lerp_color(self.accent, (255, 255, 255) if not th.is_light else th.text_main, 0.35)
            )
        elif hovered:
            bg = th.btn_hover
            border = th.btn_hover_border
        else:
            bg = th.btn_bg
            border = th.panel_border

        draw_themed_rect(surface, self.rect, bg, border, border_radius=9, sunken=self.active and th.retro_bevel)

        label_str = truncate_text(font, self.label, self.rect.width - 14)
        if not self.enabled:
            txt_col = th.text_muted
        elif self.active:
            # Keep active button text readable on both dark and vibrant colored pills
            luma = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]
            txt_col = th.text_main if (th.is_light and luma > 185) else th.text_on_accent
        else:
            txt_col = th.text_main
        txt = font.render(label_str, True, txt_col)
        surface.blit(txt, txt.get_rect(center=self.rect.center))

    def hit(self, pos: Tuple[int, int]) -> bool:
        return self.enabled and self.rect.collidepoint(pos)


class Scrollbar:
    """Clickable / draggable vertical scrollbar shared by the Gallery, Audio Source and What's New modals.

    Geometry is derived in `draw()` (single source of truth) and hit-tested in the mouse handlers.
    Pressing the thumb grabs it (keeping the grab offset); pressing the track centres the thumb on
    the cursor so a single click jumps to that position; dragging follows the mouse until release.
    """

    HIT_PAD = 7  # generous horizontal hit zone around the thin visual bar

    def __init__(self, width: int = 6) -> None:
        self.width = width
        self.track = pygame.Rect(0, 0, 0, 0)
        self.thumb = pygame.Rect(0, 0, 0, 0)
        self.visible = False
        self.dragging = False
        self._grab_dy = 0

    def reset(self) -> None:
        self.visible = False
        self.dragging = False
        self._grab_dy = 0
        self.track = pygame.Rect(0, 0, 0, 0)
        self.thumb = pygame.Rect(0, 0, 0, 0)

    def set_geometry(self, x: int, top: int, height: int, *, thumb_h: int, fraction: float) -> None:
        """Store the track/thumb rects for this frame (fraction = scroll / max_scroll in [0, 1])."""
        fraction = max(0.0, min(1.0, fraction))
        self.visible = True
        self.track = pygame.Rect(x, top, self.width, height)
        thumb_h = max(24, min(height, int(thumb_h)))
        ty = top + int((height - thumb_h) * fraction)
        self.thumb = pygame.Rect(x, ty, self.width, thumb_h)

    def draw(self, surface: pygame.Surface, track_col: Tuple[int, int, int], thumb_col: Tuple[int, int, int]) -> None:
        if not self.visible:
            return
        radius = max(1, self.width // 2)
        pygame.draw.rect(surface, track_col, self.track, border_radius=radius)
        pygame.draw.rect(surface, thumb_col, self.thumb, border_radius=radius)

    def _hit_rect(self) -> pygame.Rect:
        half = self.width // 2 + self.HIT_PAD
        return pygame.Rect(self.track.centerx - half, self.track.top, half * 2, self.track.height)

    def hit(self, pos: Tuple[int, int]) -> bool:
        return self.visible and self._hit_rect().collidepoint(pos)

    def _fraction_at(self, thumb_top: int) -> float:
        span = self.track.height - self.thumb.height
        if span <= 0:
            return 0.0
        return max(0.0, min(1.0, (thumb_top - self.track.top) / float(span)))

    def press(self, pos: Tuple[int, int]) -> Optional[float]:
        """Begin a scrollbar interaction; returns the new scroll fraction (0..1) or None if missed."""
        if not self.hit(pos):
            return None
        self.dragging = True
        if self.thumb.collidepoint(pos):
            self._grab_dy = pos[1] - self.thumb.top
        else:
            # Track click: centre the thumb on the cursor so one click jumps straight there
            self._grab_dy = self.thumb.height // 2
        return self._fraction_at(pos[1] - self._grab_dy)

    def drag(self, pos: Tuple[int, int]) -> Optional[float]:
        if not self.dragging:
            return None
        return self._fraction_at(pos[1] - self._grab_dy)

    def release(self) -> None:
        self.dragging = False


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
        th = get_theme()
        t_val = (self.value - self.min_val) / max(0.001, (self.max_val - self.min_val))
        cy = self.rect.centery
        # Track background
        track = pygame.Rect(self.rect.left, cy - 3, self.rect.width, 6)
        pygame.draw.rect(surface, th.track_bg, track, border_radius=3)
        # Filled portion
        fill_w = max(4, int(self.rect.width * t_val))
        fill_rect = pygame.Rect(self.rect.left, cy - 3, fill_w, 6)
        pygame.draw.rect(surface, th.accent_cyan, fill_rect, border_radius=3)
        # Thumb
        knob_x = int(self.rect.left + self.rect.width * t_val)
        pygame.draw.circle(surface, th.panel_bg if th.is_light else (245, 248, 255), (knob_x, cy), 8)
        pygame.draw.circle(surface, th.accent_cyan, (knob_x, cy), 8, width=2)


class StageBackground:
    """Pre-rendered gradient background with themed ambient accents, dynamic beat glow, and equalizer bars."""

    def __init__(self, width: int, height: int) -> None:
        self.width = 0
        self.height = 0
        self._theme_key = ""
        self.grad = pygame.Surface((1, 1))
        self.resize(width, height)

    def resize(self, width: int, height: int) -> None:
        th = get_theme()
        if width == self.width and height == self.height and th.key == self._theme_key:
            return
        self.width = max(1, width)
        self.height = max(1, height)
        self._theme_key = th.key
        self.grad = pygame.Surface((self.width, self.height))
        for y in range(self.height):
            col = lerp_color(th.bg_top, th.bg_bottom, y / max(1, self.height - 1))
            pygame.draw.line(self.grad, col, (0, y), (self.width, y))

    def _draw_theme_backdrop(
        self, surface: pygame.Surface, ground_y: int, audio: AudioFrame, beat_flash: float
    ) -> None:
        th = get_theme()
        style = th.stage_backdrop_style
        if style in ("midnight", "minimal_dark"):
            return

        now = pygame.time.get_ticks() / 1000.0
        layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        if style == "win95":
            # Classic Windows 95 subtle 8-bit teal desktop pattern + raised bevel floor ledge
            for gx in range(36, self.width - 36, 48):
                pygame.draw.line(layer, (0, 152, 152, 34), (gx, 56), (gx, ground_y + 4), 1)
            for gy in range(72, ground_y, 48):
                pygame.draw.line(layer, (0, 152, 152, 34), (24, gy), (self.width - 24, gy), 1)
            # Raised classic silver taskbar-style strip along the stage floor
            ledge = pygame.Rect(24, ground_y + 4, self.width - 48, 8)
            pygame.draw.rect(layer, (192, 192, 192, 225), ledge)
            pygame.draw.line(layer, (255, 255, 255, 240), (ledge.left, ledge.top), (ledge.right - 1, ledge.top), 1)
            pygame.draw.line(
                layer, (64, 64, 64, 240), (ledge.left, ledge.bottom - 1), (ledge.right - 1, ledge.bottom - 1), 1
            )
            surface.blit(layer, (0, 0))
            return

        if style == "synthwave":
            # Classic retro sunset disc behind the stage floor with horizontal scanline bands
            sun_r = max(56, min(110, int(self.width * 0.11)))
            cx = self.width // 2
            cy = ground_y - int(sun_r * 0.58)
            for dy in range(-sun_r, sun_r + 1, 2):
                # Classic scanline cutouts in the lower half of the sun
                if dy > 6 and (dy % 10) < 4:
                    continue
                half_w = int(math.sqrt(max(0, sun_r * sun_r - dy * dy)))
                frac = (dy + sun_r) / max(1.0, float(sun_r * 2))
                col = lerp_color(th.accent_gold, th.accent_pink, frac)
                a = int(68 + beat_flash * 38)
                pygame.draw.line(layer, (*col, min(145, a)), (cx - half_w, cy + dy), (cx + half_w, cy + dy), 2)
        elif style == "cyberpunk":
            # Subtle perspective neon grid along the lower stage horizon
            grid_top = max(60, ground_y - 36)
            grid_bot = min(self.height - 210, ground_y + 52)
            if grid_bot > grid_top + 10:
                grid_col = (*th.accent_cyan, int(26 + beat_flash * 26))
                for step in range(4):
                    gy = grid_top + int((grid_bot - grid_top) * (step / 3.0))
                    pygame.draw.line(layer, grid_col, (28, gy), (self.width - 28, gy), 1)
                cx = self.width // 2
                for idx in range(-5, 6):
                    x_top = cx + idx * 54
                    x_bot = cx + idx * 96
                    pygame.draw.line(layer, (*th.accent_pink, 24), (x_top, grid_top), (x_bot, grid_bot), 1)
        elif style == "sakura":
            # Soft drifting cherry-blossom petals across the stage
            for i in range(12):
                px = int(((i * 97 + now * (16 + (i % 4) * 5)) % (self.width + 40)) - 20)
                py = int(66 + ((i * 53 + now * (14 + (i % 3) * 4)) % max(80, ground_y - 40)))
                sway = int(math.sin(now * 2.2 + i * 1.3) * 6)
                col = th.accent_pink if (i % 2 == 0) else (255, 178, 206)
                pygame.draw.ellipse(layer, (*col, 58), (px + sway, py, 9, 5))
        elif style == "matcha":
            # Soft warm firefly bokeh glints floating gently in the forest studio
            for i in range(10):
                fx = int(50 + ((i * 113 + math.sin(now * 0.7 + i) * 28) % max(80, self.width - 100)))
                fy = int(74 + ((i * 61 + math.cos(now * 0.9 + i * 1.7) * 18) % max(80, ground_y - 70)))
                pulse = 0.45 + 0.55 * math.sin(now * 2.1 + i * 1.9)
                col = th.accent_gold if (i % 3 == 0) else th.accent_mint
                r_dot = 3 + (i % 3)
                pygame.draw.circle(layer, (*col, int(34 + pulse * 48)), (fx, fy), r_dot)
        elif style == "nord":
            # Subtle translucent aurora ribbon across the upper stage
            pts = []
            for x in range(24, self.width - 20, 28):
                y_off = 96 + int(math.sin(x * 0.012 + now * 0.9) * 18 + math.cos(x * 0.02 - now * 0.6) * 8)
                pts.append((x, y_off))
            if len(pts) >= 2:
                pygame.draw.lines(layer, (*th.accent_cyan, 36), False, pts, 14)
                pts2 = [(x, y + 12) for x, y in pts]
                pygame.draw.lines(layer, (*th.accent_mint, 28), False, pts2, 8)

        surface.blit(layer, (0, 0))

    def draw(
        self,
        surface: pygame.Surface,
        audio: AudioFrame,
        beat_flash: float,
        ground_y: int,
        show_visualizer: bool,
    ) -> None:
        th = get_theme()
        if th.key != self._theme_key:
            self.resize(self.width, self.height)
        surface.blit(self.grad, (0, 0))

        self._draw_theme_backdrop(surface, ground_y, audio, beat_flash)

        # Soft reactive ambient halo behind the sprite
        if th.stage_backdrop_style not in ("minimal_dark", "win95"):
            glow_radius = int(115 + audio.bass * 55 + beat_flash * 28)
            glow_alpha = int((22 if th.is_light else 28) + audio.volume * 34 + beat_flash * 38)
            glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            glow_col = lerp_color(th.stage_glow_base, th.accent_pink, min(1.0, audio.bass * 0.8 + beat_flash * 0.4))
            for i in range(4, 0, -1):
                r = int(glow_radius * (i / 4.0))
                a = int(glow_alpha * (1.0 - (i - 1) * 0.22))
                pygame.draw.circle(glow_surf, (*glow_col, max(0, min(120, a))), (glow_radius, glow_radius), r)
            surface.blit(glow_surf, (self.width // 2 - glow_radius, ground_y - 95 - glow_radius))
        elif th.stage_backdrop_style == "minimal_dark":
            # Restrained monochrome whisper glow for Dark Minimaliste
            glow_radius = int(92 + audio.bass * 28 + beat_flash * 16)
            glow_alpha = int(14 + audio.volume * 16 + beat_flash * 18)
            glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            for i in range(3, 0, -1):
                r = int(glow_radius * (i / 3.0))
                a = int(glow_alpha * (1.0 - (i - 1) * 0.30))
                pygame.draw.circle(glow_surf, (*th.stage_glow_base, max(0, min(70, a))), (glow_radius, glow_radius), r)
            surface.blit(glow_surf, (self.width // 2 - glow_radius, ground_y - 90 - glow_radius))

        # Subtle stage floor horizon line
        floor_col = lerp_color(th.stage_floor_base, th.accent_cyan, beat_flash * 0.55)
        pygame.draw.line(surface, floor_col, (34, ground_y + 6), (self.width - 34, ground_y + 6), 2)

        if not show_visualizer:
            return

        # 24-bar frequency visualizer colored by active theme's band gradient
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
            t_band = i / max(1, n - 1)
            if t_band < 0.5:
                col = lerp_color(th.accent_pink, th.accent_gold, t_band * 2.0)
            else:
                col = lerp_color(th.accent_gold, th.accent_mint, (t_band - 0.5) * 2.0)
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
    """Modal overlay to switch between Global audio mode and Source-per-Pet (WASAPI Process Loopback / Device)."""

    def __init__(self, width: int, height: int) -> None:
        self.is_open = False
        self.width = width
        self.height = height
        self.scroll_offset: int = 0
        self.max_scroll: int = 0
        self.panel_rect = pygame.Rect(34, 44, width - 68, height - 88)

        self._btn_mode_global = Button(pygame.Rect(0, 0, 10, 10), t("dd_mode_global_init"))
        self._btn_mode_per_pet = Button(pygame.Rect(0, 0, 10, 10), t("dd_mode_per_pet_init"))
        self._btn_refresh = Button(pygame.Rect(0, 0, 10, 10), t("btn_refresh"))
        self._pet_btns: List[Tuple[int, Button]] = []
        self._close_rect = pygame.Rect(0, 0, 0, 0)
        self._scrollbar = Scrollbar(width=6)
        # Each entry: (rect, payload_tuple) where payload is ("device", dev) | ("window", win) | ("demo", None) | ("global", None)
        self.item_rects: List[Tuple[pygame.Rect, Tuple[str, object]]] = []

    def open(self) -> None:
        self.is_open = True
        self.scroll_offset = 0
        self._scrollbar.reset()

    def close(self) -> None:
        self.is_open = False
        self._scrollbar.reset()

    def handle_scroll(self, delta_y: int) -> None:
        if not self.is_open:
            return
        self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset - delta_y))

    def _apply_scroll_fraction(self, fraction: float) -> None:
        self.scroll_offset = max(0, min(self.max_scroll, int(round(fraction * self.max_scroll))))

    def handle_mouse_motion(self, pos: Tuple[int, int]) -> bool:
        """Drag the audio-source scrollbar while the mouse button is held."""
        if not self.is_open:
            return False
        fraction = self._scrollbar.drag(pos)
        if fraction is None:
            return False
        self._apply_scroll_fraction(fraction)
        return True

    def handle_mouse_up(self) -> None:
        self._scrollbar.release()

    def draw(
        self,
        surface: pygame.Surface,
        audio_mode: str,
        devices: List[AudioDevice],
        windows: List[WindowAudioTarget],
        current_device: Optional[AudioDevice],
        demo_mode: bool,
        pets: List[PetConfig],
        selected_pet_idx: int,
        font: pygame.font.Font,
        title_font: pygame.font.Font,
        small_font: pygame.font.Font,
        mouse_pos: Tuple[int, int],
    ) -> None:
        if not self.is_open:
            return

        th = get_theme()
        self.width, self.height = surface.get_size()
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill(th.modal_dim)
        surface.blit(dim, (0, 0))

        self.panel_rect = pygame.Rect(34, 34, self.width - 68, self.height - 68)
        draw_themed_rect(surface, self.panel_rect, th.panel_alt_bg, th.btn_active_border, border_radius=16)

        px = self.panel_rect.left + 16
        pw = self.panel_rect.width - 32
        py = self.panel_rect.top + 14

        hdr = title_font.render(t("src_title"), True, th.text_main)
        surface.blit(hdr, (px, py))

        # Close cross (top-right of the panel) — hover highlight, perfectly centred ×
        self._close_rect = pygame.Rect(self.panel_rect.right - 42, py - 2, 28, 28)
        draw_close_cross(surface, self._close_rect, self._close_rect.collidepoint(mouse_pos))

        # Refresh button + hint, same vertical alignment as the close cross (top = py - 2, height 28)
        self._btn_refresh = Button(pygame.Rect(self._close_rect.left - 10 - 96, py - 2, 96, 28), t("btn_refresh"))
        self._btn_refresh.draw(surface, small_font, mouse_pos)
        hint = small_font.render(t("dd_hint_close"), True, th.text_muted)
        surface.blit(hint, (self._btn_refresh.rect.left - 12 - hint.get_width(), py + 2))

        # 2-Tab Mode Switcher: Global vs Source par Pet
        tab_y = py + 36
        half_w = (pw - 10) // 2
        self._btn_mode_global = Button(
            pygame.Rect(px, tab_y, half_w, 34),
            t("dd_mode_global"),
            active=(audio_mode == "global"),
            accent=th.btn_active,
        )
        self._btn_mode_per_pet = Button(
            pygame.Rect(px + half_w + 10, tab_y, half_w, 34),
            t("dd_mode_per_pet"),
            active=(audio_mode == "per_pet"),
            accent=lerp_color(th.btn_active, th.accent_cyan, 0.45),
        )
        self._btn_mode_global.draw(surface, font, mouse_pos)
        self._btn_mode_per_pet.draw(surface, font, mouse_pos)

        list_top = tab_y + 44
        self._pet_btns = []

        # In per_pet mode, show Pet selector bar so user can assign each pet in one go!
        if audio_mode == "per_pet" and pets:
            n = len(pets)
            gap = 6
            bw = (pw - gap * (n - 1)) // n
            for i, pc in enumerate(pets):
                bx = px + i * (bw + gap)
                accent_bg = lerp_color(th.btn_bg, pc.color, 0.36 if not th.is_light else 0.55)
                lbl = t("pet_tab_fmt", n=i + 1, name=pc.name)
                btn = Button(pygame.Rect(bx, list_top, bw, 32), lbl, active=(i == selected_pet_idx), accent=accent_bg)
                btn.draw(surface, small_font, mouse_pos)
                pygame.draw.circle(surface, pc.color, (btn.rect.left + 9, btn.rect.centery), 4)
                self._pet_btns.append((i, btn))
            list_top += 42

        # Build selectable source entries
        # Entry tuple: (is_header, label, payload, selected, tag_color)
        entries: List[Tuple[bool, str, Tuple[str, object], bool, Tuple[int, int, int]]] = []
        sel_pet = pets[selected_pet_idx] if (pets and 0 <= selected_pet_idx < len(pets)) else None

        if audio_mode == "global":
            entries.append((True, t("dd_header_windows"), ("none", None), False, th.accent_cyan))
            for dev in devices:
                is_sel = (not demo_mode) and current_device is not None and dev.index == current_device.index
                suffix = t("dd_default_suffix") if dev.is_default else ""
                entries.append((False, f"{dev.display_name}{suffix}", ("device", dev), is_sel, th.accent_cyan))
            entries.append((True, t("dd_header_test"), ("none", None), False, th.accent_pink))
            entries.append((False, t("dd_demo_item"), ("demo", None), demo_mode, th.accent_pink))
        else:
            entries.append((True, t("dd_header_windows_apps"), ("none", None), False, th.accent_mint))
            if not windows:
                entries.append((True, t("dd_no_windows"), ("none", None), False, th.text_muted))
            for win in windows:
                is_sel = (
                    sel_pet is not None
                    and sel_pet.source_kind == "window"
                    and sel_pet.source_id.lower() == win.exe_name.lower()
                )
                col = th.accent_mint if win.has_audio_session else th.text_muted
                entries.append((False, win.display_name, ("window", win), is_sel, col))

            entries.append((True, t("dd_header_devices"), ("none", None), False, th.accent_cyan))
            for dev in devices:
                is_sel = (
                    sel_pet is not None
                    and sel_pet.source_kind == "device"
                    and (sel_pet.source_id == dev.display_name or sel_pet.source_id == dev.name)
                )
                suffix = t("dd_default_suffix") if dev.is_default else ""
                entries.append((False, f"{dev.display_name}{suffix}", ("device", dev), is_sel, th.accent_cyan))

            entries.append((True, t("dd_header_test"), ("none", None), False, th.accent_pink))
            is_demo = sel_pet is not None and sel_pet.source_kind == "demo"
            entries.append((False, t("dd_demo_item"), ("demo", None), is_demo, th.accent_pink))

        # Render scrollable list viewport
        list_bottom = self.panel_rect.bottom - 18
        avail_h = max(60, list_bottom - list_top)
        row_h = 32
        row_gap = 5
        step = row_h + row_gap
        visible_rows = max(1, avail_h // step)
        self.max_scroll = max(0, len(entries) - visible_rows)
        self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset))

        self.item_rects = []
        y = list_top
        for is_hdr, label, payload, selected, tag_col in entries[
            self.scroll_offset : self.scroll_offset + visible_rows
        ]:
            if is_hdr:
                h_txt = small_font.render(truncate_text(small_font, label, pw - 16), True, tag_col)
                surface.blit(h_txt, (px + 4, y + 9))
            else:
                r = pygame.Rect(px, y, pw - (14 if self.max_scroll > 0 else 0), row_h)
                hovered = r.collidepoint(mouse_pos)
                if selected:
                    bg = (
                        th.btn_active
                        if audio_mode == "global"
                        else lerp_color(th.btn_bg, th.accent_mint, 0.28 if not th.is_light else 0.45)
                    )
                    border = th.btn_active_border if audio_mode == "global" else th.accent_mint
                elif hovered:
                    bg = th.btn_hover
                    border = th.accent_cyan
                else:
                    bg = th.input_bg
                    border = th.panel_border
                pygame.draw.rect(surface, bg, r, border_radius=8)
                pygame.draw.rect(surface, border, r, width=1, border_radius=8)

                pygame.draw.circle(surface, tag_col, (r.left + 12, r.centery), 3)
                txt_col = th.text_on_accent if (selected and audio_mode == "global") else th.text_main
                txt = font.render(truncate_text(font, label, r.width - 30), True, txt_col)
                surface.blit(txt, (r.left + 22, r.centery - txt.get_height() // 2))
                self.item_rects.append((r, payload))
            y += step

        # Scrollbar indicator when list exceeds viewport (click / drag to scroll)
        if self.max_scroll > 0:
            sb_x = self.panel_rect.right - 22
            self._scrollbar.set_geometry(
                sb_x,
                list_top,
                avail_h,
                thumb_h=max(24, int(avail_h * (visible_rows / len(entries)))),
                fraction=self.scroll_offset / self.max_scroll,
            )
            self._scrollbar.draw(surface, th.track_bg, th.accent_cyan)
        else:
            self._scrollbar.reset()

    def handle_click(
        self,
        pos: Tuple[int, int],
        on_set_mode: Callable[[str], None],
        on_select_pet: Callable[[int], None],
        on_select_source: Callable[[str, object], None],
        on_refresh: Callable[[], None],
    ) -> bool:
        if not self.is_open:
            return False
        # Scrollbar click / drag takes priority over the list rows beneath it
        scroll_frac = self._scrollbar.press(pos)
        if scroll_frac is not None:
            self._apply_scroll_fraction(scroll_frac)
            return True
        self._scrollbar.release()
        if self._close_rect.collidepoint(pos):
            self.close()
            return True
        if self._btn_refresh.hit(pos):
            on_refresh()
            return True
        if self._btn_mode_global.hit(pos):
            self.scroll_offset = 0
            on_set_mode("global")
            return True
        if self._btn_mode_per_pet.hit(pos):
            self.scroll_offset = 0
            on_set_mode("per_pet")
            return True
        for idx, btn in self._pet_btns:
            if btn.hit(pos):
                on_select_pet(idx)
                return True
        for rect, (kind, obj) in self.item_rects:
            if rect.collidepoint(pos):
                on_select_source(kind, obj)
                return True
        if not self.panel_rect.collidepoint(pos):
            self.close()
            return True
        return True


class MascotGallery:
    """Visual scrollable 5x5 thumbnail grid showing all built-in + saved custom sprites + 4 Save Preset slots."""

    COLS = 5
    ROWS = 5

    def __init__(self, width: int, height: int) -> None:
        self.is_open = False
        self.width = width
        self.height = height
        self.scroll_row: int = 0
        self.max_scroll_row: int = 0
        self.panel_rect = pygame.Rect(22, 26, width - 44, height - 52)
        self.tile_rects: List[Tuple[pygame.Rect, str]] = []
        self.delete_custom_rects: List[Tuple[pygame.Rect, str]] = []
        self.preset_rects: List[Tuple[pygame.Rect, int]] = []
        self._btn_save_preset = Button(
            pygame.Rect(0, 0, 10, 10), t("gallery_btn_save"), active=True, accent=(44, 128, 152)
        )
        self._thumb_cache: Dict[Tuple[str, str, int], pygame.Surface] = {}
        self._close_rect = pygame.Rect(0, 0, 0, 0)
        self._scrollbar = Scrollbar(width=5)

    def open(self) -> None:
        self.is_open = True
        self.scroll_row = 0
        self._scrollbar.reset()

    def close(self) -> None:
        self.is_open = False
        self._scrollbar.reset()

    def handle_scroll(self, delta_y: int) -> None:
        if not self.is_open:
            return
        self.scroll_row = max(0, min(self.max_scroll_row, self.scroll_row - delta_y))

    def _apply_scroll_fraction(self, fraction: float) -> None:
        self.scroll_row = max(0, min(self.max_scroll_row, int(round(fraction * self.max_scroll_row))))

    def handle_mouse_motion(self, pos: Tuple[int, int]) -> bool:
        """Drag the gallery scrollbar while the mouse button is held."""
        if not self.is_open:
            return False
        fraction = self._scrollbar.drag(pos)
        if fraction is None:
            return False
        self._apply_scroll_fraction(fraction)
        return True

    def handle_mouse_up(self) -> None:
        self._scrollbar.release()

    def _get_thumb(self, char: SpriteCharacter, state: str, size: int = 48) -> pygame.Surface:
        cache_key = (char.key, state, size)
        if cache_key not in self._thumb_cache:
            src = char.get_frame(state)
            sw, sh = src.get_size()
            scale = size / max(1, max(sw, sh))
            tw = max(1, int(round(sw * scale)))
            th = max(1, int(round(sh * scale)))
            if char.is_pixel_art:
                self._thumb_cache[cache_key] = pygame.transform.scale(src, (tw, th))
            else:
                self._thumb_cache[cache_key] = pygame.transform.smoothscale(src, (tw, th))
        return self._thumb_cache[cache_key]

    def draw(
        self,
        surface: pygame.Surface,
        characters: List[SpriteCharacter],
        custom_characters: List[Tuple[str, SpriteCharacter]],
        sprite_presets: List[Optional[SpritePreset]],
        current_key: str,
        current_custom_path: str,
        band_label: str,
        band_color: Tuple[int, int, int],
        font_small: pygame.font.Font,
        font_title: pygame.font.Font,
        mouse_pos: Tuple[int, int],
    ) -> None:
        if not self.is_open:
            return

        th = get_theme()
        self.width, self.height = surface.get_size()
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill(th.modal_dim)
        surface.blit(dim, (0, 0))

        self.panel_rect = pygame.Rect(20, 24, self.width - 40, self.height - 48)
        draw_themed_rect(surface, self.panel_rect, th.panel_alt_bg, band_color, border_radius=16, border_width=2)

        # Close cross (top-right of the panel) — hover highlight, perfectly centred ×
        self._close_rect = pygame.Rect(self.panel_rect.right - 40, self.panel_rect.top + 10, 28, 28)
        draw_close_cross(surface, self._close_rect, self._close_rect.collidepoint(mouse_pos))

        total_count = len(characters) + len(custom_characters)
        hdr = font_title.render(t("gallery_hdr", count=total_count, band=band_label), True, th.text_main)
        surface.blit(hdr, (self.panel_rect.left + 16, self.panel_rect.top + 12))
        hint = font_small.render(t("gallery_hint"), True, th.text_muted)
        hint_x = self.panel_rect.right - self._close_rect.width - 22 - hint.get_width()
        surface.blit(hint, (max(self.panel_rect.left + 16, hint_x), self.panel_rect.top + 17))

        # Build full tile entries: built-in mascots + saved custom sprites + "+ Perso"
        entries: List[Tuple[str, Optional[SpriteCharacter], str, Optional[str]]] = [
            (c.key, c, c.name, None) for c in characters
        ]
        for cpath, cchar in custom_characters:
            entries.append((f"saved_custom:{cpath}", cchar, cchar.name, cpath))
        entries.append(("custom", None, t("btn_custom_short"), None))

        total_rows = max(1, (len(entries) + self.COLS - 1) // self.COLS)
        self.max_scroll_row = max(0, total_rows - self.ROWS)
        self.scroll_row = max(0, min(self.max_scroll_row, self.scroll_row))

        # Grid area (leaving 54px at bottom for the Saved Sprite Presets bar)
        pad_x = 14
        top_y = self.panel_rect.top + 46
        preset_bar_h = 54
        gap = 7
        avail_w = self.panel_rect.width - pad_x * 2 - (10 if self.max_scroll_row > 0 else 0)
        avail_h = self.panel_rect.bottom - top_y - preset_bar_h - 10
        tile_w = (avail_w - gap * (self.COLS - 1)) // self.COLS
        tile_h = (avail_h - gap * (self.ROWS - 1)) // self.ROWS

        self.tile_rects = []
        self.delete_custom_rects = []

        start_idx = self.scroll_row * self.COLS
        end_idx = start_idx + self.COLS * self.ROWS

        for local_idx, (key, char, label, custom_path) in enumerate(entries[start_idx:end_idx]):
            col = local_idx % self.COLS
            row = local_idx // self.COLS
            tx = self.panel_rect.left + pad_x + col * (tile_w + gap)
            ty = top_y + row * (tile_h + gap)
            rect = pygame.Rect(tx, ty, tile_w, tile_h)
            hovered = rect.collidepoint(mouse_pos)
            selected = (custom_path is not None and custom_path == current_custom_path) or (
                custom_path is None and not current_custom_path and key == current_key
            )

            if selected:
                bg = lerp_color(th.btn_bg, band_color, 0.34 if not th.is_light else 0.28)
                border = band_color
                bw = 2
            elif hovered:
                bg = th.btn_hover
                border = th.accent_cyan
                bw = 2
            else:
                bg = th.input_bg
                border = th.panel_border
                bw = 1

            pygame.draw.rect(surface, bg, rect, border_radius=9)
            pygame.draw.rect(surface, border, rect, width=bw, border_radius=9)

            if char is not None:
                thumb_state = "hype" if hovered else "idle"
                thumb = self._get_thumb(char, thumb_state, size=min(84, max(40, tile_h - 24)))
                surface.blit(thumb, thumb.get_rect(center=(rect.centerx, rect.top + (tile_h - 18) // 2 + 1)))
            else:
                cx, cy = rect.centerx, rect.top + (tile_h - 18) // 2 + 1
                pygame.draw.rect(surface, th.accent_cyan, (cx - 10, cy - 2, 20, 4), border_radius=2)
                pygame.draw.rect(surface, th.accent_cyan, (cx - 2, cy - 10, 4, 20), border_radius=2)

            # Delete button "x" on hover for saved custom sprites
            if custom_path is not None and hovered:
                del_r = pygame.Rect(rect.right - 18, rect.top + 3, 15, 15)
                pygame.draw.rect(surface, th.accent_danger, del_r, border_radius=4)
                xt = font_small.render("x", True, th.text_on_accent)
                surface.blit(xt, xt.get_rect(center=del_r.center))
                self.delete_custom_rects.append((del_r, custom_path))

            lbl_str = truncate_text(font_small, label, rect.width - 8)
            txt = font_small.render(lbl_str, True, th.text_main if (selected or hovered) else th.text_muted)
            surface.blit(txt, txt.get_rect(midbottom=(rect.centerx, rect.bottom - 4)))
            self.tile_rects.append((rect, key))

        # Scrollbar if needed (click / drag to scroll)
        if self.max_scroll_row > 0:
            sb_x = self.panel_rect.right - 16
            self._scrollbar.set_geometry(
                sb_x,
                top_y,
                avail_h,
                thumb_h=max(24, int(avail_h * (self.ROWS / total_rows))),
                fraction=self.scroll_row / self.max_scroll_row,
            )
            self._scrollbar.draw(surface, th.track_bg, th.accent_cyan)
        else:
            self._scrollbar.reset()

        # ---- Bottom Saved Sprite Presets Bar (4 slots + "+ Sauver") ----
        bar_y = self.panel_rect.bottom - preset_bar_h + 6
        pygame.draw.line(
            surface,
            th.panel_border,
            (self.panel_rect.left + 14, bar_y - 6),
            (self.panel_rect.right - 14, bar_y - 6),
            1,
        )

        lbl_sv = font_small.render(t("gallery_saved_label"), True, th.accent_cyan)
        surface.blit(lbl_sv, (self.panel_rect.left + 16, bar_y + 10))

        self._btn_save_preset = Button(
            pygame.Rect(self.panel_rect.right - 110, bar_y + 4, 94, 30),
            t("gallery_btn_save"),
            active=True,
            accent=lerp_color(th.btn_active, th.accent_cyan, 0.45),
        )
        self._btn_save_preset.draw(surface, font_small, mouse_pos)

        slots_left = self.panel_rect.left + 162
        slots_right = self._btn_save_preset.rect.left - 10
        slot_gap = 6
        slot_w = max(72, (slots_right - slots_left - slot_gap * 3) // 4)
        self.preset_rects = []
        for idx in range(4):
            pr = sprite_presets[idx] if idx < len(sprite_presets) else None
            sr = pygame.Rect(slots_left + idx * (slot_w + slot_gap), bar_y + 4, slot_w, 30)
            hov = sr.collidepoint(mouse_pos)
            has_data = pr is not None and len(pr.sprites) > 0
            bg = th.btn_hover if (has_data and hov) else (th.btn_bg if has_data else th.panel_inner_bg)
            bd = th.accent_cyan if hov else (th.btn_active_border if has_data else th.panel_border)
            pygame.draw.rect(surface, bg, sr, border_radius=7)
            pygame.draw.rect(surface, bd, sr, width=1, border_radius=7)

            slbl = (
                t("gallery_slot_filled", idx=idx + 1, name=pr.name)
                if (pr is not None and has_data)
                else t("gallery_slot_empty", idx=idx + 1)
            )
            stxt = font_small.render(
                truncate_text(font_small, slbl, sr.width - 10), True, th.text_main if has_data else th.text_muted
            )
            surface.blit(stxt, stxt.get_rect(center=sr.center))
            self.preset_rects.append((sr, idx))

    def handle_click(
        self,
        pos: Tuple[int, int],
        button: int,
        on_select: Callable[[str], None],
        on_load_preset: Callable[[int], None],
        on_save_preset: Callable[[int], None],
        on_save_next_preset: Callable[[], None],
        on_delete_custom: Callable[[str], None],
    ) -> bool:
        if not self.is_open:
            return False

        # Right-click on preset slot overwrites it directly
        if button == 3:
            for sr, idx in self.preset_rects:
                if sr.collidepoint(pos):
                    on_save_preset(idx)
                    return True
            return True

        if button != 1:
            return True

        # Scrollbar click / drag takes priority over the tiles beside it
        scroll_frac = self._scrollbar.press(pos)
        if scroll_frac is not None:
            self._apply_scroll_fraction(scroll_frac)
            return True
        self._scrollbar.release()

        if self._close_rect.collidepoint(pos):
            self.close()
            return True

        if self._btn_save_preset.hit(pos):
            on_save_next_preset()
            return True

        for sr, idx in self.preset_rects:
            if sr.collidepoint(pos):
                on_load_preset(idx)
                return True

        for dr, cpath in self.delete_custom_rects:
            if dr.collidepoint(pos):
                on_delete_custom(cpath)
                return True

        for rect, key in self.tile_rects:
            if rect.collidepoint(pos):
                self.close()
                on_select(key)
                return True

        if not self.panel_rect.collidepoint(pos):
            self.close()
            return True
        return True
