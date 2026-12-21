"""Full Settings page UI with per-pet editable numeric fields, live threshold meter, and global toggles."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np
import pygame

from .audio_engine import PetAudioSignal
from .i18n import t
from .pet_animator import PetAnimator
from .settings import FRAME_RATE_OPTIONS, AppSettings, PetConfig, clamp
from .themes import THEME_ORDER, get_pet_ui_color, get_theme, get_theme_by_key
from .ui import (
    Button,
    draw_close_cross,
    draw_themed_rect,
    lerp_color,
    truncate_text,
)
from .updater import AutoUpdater
from .version import APP_VERSION


@dataclass
class FieldSpec:
    attr: str
    label: str
    lo: float
    hi: float
    step: float
    is_int: bool = False
    decimals: int = 2
    tooltip: str = ""
    log_scale: bool = False


LEFT_FIELDS: List[FieldSpec] = [
    FieldSpec("freq_min", "field_freq_min", 20.0, 18000.0, 20.0, is_int=True, tooltip="tip_freq_min", log_scale=True),
    FieldSpec("freq_max", "field_freq_max", 30.0, 20000.0, 50.0, is_int=True, tooltip="tip_freq_max", log_scale=True),
    FieldSpec("sensitivity", "field_sensitivity", 0.1, 10.0, 0.1, decimals=2, tooltip="tip_sensitivity"),
    FieldSpec("threshold", "field_threshold", 0.0, 0.95, 0.02, decimals=2, tooltip="tip_threshold"),
    FieldSpec("attack_ms", "field_attack_ms", 1.0, 2000.0, 10.0, decimals=1, tooltip="tip_attack_ms", log_scale=True),
    FieldSpec(
        "release_ms", "field_release_ms", 1.0, 5000.0, 15.0, decimals=1, tooltip="tip_release_ms", log_scale=True
    ),
    FieldSpec("peak_threshold", "field_peak_threshold", 0.0, 1.0, 0.02, decimals=2, tooltip="tip_peak_threshold"),
    FieldSpec(
        "min_peak_gap_ms",
        "field_min_peak_gap_ms",
        20.0,
        2000.0,
        15.0,
        decimals=1,
        tooltip="tip_min_peak_gap_ms",
        log_scale=True,
    ),
]

RIGHT_FIELDS: List[FieldSpec] = [
    FieldSpec("squash_amount", "field_squash_amount", 0.0, 60.0, 2.0, decimals=1, tooltip="tip_squash_amount"),
    FieldSpec("horizontal_link", "field_horizontal_link", 0.0, 150.0, 5.0, decimals=1, tooltip="tip_horizontal_link"),
    FieldSpec("spring_freq", "field_spring_freq", 1.0, 12.0, 0.25, decimals=2, tooltip="tip_spring_freq"),
    FieldSpec("spring_damping", "field_spring_damping", 1.0, 40.0, 1.0, decimals=1, tooltip="tip_spring_damping"),
    FieldSpec("dance_speed", "field_dance_speed", 0.3, 1.5, 0.05, decimals=2, tooltip="tip_dance_speed"),
    FieldSpec("image_size", "field_image_size", 64.0, 1024.0, 16.0, is_int=True, tooltip="tip_image_size"),
    FieldSpec("opacity", "field_opacity", 6.0, 100.0, 5.0, decimals=0, tooltip="tip_opacity"),
    FieldSpec(
        "timing_offset_ms", "field_timing_offset_ms", -500.0, 500.0, 10.0, decimals=0, tooltip="tip_timing_offset_ms"
    ),
]

FREQ_PRESETS: List[Tuple[str, str, float, float, Dict[str, float]]] = [
    (
        "preset_basses",
        "preset_basses",
        20.0,
        165.0,
        {
            "sensitivity": 1.0,
            "threshold": 0.08,
            "attack_ms": 28.0,
            "release_ms": 135.0,
            "peak_threshold": 0.15,
            "min_peak_gap_ms": 185.0,
            "squash_amount": 42.0,
            "horizontal_link": 75.0,
            "spring_freq": 3.8,
            "spring_damping": 13.5,
            "dance_speed": 1.0,
            "timing_offset_ms": 0.0,
        },
    ),
    (
        "preset_mids",
        "preset_mids",
        165.0,
        2000.0,
        {
            "sensitivity": 1.0,
            "threshold": 0.08,
            "attack_ms": 26.0,
            "release_ms": 125.0,
            "peak_threshold": 0.15,
            "min_peak_gap_ms": 170.0,
            "squash_amount": 36.0,
            "horizontal_link": 75.0,
            "spring_freq": 4.3,
            "spring_damping": 13.5,
            "dance_speed": 1.0,
            "timing_offset_ms": 0.0,
        },
    ),
    (
        "preset_aigus",
        "preset_aigus",
        2000.0,
        14000.0,
        {
            "sensitivity": 1.0,
            "threshold": 0.08,
            "attack_ms": 24.0,
            "release_ms": 115.0,
            "peak_threshold": 0.15,
            "min_peak_gap_ms": 155.0,
            "squash_amount": 30.0,
            "horizontal_link": 75.0,
            "spring_freq": 4.8,
            "spring_damping": 14.0,
            "dance_speed": 1.0,
            "timing_offset_ms": 0.0,
        },
    ),
    (
        "preset_full",
        "preset_full",
        20.0,
        16000.0,
        {
            "sensitivity": 1.0,
            "threshold": 0.08,
            "attack_ms": 26.0,
            "release_ms": 125.0,
            "peak_threshold": 0.15,
            "min_peak_gap_ms": 165.0,
            "squash_amount": 38.0,
            "horizontal_link": 75.0,
            "spring_freq": 4.2,
            "spring_damping": 13.5,
            "dance_speed": 1.0,
            "timing_offset_ms": 0.0,
        },
    ),
    (
        "preset_voice",
        "preset_voice",
        85.0,
        4000.0,
        {
            "sensitivity": 1.3,
            "threshold": 0.14,
            "attack_ms": 18.0,
            "release_ms": 140.0,
            "peak_threshold": 0.16,
            "min_peak_gap_ms": 145.0,
            "squash_amount": 34.0,
            "horizontal_link": 75.0,
            "spring_freq": 4.6,
            "spring_damping": 14.0,
            "dance_speed": 1.0,
            "timing_offset_ms": 0.0,
        },
    ),
]


def _fmt_value(spec: FieldSpec, val: float) -> str:
    if spec.is_int:
        return str(int(round(val)))
    s = f"{val:.{max(spec.decimals, 3)}f}".rstrip("0").rstrip(".")
    return s if s else "0"


EQ_MIN_HZ = 20.0
EQ_MAX_HZ = 20000.0
_EQ_LOG_SPAN = math.log10(EQ_MAX_HZ / EQ_MIN_HZ)  # 3.0


def _hz_to_ratio(hz: float) -> float:
    hz = clamp(float(hz), EQ_MIN_HZ, EQ_MAX_HZ)
    return clamp(math.log10(hz / EQ_MIN_HZ) / _EQ_LOG_SPAN, 0.0, 1.0)


def _ratio_to_hz(ratio: float) -> float:
    ratio = clamp(float(ratio), 0.0, 1.0)
    return EQ_MIN_HZ * (10.0 ** (ratio * _EQ_LOG_SPAN))


def _fmt_hz(hz: float) -> str:
    hz = float(hz)
    if hz >= 10000.0:
        return f"{hz / 1000.0:.0f}k"
    if hz >= 1000.0:
        v = hz / 1000.0
        return f"{v:.1f}k".replace(".0k", "k")
    return str(int(round(hz)))


def _spec_val_to_ratio(spec: FieldSpec, val: float) -> float:
    val = clamp(float(val), spec.lo, spec.hi)
    if spec.log_scale and spec.lo > 0.0 and spec.hi > spec.lo:
        return clamp(math.log(val / spec.lo) / math.log(spec.hi / spec.lo), 0.0, 1.0)
    return clamp((val - spec.lo) / max(1e-6, spec.hi - spec.lo), 0.0, 1.0)


def _spec_ratio_to_val(spec: FieldSpec, ratio: float) -> float:
    ratio = clamp(float(ratio), 0.0, 1.0)
    if spec.log_scale and spec.lo > 0.0 and spec.hi > spec.lo:
        val = spec.lo * ((spec.hi / spec.lo) ** ratio)
    else:
        val = spec.lo + ratio * (spec.hi - spec.lo)
    if spec.is_int:
        return float(int(round(clamp(val, spec.lo, spec.hi))))
    return round(clamp(val, spec.lo, spec.hi), max(spec.decimals, 2))


class SettingsPage:
    """Dedicated Settings page for configuring pet count, frequencies, click-through, FPS, and per-pet params."""

    def __init__(self) -> None:
        self.focused_attr: Optional[str] = None
        self.edit_text: str = ""
        self.cursor_blink: float = 0.0

        # Cached interactive rects rebuilt each draw so the page adapts seamlessly to any window size
        self._btn_back = Button(pygame.Rect(0, 0, 10, 10), t("btn_back_stage"), active=True)
        self._btn_update = Button(pygame.Rect(0, 0, 10, 10), t("btn_update_check"))
        self._btn_help = Button(pygame.Rect(0, 0, 10, 10), "?")
        self._ver_rect = pygame.Rect(0, 0, 0, 0)
        self.info_open: bool = False
        self._info_panel_rect = pygame.Rect(0, 0, 0, 0)
        self._info_close_rect = pygame.Rect(0, 0, 0, 0)
        self._btn_reset = Button(pygame.Rect(0, 0, 10, 10), t("btn_reset_all"))
        self._count_btns: List[Tuple[int, Button]] = []
        self._btn_fps = Button(pygame.Rect(0, 0, 10, 10), "60 fps")
        self._btn_click_through = Button(pygame.Rect(0, 0, 10, 10), t("label_click_through"))
        self._btn_topmost = Button(pygame.Rect(0, 0, 10, 10), t("label_topmost"))
        self._btn_obs_bureau = Button(pygame.Rect(0, 0, 10, 10), t("label_bureau_obs"))
        self._btn_effects = Button(pygame.Rect(0, 0, 10, 10), t("label_effects"))
        self._btn_idle_walk = Button(pygame.Rect(0, 0, 10, 10), t("label_idle_walk"))
        self._btn_bureau_rings = Button(pygame.Rect(0, 0, 10, 10), t("label_bureau_rings"))
        self._btn_start_bureau = Button(pygame.Rect(0, 0, 10, 10), t("label_start_bureau"))
        self._btn_support = Button(pygame.Rect(0, 0, 10, 10), t("btn_support"), active=True, accent=(255, 94, 91))
        self._pet_tabs: List[Tuple[int, Button]] = []
        self._lang_btns: List[Tuple[str, Button]] = []
        self.theme_dropdown_open: bool = False
        self._theme_dropdown_rect: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self._theme_menu_rect: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self._theme_item_rects: List[Tuple[str, pygame.Rect]] = []
        self._btn_gallery = Button(pygame.Rect(0, 0, 10, 10), t("btn_mascot_fmt", name="..."))
        self._btn_source_pet = Button(pygame.Rect(0, 0, 10, 10), t("btn_source"))
        self._btn_mirror = Button(pygame.Rect(0, 0, 10, 10), t("btn_mirror"))
        self._btn_spin = Button(pygame.Rect(0, 0, 10, 10), t("btn_spin"))
        self._btn_reset_pet = Button(pygame.Rect(0, 0, 10, 10), t("btn_reset_pet"))
        self._preset_btns: List[Tuple[str, float, float, Dict[str, float], Button]] = []

        # Interactive VU-meter marker dragging ("threshold" | "peak_threshold" | None)
        self._meter_rect: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self._dragging_meter_attr: Optional[str] = None

        # Interactive EQ Visualizer band cursors dragging ("min" | "max" | "band" | None)
        self._eq_panel_rect: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self._eq_plot_rect: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self._dragging_eq_mode: Optional[str] = None
        self._eq_drag_start_ratio: float = 0.0
        self._eq_drag_init_min_r: float = 0.0
        self._eq_drag_init_max_r: float = 1.0
        # Gravity-falling peak-hold dots for silky studio-RTA feel
        self._eq_peaks: np.ndarray = np.zeros(72, dtype=np.float32)
        self._eq_peak_hold: np.ndarray = np.zeros(72, dtype=np.float32)
        self._eq_peak_vel: np.ndarray = np.zeros(72, dtype=np.float32)

        # Inline per-parameter slider dragging
        self._dragging_slider: Optional[Tuple[FieldSpec, pygame.Rect]] = None

        # Double-click to replace a numeric field + press-and-hold repeat on -/+ buttons
        self._replace_mode: bool = False
        self._last_input_click_attr: Optional[str] = None
        self._last_input_click_time: float = -1.0
        self._hold_attr: Optional[str] = None
        self._hold_dir: int = 0
        self._hold_rect: Optional[pygame.Rect] = None
        self._hold_timer: float = 0.0
        self._hold_delay: float = 0.38
        self._hold_interval: float = 0.055

        # Per-field rects: (spec, input_rect, minus_rect, plus_rect, slider_rect, row_rect)
        self._field_widgets: List[
            Tuple[FieldSpec, pygame.Rect, pygame.Rect, pygame.Rect, pygame.Rect, pygame.Rect]
        ] = []
        self._all_specs: List[FieldSpec] = LEFT_FIELDS + RIGHT_FIELDS

    def clear_focus(self, pet_cfg: Optional[PetConfig] = None) -> None:
        if self.focused_attr is not None and pet_cfg is not None:
            self._commit_text(pet_cfg)
        self.focused_attr = None
        self.edit_text = ""
        self._replace_mode = False
        self._hold_attr = None
        self._dragging_meter_attr = None
        self._dragging_eq_mode = None
        self._dragging_slider = None
        self.theme_dropdown_open = False

    def update_hold(
        self,
        dt: float,
        settings: AppSettings,
        selected_pet_idx: int,
        callbacks: Optional[dict[str, Callable]] = None,
    ) -> None:
        """Press-and-hold repeat for the -/+ buttons (initial delay, then gradual repeat)."""
        if self._hold_attr is None:
            return
        spec = next((s for s in self._all_specs if s.attr == self._hold_attr), None)
        pressed = pygame.mouse.get_pressed(num_buttons=3)[0]
        mpos = pygame.mouse.get_pos()
        if spec is None or not pressed or (self._hold_rect is not None and not self._hold_rect.collidepoint(mpos)):
            self._hold_attr = None
            return
        pet_cfg = settings.pets[selected_pet_idx]
        self._hold_timer += dt
        changed = False
        while self._hold_timer >= self._hold_delay:
            self._hold_timer -= self._hold_delay
            self._nudge_field(pet_cfg, spec, self._hold_dir)
            self._hold_delay = self._hold_interval
            changed = True
        if changed and callbacks is not None:
            callbacks["on_settings_changed"]()

    def _start_hold(self, spec: FieldSpec, direction: int, rect: pygame.Rect) -> None:
        self._hold_attr = spec.attr
        self._hold_dir = direction
        self._hold_rect = rect
        self._hold_timer = 0.0
        self._hold_delay = 0.38

    def _commit_text(self, pet_cfg: PetConfig) -> bool:
        if self.focused_attr is None:
            return False
        spec = next((s for s in self._all_specs if s.attr == self.focused_attr), None)
        if spec is None:
            return False
        raw = self.edit_text.strip().replace(",", ".")
        try:
            val = float(raw)
        except ValueError:
            return False
        val = clamp(val, spec.lo, spec.hi)
        setattr(pet_cfg, spec.attr, int(round(val)) if spec.is_int else val)
        pet_cfg.sanitize()
        return True

    def _step_multiplier(self) -> float:
        mods = pygame.key.get_mods()
        if mods & pygame.KMOD_SHIFT:
            return 5.0
        if mods & pygame.KMOD_CTRL:
            return 0.2
        return 1.0

    def _nudge_field(self, pet_cfg: PetConfig, spec: FieldSpec, direction: int) -> None:
        cur = float(getattr(pet_cfg, spec.attr))
        mult = self._step_multiplier()
        delta = direction * spec.step * mult
        if spec.is_int and abs(delta) < 1.0:
            delta = float(direction)
        new_val = clamp(cur + delta, spec.lo, spec.hi)
        if spec.is_int:
            setattr(pet_cfg, spec.attr, int(round(new_val)))
        else:
            setattr(pet_cfg, spec.attr, round(new_val, 4))
        pet_cfg.sanitize()
        if self.focused_attr == spec.attr:
            self.edit_text = _fmt_value(spec, float(getattr(pet_cfg, spec.attr)))

    def _update_meter_drag(self, pet_cfg: PetConfig, mouse_x: int) -> None:
        if self._dragging_meter_attr is None or self._meter_rect.width <= 0:
            return
        ratio = clamp((mouse_x - self._meter_rect.left) / float(self._meter_rect.width), 0.0, 1.0)
        if self._dragging_meter_attr == "threshold":
            pet_cfg.threshold = round(clamp(ratio, 0.0, 0.95), 2)
        elif self._dragging_meter_attr == "peak_threshold":
            pet_cfg.peak_threshold = round(clamp(ratio, 0.0, 1.0), 2)
        pet_cfg.sanitize()

    def _update_eq_drag(self, pet_cfg: PetConfig, mouse_x: int) -> None:
        if self._dragging_eq_mode is None or self._eq_plot_rect.width <= 0:
            return
        ratio = clamp((mouse_x - self._eq_plot_rect.left) / float(self._eq_plot_rect.width), 0.0, 1.0)
        if self._dragging_eq_mode == "min":
            hz = _ratio_to_hz(ratio)
            pet_cfg.freq_min = float(int(round(clamp(hz, 20.0, min(18000.0, pet_cfg.freq_max - 10.0)))))
        elif self._dragging_eq_mode == "max":
            hz = _ratio_to_hz(ratio)
            pet_cfg.freq_max = float(int(round(clamp(hz, max(30.0, pet_cfg.freq_min + 10.0), 20000.0))))
        elif self._dragging_eq_mode == "band":
            delta = ratio - self._eq_drag_start_ratio
            span = self._eq_drag_init_max_r - self._eq_drag_init_min_r
            new_min_r = clamp(self._eq_drag_init_min_r + delta, 0.0, max(0.0, 1.0 - span))
            new_max_r = clamp(new_min_r + span, min(1.0, new_min_r + 0.02), 1.0)
            pet_cfg.freq_min = float(int(round(_ratio_to_hz(new_min_r))))
            pet_cfg.freq_max = float(int(round(_ratio_to_hz(new_max_r))))
        pet_cfg.sanitize()

    def _update_slider_drag(self, pet_cfg: PetConfig, mouse_x: int) -> None:
        if self._dragging_slider is None:
            return
        spec, s_rect = self._dragging_slider
        if s_rect.width <= 0:
            return
        ratio = clamp((mouse_x - s_rect.left) / float(s_rect.width), 0.0, 1.0)
        val = _spec_ratio_to_val(spec, ratio)
        setattr(pet_cfg, spec.attr, int(round(val)) if spec.is_int else val)
        pet_cfg.sanitize()
        if self.focused_attr == spec.attr:
            self.edit_text = _fmt_value(spec, float(getattr(pet_cfg, spec.attr)))

    def _handle_key_down(
        self,
        event: pygame.event.Event,
        pet_cfg: PetConfig,
        callbacks: dict[str, Callable],
    ) -> bool:
        if self.focused_attr is not None:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._commit_text(pet_cfg)
                self.focused_attr = None
                self._replace_mode = False
                callbacks["on_settings_changed"]()
                return True
            if event.key == pygame.K_ESCAPE:
                self.focused_attr = None
                self.edit_text = ""
                self._replace_mode = False
                return True
            if event.key == pygame.K_TAB:
                self._commit_text(pet_cfg)
                callbacks["on_settings_changed"]()
                idx = next((i for i, s in enumerate(self._all_specs) if s.attr == self.focused_attr), 0)
                nxt = self._all_specs[(idx + (1 if not (event.mod & pygame.KMOD_SHIFT) else -1)) % len(self._all_specs)]
                self.focused_attr = nxt.attr
                self.edit_text = _fmt_value(nxt, float(getattr(pet_cfg, nxt.attr)))
                self._replace_mode = False
                return True
            if event.key == pygame.K_BACKSPACE:
                if self._replace_mode:
                    self.edit_text = ""
                    self._replace_mode = False
                else:
                    self.edit_text = self.edit_text[:-1]
                return True
            if event.unicode and event.unicode in "0123456789.-,":
                ch = "." if event.unicode == "," else event.unicode
                if self._replace_mode:
                    self.edit_text = ch
                    self._replace_mode = False
                elif len(self.edit_text) < 12:
                    self.edit_text += ch
                return True
            return True

        if event.key in (pygame.K_ESCAPE, pygame.K_s):
            callbacks["on_close"]()
            return True
        return False

    def _handle_left_click(
        self,
        pos: Tuple[int, int],
        settings: AppSettings,
        pet_cfg: PetConfig,
        callbacks: dict[str, Callable],
    ) -> bool:
        if self.focused_attr is not None:
            self._commit_text(pet_cfg)
            self.focused_attr = None
            self._replace_mode = False
            callbacks["on_settings_changed"]()

        # Direct drag on live VU-meter to adjust Threshold (gold) or Peak threshold (cyan)
        if self._meter_rect.width > 0 and self._meter_rect.inflate(10, 18).collidepoint(pos):
            th_x = self._meter_rect.left + int(self._meter_rect.width * clamp(pet_cfg.threshold, 0.0, 1.0))
            pk_x = self._meter_rect.left + int(self._meter_rect.width * clamp(pet_cfg.peak_threshold, 0.0, 1.0))
            self._dragging_meter_attr = "threshold" if abs(pos[0] - th_x) <= abs(pos[0] - pk_x) else "peak_threshold"
            self._update_meter_drag(pet_cfg, pos[0])
            callbacks["on_settings_changed"]()
            return True

        # Direct drag on Live EQ Visualizer (left = Freq min, right = Freq max, inside = slide band)
        if self._eq_plot_rect.width > 0 and self._eq_plot_rect.inflate(12, 22).collidepoint(pos):
            min_r = _hz_to_ratio(pet_cfg.freq_min)
            max_r = _hz_to_ratio(pet_cfg.freq_max)
            x_min = self._eq_plot_rect.left + int(self._eq_plot_rect.width * min_r)
            x_max = self._eq_plot_rect.left + int(self._eq_plot_rect.width * max_r)
            d_min = abs(pos[0] - x_min)
            d_max = abs(pos[0] - x_max)
            if d_min <= 12 and d_min <= d_max:
                self._dragging_eq_mode = "min"
            elif d_max <= 12:
                self._dragging_eq_mode = "max"
            elif x_min < pos[0] < x_max:
                self._dragging_eq_mode = "band"
                self._eq_drag_start_ratio = clamp(
                    (pos[0] - self._eq_plot_rect.left) / float(self._eq_plot_rect.width), 0.0, 1.0
                )
                self._eq_drag_init_min_r = min_r
                self._eq_drag_init_max_r = max_r
            else:
                self._dragging_eq_mode = "min" if d_min <= d_max else "max"
            self._update_eq_drag(pet_cfg, pos[0])
            callbacks["on_settings_changed"]()
            return True

        if self._btn_back.hit(pos):
            callbacks["on_close"]()
            return True
        if self._btn_help.hit(pos):
            self.info_open = True
            return True
        if self._ver_rect.width > 0 and self._ver_rect.collidepoint(pos) and "on_open_whats_new" in callbacks:
            callbacks["on_open_whats_new"]()
            return True
        if self._btn_update.hit(pos) and "on_update_action" in callbacks:
            callbacks["on_update_action"]()
            return True

        for lang_code, lang_btn in self._lang_btns:
            if lang_btn.hit(pos):
                if lang_code != settings.language:
                    callbacks["on_set_language"](lang_code)
                return True
        if self._btn_reset.hit(pos):
            callbacks["on_reset_defaults"]()
            return True

        for n, btn in self._count_btns:
            if btn.hit(pos):
                callbacks["on_set_num_pets"](n)
                return True

        if self._theme_dropdown_rect.width > 0 and self._theme_dropdown_rect.collidepoint(pos):
            self.theme_dropdown_open = not self.theme_dropdown_open
            return True

        if self._btn_fps.hit(pos):
            cur_idx = FRAME_RATE_OPTIONS.index(settings.frame_rate) if settings.frame_rate in FRAME_RATE_OPTIONS else 1
            settings.frame_rate = FRAME_RATE_OPTIONS[(cur_idx + 1) % len(FRAME_RATE_OPTIONS)]
            callbacks["on_settings_changed"]()
            return True

        simple_btn_actions = (
            (self._btn_click_through, "on_toggle_click_through"),
            (self._btn_topmost, "on_toggle_topmost"),
            (self._btn_obs_bureau, "on_toggle_obs_bureau"),
            (self._btn_start_bureau, "on_toggle_start_bureau"),
            (self._btn_effects, "on_toggle_effects"),
            (self._btn_idle_walk, "on_toggle_idle_walk"),
            (self._btn_bureau_rings, "on_toggle_bureau_shockwave"),
            (self._btn_support, "on_open_support"),
            (self._btn_gallery, "on_open_gallery"),
            (self._btn_source_pet, "on_open_source"),
            (self._btn_mirror, "on_toggle_mirror"),
            (self._btn_spin, "on_toggle_spin"),
            (self._btn_reset_pet, "on_reset_pet"),
        )
        for btn, cb_key in simple_btn_actions:
            if btn.hit(pos) and cb_key in callbacks:
                callbacks[cb_key]()
                return True

        for idx, btn in self._pet_tabs:
            if btn.hit(pos):
                callbacks["on_select_pet"](idx)
                return True

        for name_key, fmin, fmax, pvals, btn in self._preset_btns:
            if btn.hit(pos):
                pet_cfg.name = t(name_key)
                pet_cfg.freq_min = fmin
                pet_cfg.freq_max = fmax
                for attr, val in pvals.items():
                    setattr(pet_cfg, attr, val)
                pet_cfg.sanitize()
                callbacks["on_settings_changed"]()
                return True

        for spec, inp_r, minus_r, plus_r, slider_r, _ in self._field_widgets:
            if slider_r.width > 0 and slider_r.inflate(8, 10).collidepoint(pos):
                self._dragging_slider = (spec, slider_r)
                self._update_slider_drag(pet_cfg, pos[0])
                callbacks["on_settings_changed"]()
                return True
            if minus_r.collidepoint(pos):
                self._nudge_field(pet_cfg, spec, -1)
                self._start_hold(spec, -1, minus_r)
                callbacks["on_settings_changed"]()
                return True
            if plus_r.collidepoint(pos):
                self._nudge_field(pet_cfg, spec, 1)
                self._start_hold(spec, 1, plus_r)
                callbacks["on_settings_changed"]()
                return True
            if inp_r.collidepoint(pos):
                now = pygame.time.get_ticks() / 1000.0
                is_double = (
                    self._last_input_click_attr == spec.attr and 0.0 <= now - self._last_input_click_time <= 0.45
                )
                self.focused_attr = spec.attr
                self.edit_text = _fmt_value(spec, float(getattr(pet_cfg, spec.attr)))
                self.cursor_blink = 0.0
                self._replace_mode = is_double
                self._last_input_click_attr = spec.attr
                self._last_input_click_time = now
                return True

        return False

    def handle_event(
        self,
        event: pygame.event.Event,
        settings: AppSettings,
        selected_pet_idx: int,
        callbacks: dict[str, Callable],
    ) -> bool:
        """Process input events on the Settings page. Returns True if event was consumed."""
        pet_cfg = settings.pets[selected_pet_idx]

        # Help / shortcuts overlay is modal: it swallows every event until closed (×, Esc or click outside)
        if self.info_open:
            if (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE) or (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and (self._info_close_rect.collidepoint(event.pos) or not self._info_panel_rect.collidepoint(event.pos))
            ):
                self.info_open = False
            return True

        # Theme dropdown list intercepts clicks & Escape/Up/Down/Enter while open
        if self.theme_dropdown_open:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.theme_dropdown_open = False
                elif event.key in (pygame.K_DOWN, pygame.K_UP):
                    cur_i = THEME_ORDER.index(settings.theme) if settings.theme in THEME_ORDER else 0
                    step = 1 if event.key == pygame.K_DOWN else -1
                    nxt = THEME_ORDER[(cur_i + step) % len(THEME_ORDER)]
                    if "on_set_theme" in callbacks:
                        callbacks["on_set_theme"](nxt)
                return True
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                for theme_key, item_rect in self._theme_item_rects:
                    if item_rect.collidepoint(pos):
                        if theme_key != settings.theme and "on_set_theme" in callbacks:
                            callbacks["on_set_theme"](theme_key)
                        self.theme_dropdown_open = False
                        return True
                # Clicking trigger again or clicking anywhere outside closes the dropdown cleanly
                self.theme_dropdown_open = False
                return True
            return event.type == pygame.MOUSEWHEEL

        if event.type == pygame.KEYDOWN:
            return self._handle_key_down(event, pet_cfg, callbacks)

        if event.type == pygame.MOUSEWHEEL:
            mpos = pygame.mouse.get_pos()
            if self._theme_dropdown_rect.width > 0 and self._theme_dropdown_rect.collidepoint(mpos):
                cur_i = THEME_ORDER.index(settings.theme) if settings.theme in THEME_ORDER else 0
                step = -1 if event.y > 0 else 1
                nxt = THEME_ORDER[(cur_i + step) % len(THEME_ORDER)]
                if "on_set_theme" in callbacks:
                    callbacks["on_set_theme"](nxt)
                return True
            for spec, inp_r, _, _, _, row_r in self._field_widgets:
                if row_r.collidepoint(mpos) or inp_r.collidepoint(mpos):
                    self._nudge_field(pet_cfg, spec, 1 if event.y > 0 else -1)
                    callbacks["on_settings_changed"]()
                    return True
            return False

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            changed_drag = False
            if self._dragging_meter_attr is not None:
                self._dragging_meter_attr = None
                changed_drag = True
            if self._dragging_eq_mode is not None:
                self._dragging_eq_mode = None
                changed_drag = True
            if self._dragging_slider is not None:
                self._dragging_slider = None
                changed_drag = True
            if changed_drag:
                callbacks["on_settings_changed"]()
                return True
            return False

        if event.type == pygame.MOUSEMOTION:
            if self._dragging_meter_attr is not None:
                self._update_meter_drag(pet_cfg, event.pos[0])
                return True
            if self._dragging_eq_mode is not None:
                self._update_eq_drag(pet_cfg, event.pos[0])
                return True
            if self._dragging_slider is not None:
                self._update_slider_drag(pet_cfg, event.pos[0])
                return True
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self._handle_left_click(event.pos, settings, pet_cfg, callbacks)

        return False

    def _draw_header(
        self,
        surface: pygame.Surface,
        w: int,
        settings: AppSettings,
        fonts: dict[str, pygame.font.Font],
        mouse_pos: Tuple[int, int],
        updater: Optional[AutoUpdater],
    ) -> None:
        th = get_theme()
        f_title = fonts["title"]
        f_bold = fonts["bold"]
        f_sm = fonts["small"]
        f_sm_b = fonts["small_bold"]

        if th.retro_bevel:
            bar = pygame.Rect(8, 10, w - 16, 42)
            draw_themed_rect(surface, bar, th.panel_bg, th.panel_border, border_radius=0)
            hdr_w = f_title.size(t("settings_title"))[0] + 18
            title_strip = pygame.Rect(bar.left + 5, bar.top + 5, hdr_w, bar.height - 10)
            pygame.draw.rect(surface, th.btn_active, title_strip)
            hdr = f_title.render(t("settings_title"), True, th.text_on_accent)
            surface.blit(hdr, (title_strip.left + 9, title_strip.centery - hdr.get_height() // 2))
            ver_x = title_strip.right + 8
        else:
            hdr = f_title.render(t("settings_title"), True, th.text_main)
            surface.blit(hdr, (24, 16))
            ver_x = 24 + hdr.get_width() + 8
        ver_text = f"v{APP_VERSION}"
        ver_w = f_sm.size(ver_text)[0] + 12
        self._ver_rect = pygame.Rect(ver_x - 4, 20, ver_w, 22)
        ver_hov = self._ver_rect.collidepoint(mouse_pos)
        if ver_hov:
            pygame.draw.rect(surface, th.btn_hover, self._ver_rect, border_radius=7)
            pygame.draw.rect(surface, th.accent_cyan, self._ver_rect, width=1, border_radius=7)
        ver_surf = f_sm.render(ver_text, True, th.accent_cyan if ver_hov else th.text_muted)
        surface.blit(ver_surf, ver_surf.get_rect(center=self._ver_rect.center))

        self._btn_back = Button(pygame.Rect(w - 144, 16, 122, 30), t("btn_back_stage"), active=True)
        self._btn_back.draw(surface, f_bold, mouse_pos)

        self._lang_btns = []
        lx = self._btn_back.rect.left - 8
        for lang_code in ("en", "fr"):
            lx -= 40
            lb = Button(
                pygame.Rect(lx, 16, 40, 30), t(f"lang_code_{lang_code}"), active=(settings.language == lang_code)
            )
            lb.draw(surface, f_bold, mouse_pos)
            self._lang_btns.append((lang_code, lb))
            lx -= 4
        lang_lbl = f_bold.render(t("label_language"), True, th.text_main)
        lang_x = lx - 6 - lang_lbl.get_width()
        surface.blit(lang_lbl, (lang_x, 22))

        upd_label = t("btn_update_check")
        upd_active = False
        upd_accent: Optional[Tuple[int, int, int]] = None
        if updater is not None:
            ust = updater.state
            uinfo = updater.available_update
            if ust == "checking":
                upd_label = t("btn_update_checking")
            elif ust == "available" and uinfo is not None:
                upd_label = t("btn_update_avail", ver=uinfo.version)
                upd_active = True
                upd_accent = (34, 156, 84)
            elif ust in ("downloading", "verifying"):
                upd_label = t("btn_update_dl", pct=int(round(updater.progress * 100)))
                upd_active = True
                upd_accent = (44, 128, 152)
            elif ust == "ready" and uinfo is not None:
                upd_label = t("btn_update_install", ver=uinfo.version)
                upd_active = True
                upd_accent = (34, 156, 84)
        upd_w = max(78, min(118, f_sm_b.size(upd_label)[0] + 22))
        self._btn_update = Button(
            pygame.Rect(lang_x - 10 - upd_w, 16, upd_w, 30),
            upd_label,
            active=upd_active,
            accent=upd_accent,
        )
        self._btn_update.draw(surface, f_sm_b, mouse_pos)

        self._btn_help = Button(pygame.Rect(self._btn_update.rect.left - 8 - 34, 16, 34, 30), "?")
        self._btn_help.draw(surface, f_bold, mouse_pos)

        sup_label = t("btn_support")
        sup_w = f_sm_b.size(sup_label)[0] + 26
        sup_x = self._ver_rect.right + 10
        if sup_x + sup_w <= self._btn_help.rect.left - 8:
            self._btn_support = Button(
                pygame.Rect(sup_x, 16, sup_w, 30), sup_label, active=True, accent=th.toggle_support
            )
            self._btn_support.draw(surface, f_sm_b, mouse_pos)
        else:
            self._btn_support = Button(pygame.Rect(0, 0, 0, 0), sup_label, enabled=False)

    def _draw_global_card(
        self,
        surface: pygame.Surface,
        w: int,
        settings: AppSettings,
        fonts: dict[str, pygame.font.Font],
        mouse_pos: Tuple[int, int],
    ) -> None:
        th = get_theme()
        f_bold = fonts["bold"]
        f_sm = fonts["small"]
        f_sm_b = fonts["small_bold"]

        g_card = pygame.Rect(20, 54, w - 40, 140)
        draw_themed_rect(surface, g_card, th.panel_bg, th.panel_border, border_radius=14)

        lbl_cnt = f_bold.render(t("label_num_pets"), True, th.text_main)
        surface.blit(lbl_cnt, (36, 65))
        self._count_btns = []
        cx = 166
        for n in range(1, 7):
            b = Button(pygame.Rect(cx, 60, 34, 26), str(n), active=(settings.num_pets == n))
            b.draw(surface, f_bold, mouse_pos)
            self._count_btns.append((n, b))
            cx += 40

        self._btn_reset = Button(pygame.Rect(w - 34 - 84, 60, 84, 26), t("btn_reset_all"))
        self._btn_fps = Button(
            pygame.Rect(self._btn_reset.rect.left - 8 - 96, 60, 96, 26), t("fps_value", fps=settings.frame_rate)
        )
        lbl_fps = f_bold.render(t("label_frame_rate"), True, th.text_main)
        surface.blit(lbl_fps, (self._btn_fps.rect.left - 10 - lbl_fps.get_width(), 65))
        self._btn_fps.draw(surface, f_bold, mouse_pos)
        self._btn_reset.draw(surface, f_bold, mouse_pos)

        g_gap = 6
        g_inset = 16
        row2 = [
            (
                "_btn_click_through",
                f"{t('label_click_through')} : {t('on') if settings.click_through else t('off')}",
                settings.click_through,
                th.toggle_pink,
            ),
            (
                "_btn_topmost",
                f"{t('label_topmost')} : {t('on') if settings.always_on_top else t('off')}",
                settings.always_on_top,
                th.toggle_teal,
            ),
            (
                "_btn_obs_bureau",
                f"{t('label_bureau_obs')} : {t('on') if settings.obs_visible_bureau else t('off')}",
                settings.obs_visible_bureau,
                th.toggle_green,
            ),
            (
                "_btn_start_bureau",
                f"{t('label_start_bureau')} : {t('on') if settings.start_in_bureau else t('off')}",
                settings.start_in_bureau,
                th.toggle_purple,
            ),
            (
                "_btn_effects",
                f"{t('label_effects')} : {t('on') if settings.show_visualizer else t('off')}",
                settings.show_visualizer,
                th.toggle_blue,
            ),
        ]
        g_need = [f_sm_b.size(lbl)[0] + 16 for _, lbl, _, _ in row2]
        g_avail = g_card.width - g_inset * 2 - g_gap * (len(row2) - 1)
        if sum(g_need) > g_avail:
            g_gap = 4
            g_inset = 12
            g_need = [f_sm_b.size(lbl)[0] + 14 for _, lbl, _, _ in row2]
            g_avail = g_card.width - g_inset * 2 - g_gap * (len(row2) - 1)
        g_extra = max(0, (g_avail - sum(g_need)) // len(row2))
        g_widths = [bw + g_extra for bw in g_need]
        if sum(g_widths) > g_avail:
            g_widths = [max(44, int(bw * g_avail / max(1, sum(g_need)))) for bw in g_need]
        g_widths[-1] += g_avail - sum(g_widths)
        gx = g_card.left + g_inset
        for (attr, lbl, active, accent), bw in zip(row2, g_widths, strict=True):
            btn = Button(pygame.Rect(gx, 93, bw, 26), lbl, active=active, accent=accent)
            btn.draw(surface, f_sm_b, mouse_pos)
            setattr(self, attr, btn)
            gx += bw + g_gap

        # Row 2b: all-pets behaviour toggles (idle stroll before sleep + Bureau shockwave ring)
        row2b = [
            (
                "_btn_idle_walk",
                f"{t('label_idle_walk')} : {t('on') if settings.idle_walk_enabled else t('off')}",
                settings.idle_walk_enabled,
                th.toggle_pink,
            ),
            (
                "_btn_bureau_rings",
                f"{t('label_bureau_rings')} : {t('on') if settings.bureau_shockwave else t('off')}",
                settings.bureau_shockwave,
                th.toggle_teal,
            ),
        ]
        bx = g_card.left + g_inset
        for attr, lbl, active, accent in row2b:
            bw = f_sm_b.size(lbl)[0] + 22
            btn = Button(pygame.Rect(bx, 123, bw, 26), lbl, active=active, accent=accent)
            btn.draw(surface, f_sm_b, mouse_pos)
            setattr(self, attr, btn)
            bx += bw + 6

        # Row 3: Compact Theme dropdown combobox + right-aligned hotkeys hint
        row3_y = 156
        lbl_theme = f_sm_b.render(t("label_theme"), True, th.text_main)
        surface.blit(lbl_theme, (g_card.left + g_inset, row3_y + 6))

        dd_x = g_card.left + g_inset + lbl_theme.get_width() + 10
        dd_w = min(230, max(170, g_card.width // 3))
        dd_rect = pygame.Rect(dd_x, row3_y, dd_w, 28)
        self._theme_dropdown_rect = dd_rect

        cur_th = get_theme_by_key(settings.theme)
        dd_hov = dd_rect.collidepoint(mouse_pos)
        dd_bg = th.input_bg if th.retro_bevel else (th.btn_hover if (dd_hov or self.theme_dropdown_open) else th.btn_bg)
        dd_bd = th.accent_cyan if (dd_hov or self.theme_dropdown_open) else th.panel_border
        draw_themed_rect(
            surface,
            dd_rect,
            dd_bg,
            dd_bd,
            border_radius=8,
            border_width=2 if self.theme_dropdown_open else 1,
            sunken=th.retro_bevel,
        )

        # Dual-color swatch inside the dropdown trigger
        sw_x = dd_rect.left + 13
        sw_y = dd_rect.centery
        pygame.draw.circle(surface, cur_th.swatch_bg, (sw_x, sw_y), 6)
        pygame.draw.circle(surface, cur_th.swatch_accent, (sw_x, sw_y), 3)
        pygame.draw.circle(surface, th.panel_border, (sw_x, sw_y), 6, width=1)

        arrow_box_w = 24
        name_str = truncate_text(f_sm_b, t(cur_th.name_key), dd_rect.width - 26 - arrow_box_w)
        name_surf = f_sm_b.render(name_str, True, th.text_main)
        surface.blit(name_surf, (dd_rect.left + 25, dd_rect.centery - name_surf.get_height() // 2))

        if th.retro_bevel:
            # Classic Win95 raised arrow button on right edge of combobox
            ab = pygame.Rect(dd_rect.right - 22, dd_rect.top + 2, 20, dd_rect.height - 4)
            draw_themed_rect(surface, ab, th.btn_bg, th.panel_border, border_radius=0, sunken=self.theme_dropdown_open)
            cx_ch, cy_ch = ab.centerx, ab.centery
        else:
            cx_ch, cy_ch = dd_rect.right - 14, dd_rect.centery

        chev_col = th.accent_cyan if (dd_hov or self.theme_dropdown_open) else th.text_muted
        if self.theme_dropdown_open:
            pts = [(cx_ch - 4, cy_ch + 2), (cx_ch + 4, cy_ch + 2), (cx_ch, cy_ch - 3)]
        else:
            pts = [(cx_ch - 4, cy_ch - 2), (cx_ch + 4, cy_ch - 2), (cx_ch, cy_ch + 3)]
        pygame.draw.polygon(surface, chev_col, pts)

        # Subtle hotkeys hint to the right of the dropdown
        hint_x = dd_rect.right + 14
        hint_avail = g_card.right - g_inset - hint_x
        if hint_avail >= 120:
            hk_str = truncate_text(f_sm, t("hint_hotkeys"), hint_avail)
            hk_surf = f_sm.render(hk_str, True, th.text_muted)
            surface.blit(hk_surf, (g_card.right - g_inset - hk_surf.get_width(), row3_y + 7))

    def _draw_theme_dropdown_menu(
        self,
        surface: pygame.Surface,
        settings: AppSettings,
        fonts: dict[str, pygame.font.Font],
        mouse_pos: Tuple[int, int],
    ) -> None:
        """Floating dropdown list rendered above the Settings page when open."""
        if not self.theme_dropdown_open or self._theme_dropdown_rect.width <= 0:
            self._theme_menu_rect = pygame.Rect(0, 0, 0, 0)
            self._theme_item_rects = []
            return

        th = get_theme()
        f_sm = fonts["small"]
        f_sm_b = fonts["small_bold"]
        row_h = 28
        pad = 4
        menu_w = max(self._theme_dropdown_rect.width, 210)
        menu_h = len(THEME_ORDER) * row_h + pad * 2
        menu_x = self._theme_dropdown_rect.left
        menu_y = self._theme_dropdown_rect.bottom + 3
        sw, sh = surface.get_size()
        if menu_x + menu_w > sw - 12:
            menu_x = max(12, sw - 12 - menu_w)
        if menu_y + menu_h > sh - 12:
            menu_y = max(12, self._theme_dropdown_rect.top - menu_h - 3)

        menu_rect = pygame.Rect(menu_x, menu_y, menu_w, menu_h)
        self._theme_menu_rect = menu_rect

        # Subtle drop shadow behind floating list
        if not th.retro_bevel:
            shadow = pygame.Surface((menu_rect.width + 10, menu_rect.height + 10), pygame.SRCALPHA)
            pygame.draw.rect(shadow, (0, 0, 0, 95), shadow.get_rect(), border_radius=12)
            surface.blit(shadow, (menu_rect.left - 5, menu_rect.top - 2))

        draw_themed_rect(surface, menu_rect, th.panel_alt_bg, th.accent_cyan, border_radius=10, border_width=1)

        self._theme_item_rects = []
        y = menu_rect.top + pad
        for t_key in THEME_ORDER:
            cand = get_theme_by_key(t_key)
            item_r = pygame.Rect(menu_rect.left + pad, y, menu_rect.width - pad * 2, row_h)
            is_cur = settings.theme == t_key
            hov = item_r.collidepoint(mouse_pos)
            if is_cur:
                bg = th.btn_active
                txt_col = th.text_on_accent
            elif hov:
                bg = th.btn_hover
                txt_col = th.text_main
            else:
                bg = th.panel_alt_bg
                txt_col = th.text_main

            if is_cur or hov:
                pygame.draw.rect(surface, bg, item_r, border_radius=0 if th.retro_bevel else 6)

            sw_x = item_r.left + 12
            sw_y = item_r.centery
            pygame.draw.circle(surface, cand.swatch_bg, (sw_x, sw_y), 6)
            pygame.draw.circle(surface, cand.swatch_accent, (sw_x, sw_y), 3)
            pygame.draw.circle(surface, th.text_on_accent if is_cur else th.panel_border, (sw_x, sw_y), 6, width=1)

            font_use = f_sm_b if is_cur else f_sm
            lbl_str = truncate_text(font_use, t(cand.name_key), item_r.width - 42)
            lbl_surf = font_use.render(lbl_str, True, txt_col)
            surface.blit(lbl_surf, (item_r.left + 24, item_r.centery - lbl_surf.get_height() // 2))

            if is_cur:
                # Crisp checkmark on the right of the active theme row
                cx_m = item_r.right - 14
                cy_m = item_r.centery
                pygame.draw.lines(
                    surface,
                    th.text_on_accent,
                    False,
                    [(cx_m - 4, cy_m), (cx_m - 1, cy_m + 3), (cx_m + 4, cy_m - 3)],
                    2,
                )

            self._theme_item_rects.append((t_key, item_r))
            y += row_h

    def _draw_pet_tabs(
        self,
        surface: pygame.Surface,
        w: int,
        settings: AppSettings,
        selected_pet_idx: int,
        fonts: dict[str, pygame.font.Font],
        mouse_pos: Tuple[int, int],
    ) -> None:
        th = get_theme()
        f_sm = fonts["small"]
        f_sm_b = fonts["small_bold"]
        self._pet_tabs = []
        tab_y = 200
        n_pets = len(settings.pets)
        tab_gap = 8
        tab_w = (w - 40 - tab_gap * (n_pets - 1)) // max(1, n_pets)
        for i, pc in enumerate(settings.pets):
            tx = 20 + i * (tab_w + tab_gap)
            p_col = get_pet_ui_color(i, pc.color)
            if th.retro_bevel:
                accent_bg = p_col
            elif th.pet_palette:
                accent_bg = th.btn_active
            else:
                accent_bg = lerp_color(th.btn_bg, p_col, 0.36 if not th.is_light else 0.50)
            lbl = t("pet_tab_fmt", n=i + 1, name=pc.name)
            btn = Button(pygame.Rect(tx, tab_y, tab_w, 30), lbl, active=(i == selected_pet_idx), accent=accent_bg)
            btn.draw(surface, f_sm_b if btn.active else f_sm, mouse_pos)
            dot_col = th.text_on_accent if (th.retro_bevel and btn.active) else p_col
            pygame.draw.circle(surface, dot_col, (btn.rect.left + 10, btn.rect.centery), 4)
            self._pet_tabs.append((i, btn))

    def _draw_pet_quick_rows(
        self,
        surface: pygame.Surface,
        p_card: pygame.Rect,
        pet_cfg: PetConfig,
        pet_color: Tuple[int, int, int],
        pet_signal: PetAudioSignal,
        mascot_name: str,
        fonts: dict[str, pygame.font.Font],
        mouse_pos: Tuple[int, int],
    ) -> Tuple[int, bool]:
        th = get_theme()
        f_sm = fonts["small"]
        f_sm_b = fonts["small_bold"]
        qy = p_card.top + 8
        compact_q = p_card.width < 700
        g_w = 132 if compact_q else 148
        src_w = 122 if compact_q else 150
        m_w = 80 if compact_q else 86
        s_w = 76 if compact_q else 82
        r_w = 68 if compact_q else 74
        qx = 34
        self._btn_gallery = Button(pygame.Rect(qx, qy, g_w, 28), t("btn_mascot_fmt", name=mascot_name), active=True)
        qx += g_w + 5
        if pet_cfg.source_kind == "demo":
            pet_src_text = t("demo_source_label")
        elif pet_cfg.source_kind in ("window", "device") and pet_cfg.source_label:
            pet_src_text = pet_cfg.source_label
        else:
            pet_src_text = t("source_global_audio_pc")
        self._btn_source_pet = Button(pygame.Rect(qx, qy, src_w, 28), t("btn_source_fmt", src=pet_src_text))
        qx += src_w + 5
        self._btn_mirror = Button(
            pygame.Rect(qx, qy, m_w, 28),
            f"{t('btn_mirror')} : {t('on') if pet_cfg.flip_x else t('off')}",
            active=pet_cfg.flip_x,
            accent=th.toggle_teal,
        )
        qx += m_w + 5
        self._btn_spin = Button(
            pygame.Rect(qx, qy, s_w, 28),
            f"{t('btn_spin')} : {t('on') if pet_cfg.allow_spin else t('off')}",
            active=pet_cfg.allow_spin,
            accent=th.toggle_purple,
        )
        qx += s_w + 5
        self._btn_reset_pet = Button(pygame.Rect(qx, qy, r_w, 28), t("btn_reset_pet"))
        self._btn_gallery.draw(surface, f_sm_b, mouse_pos)
        self._btn_source_pet.draw(surface, f_sm, mouse_pos)
        self._btn_mirror.draw(surface, f_sm_b if pet_cfg.flip_x else f_sm, mouse_pos)
        self._btn_spin.draw(surface, f_sm_b if pet_cfg.allow_spin else f_sm, mouse_pos)
        self._btn_reset_pet.draw(surface, f_sm, mouse_pos)

        meter_x = self._btn_reset_pet.rect.right + 12
        meter_w = max(96, p_card.right - 14 - meter_x)
        meter_rect = pygame.Rect(meter_x, qy + 16, meter_w, 11)
        self._meter_rect = meter_rect
        if self._dragging_meter_attr == "threshold":
            m_text = t("meter_drag_th", val=pet_cfg.threshold)
            m_col = th.accent_gold
        elif self._dragging_meter_attr == "peak_threshold":
            m_text = t("meter_drag_pk", val=pet_cfg.peak_threshold)
            m_col = th.accent_cyan
        else:
            m_text = t("meter_band", fmin=int(pet_cfg.freq_min), fmax=int(pet_cfg.freq_max))
            m_col = lerp_color(pet_color, th.text_main, 0.35) if th.is_light else pet_color
        m_lbl = f_sm_b.render(truncate_text(f_sm_b, m_text, meter_w), True, m_col)
        surface.blit(m_lbl, (meter_x, qy - 4))
        meter_hov = meter_rect.inflate(10, 14).collidepoint(mouse_pos) or (self._dragging_meter_attr is not None)
        pygame.draw.rect(
            surface,
            th.btn_hover if meter_hov else th.track_bg,
            meter_rect,
            border_radius=0 if th.retro_bevel else 5,
        )
        raw_w = int(meter_rect.width * clamp(pet_signal.raw_level, 0.0, 1.0))
        if raw_w > 0:
            pygame.draw.rect(
                surface,
                lerp_color(th.panel_border, pet_color, 0.45),
                (meter_rect.left, meter_rect.top, raw_w, meter_rect.height),
                border_radius=0 if th.retro_bevel else 5,
            )
        env_w = int(meter_rect.width * clamp(pet_signal.energy, 0.0, 1.0))
        if env_w > 0:
            pygame.draw.rect(
                surface,
                pet_color,
                (meter_rect.left, meter_rect.top, env_w, meter_rect.height),
                border_radius=0 if th.retro_bevel else 5,
            )

        th_x = meter_rect.left + int(meter_rect.width * clamp(pet_cfg.threshold, 0.0, 1.0))
        pk_x = meter_rect.left + int(meter_rect.width * clamp(pet_cfg.peak_threshold, 0.0, 1.0))
        for mx, mcol, attr in ((th_x, th.accent_gold, "threshold"), (pk_x, th.accent_cyan, "peak_threshold")):
            is_drag = self._dragging_meter_attr == attr
            w_line = 3 if is_drag else 2
            pygame.draw.line(surface, mcol, (mx, meter_rect.top - 2), (mx, meter_rect.bottom + 2), w_line)
            tri_sz = 5 if (is_drag or meter_hov) else 4
            pygame.draw.polygon(
                surface,
                mcol,
                [
                    (mx - tri_sz, meter_rect.top - tri_sz - 1),
                    (mx + tri_sz, meter_rect.top - tri_sz - 1),
                    (mx, meter_rect.top),
                ],
            )

        qy2 = qy + 33
        pr_lbl = f_sm_b.render(t("label_presets"), True, th.text_muted)
        surface.blit(pr_lbl, (34, qy2 + 5))
        self._preset_btns = []
        px = 34 + pr_lbl.get_width() + 8
        for p_key, _name_key, fmin, fmax, pvals in FREQ_PRESETS:
            p_lbl = t(p_key)
            p_accent: Optional[Tuple[int, int, int]] = th.toggle_purple if p_key == "preset_voice" else None
            pb = Button(pygame.Rect(px, qy2, 60, 25), p_lbl, accent=p_accent)
            pb.draw(surface, f_sm, mouse_pos)
            self._preset_btns.append((_name_key, fmin, fmax, pvals, pb))
            px += 66

        leg_x = max(px + 8, meter_x)
        if leg_x + 110 <= p_card.right - 14:
            pygame.draw.circle(surface, th.accent_gold, (leg_x + 5, qy2 + 12), 4)
            t_th = f_sm.render(t("meter_legend_th"), True, th.text_muted)
            surface.blit(t_th, (leg_x + 13, qy2 + 5))
            lx2 = leg_x + 22 + t_th.get_width()
            pygame.draw.circle(surface, th.accent_cyan, (lx2 + 5, qy2 + 12), 4)
            t_pk = f_sm.render(t("meter_legend_pk"), True, th.text_muted)
            surface.blit(t_pk, (lx2 + 13, qy2 + 5))

        return qy2, meter_hov

    def _resolve_hovered_tip(self, mouse_pos: Tuple[int, int], meter_hov: bool) -> Optional[str]:
        if meter_hov:
            return t("tip_meter_drag")
        if self._ver_rect.width > 0 and self._ver_rect.collidepoint(mouse_pos):
            return t("tip_whats_new")
        if self._theme_dropdown_rect.width > 0 and self._theme_dropdown_rect.collidepoint(mouse_pos):
            return t("tip_theme")
        btn_tips = (
            (self._btn_source_pet, "tip_source_pet"),
            (self._btn_mirror, "tip_mirror"),
            (self._btn_spin, "tip_spin"),
            (self._btn_reset_pet, "tip_reset_pet"),
            (self._btn_start_bureau, "tip_start_bureau"),
            (self._btn_effects, "tip_effects"),
            (self._btn_idle_walk, "tip_idle_walk"),
            (self._btn_bureau_rings, "tip_bureau_rings"),
            (self._btn_support, "tip_support"),
            (self._btn_update, "tip_update_btn"),
            (self._btn_help, "tip_help"),
        )
        for btn, tip_key in btn_tips:
            if btn.rect.collidepoint(mouse_pos):
                return t(tip_key)
        for p_name_key, _, _, _, pb in self._preset_btns:
            if p_name_key == "preset_voice" and pb.rect.collidepoint(mouse_pos):
                return t("tip_preset_voice")
        return None

    def _draw_fields_grid(
        self,
        surface: pygame.Surface,
        p_card: pygame.Rect,
        pet_cfg: PetConfig,
        pet_color: Tuple[int, int, int],
        start_y: int,
        row_step: int,
        row_h: int,
        fonts: dict[str, pygame.font.Font],
        mouse_pos: Tuple[int, int],
        hovered_tip: Optional[str],
    ) -> Optional[str]:
        th = get_theme()
        f_sm = fonts["small"]
        f_sm_b = fonts["small_bold"]
        self._field_widgets = []
        col_gap = 22
        inner_w = p_card.width - 28
        col_w = (inner_w - col_gap) // 2

        for col_idx, fields in enumerate((LEFT_FIELDS, RIGHT_FIELDS)):
            col_x = p_card.left + 14 + col_idx * (col_w + col_gap)
            for row_i, spec in enumerate(fields):
                ry = start_y + row_i * row_step
                row_rect = pygame.Rect(col_x, ry, col_w, row_h)

                is_slider_drag = self._dragging_slider is not None and self._dragging_slider[0].attr == spec.attr
                if row_rect.collidepoint(mouse_pos) or is_slider_drag:
                    pygame.draw.rect(
                        surface,
                        th.row_hover_bg,
                        row_rect.inflate(4, 0),
                        border_radius=0 if th.retro_bevel else 6,
                    )
                    if spec.tooltip:
                        hovered_tip = t(spec.tooltip)

                btn_w = 22 if col_w >= 330 else 20
                inp_w = 64 if col_w >= 330 else 56
                plus_r = pygame.Rect(col_x + col_w - btn_w, ry + 2, btn_w, row_h - 4)
                inp_r = pygame.Rect(plus_r.left - inp_w - 3, ry + 2, inp_w, row_h - 4)
                minus_r = pygame.Rect(inp_r.left - btn_w - 3, ry + 2, btn_w, row_h - 4)

                slider_w = max(56, min(102, col_w - 238))
                slider_r = pygame.Rect(minus_r.left - slider_w - 8, ry + row_h // 2 - 3, slider_w, 6)
                lbl_max_w = max(60, slider_r.left - col_x - 8)

                lbl_s = truncate_text(f_sm, t(spec.label), lbl_max_w)
                lbl_surf = f_sm.render(lbl_s, True, th.text_main)
                surface.blit(lbl_surf, (col_x + 2, ry + (row_h - lbl_surf.get_height()) // 2))

                cur_val = float(getattr(pet_cfg, spec.attr))
                s_ratio = _spec_val_to_ratio(spec, cur_val)
                s_hov = slider_r.inflate(8, 10).collidepoint(mouse_pos) or is_slider_drag
                pygame.draw.rect(surface, th.track_bg, slider_r, border_radius=0 if th.retro_bevel else 3)
                fill_w = max(3, int(slider_r.width * s_ratio))
                fill_col = th.accent_cyan if is_slider_drag else pet_color
                pygame.draw.rect(
                    surface,
                    fill_col,
                    (slider_r.left, slider_r.top, fill_w, slider_r.height),
                    border_radius=0 if th.retro_bevel else 3,
                )
                knob_x = slider_r.left + int(slider_r.width * s_ratio)
                if th.retro_bevel:
                    kr = pygame.Rect(knob_x - 4, slider_r.centery - 6, 9, 13)
                    draw_themed_rect(surface, kr, th.btn_bg, th.panel_border, border_radius=0)
                else:
                    knob_r = 6 if s_hov else 5
                    pygame.draw.circle(
                        surface,
                        th.panel_bg if th.is_light else (245, 248, 255),
                        (knob_x, slider_r.centery),
                        knob_r,
                    )
                    pygame.draw.circle(surface, fill_col, (knob_x, slider_r.centery), knob_r, width=2)

                is_focused = self.focused_attr == spec.attr
                inp_bg = th.input_focus_bg if is_focused else th.input_bg
                inp_bd = (
                    th.accent_cyan
                    if is_focused
                    else (th.panel_border if not inp_r.collidepoint(mouse_pos) else th.btn_hover_border)
                )
                draw_themed_rect(
                    surface,
                    inp_r,
                    inp_bg,
                    inp_bd,
                    border_radius=6,
                    border_width=2 if is_focused else 1,
                    sunken=th.retro_bevel,
                )

                if is_focused and self._replace_mode:
                    shown = truncate_text(f_sm, self.edit_text, inp_r.width - 8)
                    sel_surf = f_sm.render(shown, True, th.text_on_selection)
                    sel_bg = pygame.Rect(
                        inp_r.left + 3,
                        inp_r.top + 2,
                        min(inp_r.width - 6, sel_surf.get_width() + 6),
                        inp_r.height - 4,
                    )
                    pygame.draw.rect(surface, th.accent_cyan, sel_bg, border_radius=0 if th.retro_bevel else 4)
                    surface.blit(sel_surf, (inp_r.left + 6, inp_r.centery - sel_surf.get_height() // 2))
                else:
                    val_str = self.edit_text if is_focused else _fmt_value(spec, cur_val)
                    if is_focused and self.cursor_blink < 0.52:
                        val_str += "|"
                    val_surf = f_sm.render(truncate_text(f_sm, val_str, inp_r.width - 8), True, th.text_main)
                    surface.blit(val_surf, (inp_r.left + 6, inp_r.centery - val_surf.get_height() // 2))

                for r_btn, sym in ((minus_r, "-"), (plus_r, "+")):
                    hov = r_btn.collidepoint(mouse_pos)
                    draw_themed_rect(
                        surface,
                        r_btn,
                        th.btn_hover if hov else th.btn_bg,
                        th.panel_border,
                        border_radius=5,
                    )
                    s_surf = f_sm_b.render(sym, True, th.text_main)
                    surface.blit(s_surf, s_surf.get_rect(center=r_btn.center))

                self._field_widgets.append((spec, inp_r, minus_r, plus_r, slider_r, row_rect))

        return hovered_tip

    def draw(
        self,
        surface: pygame.Surface,
        dt: float,
        settings: AppSettings,
        selected_pet_idx: int,
        pet_signal: PetAudioSignal,
        mascot_name: str,
        fonts: dict[str, pygame.font.Font],
        pet_animator: Optional[PetAnimator] = None,
        updater: Optional[AutoUpdater] = None,
        spectrum: Optional[np.ndarray] = None,
    ) -> None:
        self.cursor_blink = (self.cursor_blink + dt) % 1.0
        th = get_theme()
        w, h = surface.get_size()
        mouse_pos = pygame.mouse.get_pos()

        # Gradient background
        for y in range(0, h, 2):
            col = lerp_color(th.bg_top, th.bg_bottom, y / max(1, h - 1))
            pygame.draw.rect(surface, col, (0, y, w, 2))

        f_sm = fonts["small"]
        self._draw_header(surface, w, settings, fonts, mouse_pos, updater)
        self._draw_global_card(surface, w, settings, fonts, mouse_pos)
        self._draw_pet_tabs(surface, w, settings, selected_pet_idx, fonts, mouse_pos)

        pet_cfg = settings.pets[selected_pet_idx]
        pet_color = get_pet_ui_color(selected_pet_idx, pet_cfg.color)
        p_card = pygame.Rect(20, 236, w - 40, h - 252)
        draw_themed_rect(surface, p_card, th.panel_bg, pet_color, border_radius=14)

        qy2, meter_hov = self._draw_pet_quick_rows(
            surface, p_card, pet_cfg, pet_color, pet_signal, mascot_name, fonts, mouse_pos
        )

        n_rows = max(len(LEFT_FIELDS), len(RIGHT_FIELDS))
        row_step = 30
        row_h = 27
        start_y = qy2 + 31
        preview_min_h = 74
        preview_bottom = p_card.bottom - 30
        budget = preview_bottom - (start_y + 6) - preview_min_h
        if budget > 0 and n_rows * row_step > budget:
            row_step = max(25, budget // n_rows)
            row_h = max(23, row_step - 2)

        hovered_tip = self._resolve_hovered_tip(mouse_pos, meter_hov)
        hovered_tip = self._draw_fields_grid(
            surface, p_card, pet_cfg, pet_color, start_y, row_step, row_h, fonts, mouse_pos, hovered_tip
        )

        # ---- Bottom Live Area: Interactive 72-Band EQ Visualizer (left) + Live Pet Preview (right) ----
        bottom_y = start_y + n_rows * row_step + 6
        bottom_h = preview_bottom - bottom_y
        total_bottom_w = p_card.width - 28
        if bottom_h >= 54 and total_bottom_w >= 360:
            panel_gap = 12
            eq_w = int((total_bottom_w - panel_gap) * 0.58)
            pv_w = total_bottom_w - panel_gap - eq_w
            eq_rect = pygame.Rect(p_card.left + 14, bottom_y, eq_w, bottom_h)
            preview_rect = pygame.Rect(eq_rect.right + panel_gap, bottom_y, pv_w, bottom_h)

            self._draw_eq_visualizer(surface, eq_rect, pet_cfg, pet_color, spectrum, fonts, mouse_pos, dt)
            if eq_rect.collidepoint(mouse_pos) or self._dragging_eq_mode is not None:
                hovered_tip = t("tip_eq_drag")

            if pet_animator is not None:
                self._draw_pet_preview(
                    surface,
                    preview_rect,
                    pet_animator,
                    pet_cfg,
                    pet_color,
                    pet_signal,
                    selected_pet_idx,
                    mascot_name,
                    fonts,
                    show_effects=settings.show_visualizer,
                )
        else:
            self._eq_panel_rect = pygame.Rect(0, 0, 0, 0)
            self._eq_plot_rect = pygame.Rect(0, 0, 0, 0)

        # Footer bar: live contextual tooltip when hovering a control/field, else helpful hints
        footer_text = hovered_tip if hovered_tip else t("hint_bureau_drag")
        footer_col = th.accent_cyan if hovered_tip else th.text_muted
        footer_surf = f_sm.render(truncate_text(f_sm, footer_text, p_card.width - 32), True, footer_col)
        surface.blit(footer_surf, (p_card.left + 16, p_card.bottom - 22))

        # Floating theme dropdown menu (drawn above controls/EQ, below modal help overlay)
        if self.theme_dropdown_open and not self.info_open:
            self._draw_theme_dropdown_menu(surface, settings, fonts, mouse_pos)

        # Help / shortcuts overlay (drawn last so it covers the whole page)
        if self.info_open:
            self._draw_info_panel(surface, fonts, mouse_pos)

    def _draw_info_panel(
        self, surface: pygame.Surface, fonts: dict[str, pygame.font.Font], mouse_pos: Tuple[int, int]
    ) -> None:
        """Modal help overlay: keyboard shortcuts (Stage & Settings), global hotkeys, mouse controls and tips."""
        th = get_theme()
        f_title = fonts["title"]
        f_sm = fonts["small"]
        f_sm_b = fonts["small_bold"]
        w, h = surface.get_size()

        dim = pygame.Surface((w, h), pygame.SRCALPHA)
        dim.fill(th.modal_dim)
        surface.blit(dim, (0, 0))

        panel = pygame.Rect(40, 40, w - 80, h - 80)
        self._info_panel_rect = panel
        draw_themed_rect(surface, panel, th.panel_alt_bg, th.btn_active_border, border_radius=16)

        px = panel.left + 18
        surface.blit(f_title.render(t("help_title"), True, th.text_main), (px, panel.top + 14))

        # Close cross (top-right, same look as the Gallery / Source Audio modals)
        self._info_close_rect = pygame.Rect(panel.right - 42, panel.top + 10, 28, 28)
        draw_close_cross(surface, self._info_close_rect, self._info_close_rect.collidepoint(mouse_pos))

        content_top = panel.top + 52
        inner_w = panel.width - 36
        gap = 22
        left_w = int((inner_w - gap) * 0.54)
        left_x = px
        right_x = px + left_w + gap
        right_w = inner_w - left_w - gap
        row_h = 25
        sec_gap = 12

        def section_title(x: int, y: int, width: int, key: str) -> int:
            surf = f_sm_b.render(truncate_text(f_sm_b, t(key), width), True, th.accent_cyan)
            surface.blit(surf, (x, y))
            return y + 20

        def key_row(x: int, y: int, width: int, label: str, desc_key: str) -> int:
            chip_w = f_sm_b.size(label)[0] + 12
            chip = pygame.Rect(x, y + 2, chip_w, 20)
            pygame.draw.rect(surface, th.chip_bg, chip, border_radius=5)
            pygame.draw.rect(surface, th.panel_border, chip, width=1, border_radius=5)
            ks = f_sm_b.render(label, True, th.accent_cyan)
            surface.blit(ks, (chip.left + 6, chip.centery - ks.get_height() // 2))
            tx = chip.right + 9
            desc = truncate_text(f_sm, t(desc_key), max(30, x + width - tx))
            surface.blit(f_sm.render(desc, True, th.text_main), (tx, y + 3))
            return y + row_h

        def dot_row(x: int, y: int, width: int, desc_key: str) -> int:
            pygame.draw.circle(surface, th.accent_cyan, (x + 4, y + 11), 3)
            desc = truncate_text(f_sm, t(desc_key), max(30, width - 14))
            surface.blit(f_sm.render(desc, True, th.text_muted), (x + 13, y + 3))
            return y + row_h

        # Left column: keyboard shortcuts (Scène & Réglages)
        y = section_title(left_x, content_top, left_w, "help_sec_keys")
        key_rows = [
            ("S", "help_k_s"),
            ("G", "help_k_g"),
            ("A", "help_k_a"),
            ("M", "help_k_m"),
            ("1–6", "help_k_pets"),
            ("← / →", "help_k_arrows"),
            ("F", "help_k_f"),
            ("O / B", "help_k_o"),
            ("P", "help_k_p"),
            ("C", "help_k_c"),
            ("T", "help_k_t"),
            ("D", "help_k_d"),
            ("V", "help_k_v"),
            ("help_key_space", "help_k_space"),
            ("R", "help_k_r"),
            ("help_key_esc", "help_k_esc"),
        ]
        for chip, desc_key in key_rows:
            label = t(chip) if chip.startswith("help_key_") else chip
            y = key_row(left_x, y, left_w, label, desc_key)

        # Right column: global hotkeys, mouse & files, tips
        y = section_title(right_x, content_top, right_w, "help_sec_global")
        y = key_row(right_x, y, right_w, "Ctrl+Alt+C", "help_g_c")
        y = key_row(right_x, y, right_w, "Ctrl+Alt+T", "help_g_t")
        y += sec_gap
        y = section_title(right_x, y, right_w, "help_sec_mouse")
        for dkey in ("help_m_click", "help_m_wheel", "help_m_ctrl_drag", "help_m_ctrl_wheel", "help_m_drop"):
            y = dot_row(right_x, y, right_w, dkey)
        y += sec_gap
        y = section_title(right_x, y, right_w, "help_sec_tips")
        for dkey in ("help_tip_dbl", "help_tip_hold", "help_tip_zzz", "help_tip_reset"):
            y = dot_row(right_x, y, right_w, dkey)

        # Bottom hint + very light version number (bottom-right)
        hint = f_sm.render(t("dd_hint_close"), True, th.text_muted)
        surface.blit(hint, (px, panel.bottom - 24))
        ver = f_sm.render(f"v{APP_VERSION}", True, th.text_subtle)
        surface.blit(ver, (panel.right - 18 - ver.get_width(), panel.bottom - 24))

    def _draw_eq_visualizer(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        cfg: PetConfig,
        pet_color: Tuple[int, int, int],
        spectrum: Optional[np.ndarray],
        fonts: dict[str, pygame.font.Font],
        mouse_pos: Tuple[int, int],
        dt: float = 0.016,
    ) -> None:
        """Interactive 72-band logarithmic studio EQ with silky wave curve & gravity peak-hold caps."""
        th = get_theme()
        f_sm = fonts["small"]
        f_sm_b = fonts["small_bold"]
        self._eq_panel_rect = rect

        border_col = th.accent_cyan if self._dragging_eq_mode is not None else pet_color
        draw_themed_rect(surface, rect, th.eq_bg, border_col, border_radius=12, sunken=th.retro_bevel)

        # Header inside EQ panel
        hdr_col = lerp_color(pet_color, th.text_main, 0.35) if th.is_light else pet_color
        title_s = f_sm_b.render(t("eq_title"), True, hdr_col)
        surface.blit(title_s, (rect.left + 12, rect.top + 5))
        band_txt = f"{_fmt_hz(cfg.freq_min)} – {_fmt_hz(cfg.freq_max)} Hz"
        band_s = f_sm_b.render(band_txt, True, th.text_main)
        surface.blit(band_s, (rect.right - 12 - band_s.get_width(), rect.top + 5))

        # Plot area for bars + frequency cursors
        plot = pygame.Rect(rect.left + 12, rect.top + 24, rect.width - 24, max(20, rect.height - 42))
        self._eq_plot_rect = plot
        draw_themed_rect(
            surface,
            plot,
            th.eq_plot_bg,
            th.panel_border,
            border_radius=6,
            border_width=1 if th.retro_bevel else 0,
            sunken=th.retro_bevel,
        )

        # Subtle logarithmic frequency grid & bottom axis ticks
        for hz, lbl in ((20, "20"), (100, "100"), (500, "500"), (2000, "2k"), (10000, "10k"), (20000, "20k")):
            gx = plot.left + int(plot.width * _hz_to_ratio(hz))
            pygame.draw.line(surface, th.eq_grid, (gx, plot.top), (gx, plot.bottom), 1)
            t_surf = f_sm.render(lbl, True, th.eq_tick)
            tx = max(rect.left + 8, min(rect.right - 8 - t_surf.get_width(), gx - t_surf.get_width() // 2))
            surface.blit(t_surf, (tx, plot.bottom + 2))

        # Highlighted active band window [freq_min, freq_max]
        min_r = _hz_to_ratio(cfg.freq_min)
        max_r = _hz_to_ratio(cfg.freq_max)
        x_min = plot.left + int(plot.width * min_r)
        x_max = plot.left + int(plot.width * max_r)
        band_w = max(2, x_max - x_min)

        band_col = (0, 210, 210) if th.retro_bevel else pet_color
        band_overlay = pygame.Surface((band_w, plot.height), pygame.SRCALPHA)
        band_alpha = 46 if self._dragging_eq_mode == "band" else 28
        band_overlay.fill((*band_col, band_alpha))
        surface.blit(band_overlay, (x_min, plot.top))

        # Update gravity-falling peak-hold caps (hover briefly at peak, then cascade smoothly down)
        spec = spectrum if (spectrum is not None and len(spectrum) > 0) else np.zeros(72, dtype=np.float32)
        n = len(spec)
        if len(self._eq_peaks) != n:
            self._eq_peaks = np.zeros(n, dtype=np.float32)
            self._eq_peak_hold = np.zeros(n, dtype=np.float32)
            self._eq_peak_vel = np.zeros(n, dtype=np.float32)

        dt_c = max(0.002, min(0.05, dt))
        cur_vals = np.clip(spec.astype(np.float32), 0.0, 1.0)
        rising = cur_vals >= self._eq_peaks
        self._eq_peaks = np.where(rising, cur_vals, self._eq_peaks)
        self._eq_peak_hold = np.where(rising, 0.22, np.maximum(0.0, self._eq_peak_hold - dt_c))
        self._eq_peak_vel = np.where(
            rising, 0.0, np.where(self._eq_peak_hold <= 0.0, self._eq_peak_vel + 1.85 * dt_c, 0.0)
        )
        self._eq_peaks = np.maximum(cur_vals, self._eq_peaks - self._eq_peak_vel * dt_c)

        # Build wave points & draw translucent wave glow behind the bars
        edges = np.geomspace(EQ_MIN_HZ, EQ_MAX_HZ, n + 1)
        plot_usable_h = max(6, plot.height - 6)
        wave_pts: List[Tuple[int, int]] = []
        in_band_pts: List[Tuple[int, int]] = []
        bar_meta: List[Tuple[int, int, int, int, bool, Tuple[int, int, int], float]] = []

        for i in range(n):
            f_lo = float(edges[i])
            f_hi = float(edges[i + 1])
            bx0 = plot.left + int(round(plot.width * (i / float(n))))
            bx1 = plot.left + int(round(plot.width * ((i + 1) / float(n))))
            gap = 1 if (bx1 - bx0) >= 3 else 0
            bw = max(2, bx1 - bx0 - gap)
            val = float(cur_vals[i])
            bh = max(2, int(round(val * plot_usable_h)))
            by = plot.bottom - 2 - bh
            cx_bar = bx0 + bw // 2

            in_band = (f_hi >= cfg.freq_min) and (f_lo <= cfg.freq_max)
            ratio_bar = i / max(1, n - 1)
            if th.retro_bevel:
                spec_col = lerp_color((0, 220, 120), (255, 240, 64), ratio_bar)
            elif ratio_bar < 0.5:
                spec_col = lerp_color(th.accent_pink, th.accent_gold, ratio_bar * 2.0)
            else:
                spec_col = lerp_color(th.accent_gold, th.accent_mint, (ratio_bar - 0.5) * 2.0)

            wave_pts.append((cx_bar, by))
            if in_band:
                in_band_pts.append((cx_bar, by))
            bar_meta.append((bx0, by, bw, bh, in_band, spec_col, float(self._eq_peaks[i])))

        # Soft translucent wave silhouette fill inside plot
        if len(wave_pts) >= 2:
            wave_layer = pygame.Surface(plot.size, pygame.SRCALPHA)
            rel_pts = [(px - plot.left, py - plot.top) for px, py in wave_pts]
            poly_pts = [(rel_pts[0][0], plot.height - 1), *rel_pts, (rel_pts[-1][0], plot.height - 1)]
            pygame.draw.polygon(wave_layer, (*band_col, 36), poly_pts)
            surface.blit(wave_layer, plot.topleft)

        # Draw 72 crisp bars + floating gravity peak-hold dots
        for bx0, by, bw, bh, in_band, spec_col, pk_val in bar_meta:
            pk_y = plot.bottom - 2 - max(2, int(round(pk_val * plot_usable_h)))
            if in_band:
                bar_col = lerp_color(spec_col, band_col, 0.28)
                base_col = lerp_color(th.eq_plot_bg, bar_col, 0.62)
                pygame.draw.rect(surface, base_col, (bx0, by, bw, bh), border_radius=1)
                top_h = max(2, min(bh, int(bh * 0.58)))
                pygame.draw.rect(surface, bar_col, (bx0, by, bw, top_h), border_radius=1)
                if pk_val > 0.03:
                    cap_col = lerp_color(
                        bar_col,
                        (255, 255, 255) if (th.retro_bevel or not th.is_light) else th.text_main,
                        0.55,
                    )
                    pygame.draw.rect(surface, cap_col, (bx0, max(plot.top + 1, pk_y - 1), bw, 2))
            else:
                bar_col = lerp_color(th.eq_dim_bar_base, spec_col, 0.22)
                pygame.draw.rect(surface, bar_col, (bx0, by, bw, bh), border_radius=1)
                if pk_val > 0.05:
                    dim_cap = lerp_color(th.panel_border, spec_col, 0.30)
                    pygame.draw.rect(surface, dim_cap, (bx0, max(plot.top + 1, pk_y - 1), bw, 1))

        # Luminous anti-aliased silk contour tracing the active in-band wave
        if len(in_band_pts) >= 2:
            glow_col = lerp_color(
                band_col, (255, 255, 255) if (th.retro_bevel or not th.is_light) else th.text_main, 0.45
            )
            pygame.draw.aalines(surface, glow_col, False, in_band_pts)

        # Draw draggable Freq min & Freq max vertical cursors + handle grips
        for mode_name, cx, _hz_val in (("min", x_min, cfg.freq_min), ("max", x_max, cfg.freq_max)):
            is_drag = self._dragging_eq_mode == mode_name
            is_hov = self._eq_plot_rect.inflate(12, 22).collidepoint(mouse_pos) and abs(mouse_pos[0] - cx) <= 12
            if th.retro_bevel:
                col = (255, 255, 120) if (is_drag or is_hov) else band_col
            else:
                col = th.accent_cyan if (is_drag or is_hov) else band_col
            line_w = 3 if (is_drag or is_hov) else 2
            pygame.draw.line(surface, col, (cx, plot.top - 1), (cx, plot.bottom + 1), line_w)

            # Draggable pill handle centered near top of cursor line
            hw = 10 if (is_drag or is_hov) else 8
            hh = 14 if (is_drag or is_hov) else 12
            handle = pygame.Rect(cx - hw // 2, plot.top + 3, hw, hh)
            pygame.draw.rect(
                surface, th.text_on_accent if is_drag else col, handle, border_radius=0 if th.retro_bevel else 4
            )
            pygame.draw.rect(surface, th.eq_plot_bg, handle, width=1, border_radius=0 if th.retro_bevel else 4)
            # Tiny grip lines inside handle
            pygame.draw.line(surface, th.eq_plot_bg, (cx - 1, handle.top + 3), (cx - 1, handle.bottom - 4), 1)
            pygame.draw.line(surface, th.eq_plot_bg, (cx + 1, handle.top + 3), (cx + 1, handle.bottom - 4), 1)

        if not th.retro_bevel:
            pygame.draw.rect(surface, border_col, rect, width=1, border_radius=12)

    def _draw_pet_preview(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        animator: PetAnimator,
        cfg: PetConfig,
        pet_color: Tuple[int, int, int],
        sig: PetAudioSignal,
        pet_idx: int,
        mascot_name: str,
        fonts: dict[str, pygame.font.Font],
        show_effects: bool = True,
    ) -> None:
        """Mini live stage showing the pet currently being configured reacting to the audio."""
        th = get_theme()
        f_sm = fonts["small"]
        f_sm_b = fonts["small_bold"]

        draw_themed_rect(surface, rect, th.preview_bg, pet_color, border_radius=12, sunken=th.retro_bevel)

        old_clip = surface.get_clip()
        surface.set_clip(rect.inflate(-4, -4))

        # Soft spotlight glow in the pet's band color (clipped neatly inside card)
        if not th.retro_bevel:
            glow_r = int(min(rect.height * 0.95, 150))
            glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
            for step in range(4, 0, -1):
                r = glow_r * step // 4
                pygame.draw.circle(glow, (*pet_color, 14), (glow_r, glow_r), r)
            surface.blit(glow, (rect.centerx - glow_r, rect.bottom - 12 - glow_r))

        ground_y = rect.bottom - 12
        # Ground line
        pygame.draw.line(
            surface, th.stage_floor_base, (rect.left + 14, ground_y + 1), (rect.right - 14, ground_y + 1), 1
        )

        # Draw the actual animator (same physics/effects as on stage), scaled to fit the panel
        if cfg.visible:
            fit_size = max(32, rect.height - 30)
            preview_cfg = replace(cfg, image_size=min(int(cfg.image_size), fit_size), color=pet_color)
            animator.draw(surface, rect.centerx, ground_y, preview_cfg, sig, show_effects=show_effects)
        else:
            hid_col = (232, 248, 248) if th.retro_bevel else th.text_muted
            hid = f_sm_b.render(t("preview_hidden"), True, hid_col)
            surface.blit(hid, hid.get_rect(center=(rect.centerx, ground_y - 24)))
        surface.set_clip(old_clip)

        # Corner labels + compact live reaction pill in top-right (never collides with dancing pet!)
        if th.retro_bevel:
            hdr_col = (255, 255, 255)
            sub_col = (224, 246, 246)
        else:
            hdr_col = lerp_color(pet_color, th.text_main, 0.35) if th.is_light else pet_color
            sub_col = th.text_muted
        t1 = f_sm_b.render(t("preview_title"), True, hdr_col)
        surface.blit(t1, (rect.left + 10, rect.top + 5))
        sub_s = truncate_text(f_sm, t("preview_sub", n=pet_idx + 1, name=mascot_name), max(60, rect.width // 2 - 14))
        surface.blit(f_sm.render(sub_s, True, sub_col), (rect.left + 10, rect.top + 21))

        state_labels = {
            "idle": t("state_idle"),
            "blink": t("state_blink"),
            "sleep": t("state_sleep"),
            "groove_left": t("state_groove"),
            "groove_right": t("state_groove"),
            "hype": t("state_hype"),
        }
        state_lbl = state_labels.get(getattr(animator, "state", "idle"), t("state_idle"))
        pill_w = min(rect.width // 2 - 8, f_sm_b.size(state_lbl)[0] + 24)
        pill = pygame.Rect(rect.right - pill_w - 8, rect.top + 5, pill_w, 22)
        draw_themed_rect(surface, pill, th.preview_pill_bg, pet_color, border_radius=11)
        pygame.draw.circle(surface, pet_color, (pill.left + 10, pill.centery), 3)
        lbl_surf = f_sm_b.render(truncate_text(f_sm_b, state_lbl, pill.width - 20), True, th.text_main)
        surface.blit(lbl_surf, (pill.left + 17, pill.centery - lbl_surf.get_height() // 2))

        if not th.retro_bevel:
            pygame.draw.rect(surface, pet_color, rect, width=1, border_radius=12)
