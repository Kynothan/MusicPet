"""MusicPet — Configurable multi-pet 2D audio-reactive desktop companion (Always on Top & Click-Through).

Features:
  - 1 to 6 independent pets with custom frequency ranges (Hz)
  - 23 built-in 6-frame pixel-art mascots + custom PNG/GIF drag-and-drop per pet
  - Full per-pet Settings page (Sensitivity, Threshold, Attack/Release ms, Squash %,
    Horizontal link %, Spring freq/damping, Peak threshold, Min. peak gap, Image size,
    Opacity %, Frame rate, Timing offset ms)
  - Interactive drag & drop positioning + mouse-wheel resizing
  - Windows Always-on-Top + Transparent Bureau mode + Click-Through (Ctrl+Alt+C / Ctrl+Alt+T)
"""

from __future__ import annotations

import math
import os
import random
import sys
import time
import webbrowser
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from src.version import APP_KOFI_URL, APP_MUTEX_NAME, APP_USER_MODEL_ID
from src.win_ipc import (
    SingleInstanceIpcServer,
    acquire_single_instance_mutex,
    parse_cli_action,
    release_single_instance_mutex,
    send_action_to_running_instance,
    set_process_app_user_model_id,
)

# Fast-path single-instance check BEFORE heavy imports (pygame/numpy/PIL/pycaw) so clicking a
# Windows Taskbar Jump List task forwards `--action` to the running instance in a few milliseconds.
_EARLY_MUTEX_HANDLE: int = 0
_EARLY_CLI_ACTION: Optional[str] = None

if __name__ == "__main__" and "--smoke-test" not in sys.argv:
    _EARLY_CLI_ACTION = parse_cli_action(sys.argv)
    _EARLY_MUTEX_HANDLE, _already_running = acquire_single_instance_mutex(APP_MUTEX_NAME)
    if _already_running:
        send_action_to_running_instance(_EARLY_CLI_ACTION or "show_stage")
        release_single_instance_mutex(_EARLY_MUTEX_HANDLE)
        sys.exit(0)
    if _EARLY_CLI_ACTION == "quit":
        release_single_instance_mutex(_EARLY_MUTEX_HANDLE)
        sys.exit(0)
    set_process_app_user_model_id(APP_USER_MODEL_ID)

# SDL swallows the click that merely focuses an inactive window (so the first click in MusicPet was
# lost and you had to click twice). Passing this hint through makes the very first click count.
os.environ.setdefault("SDL_MOUSE_FOCUS_CLICKTHROUGH", "1")

import pygame

from src.audio_engine import AudioDevice, AudioEngine, AudioFrame, PetAudioSignal
from src.desktop_pets import DesktopPetManager
from src.i18n import set_language, t
from src.jump_list import TaskbarJumpList, apply_window_taskbar_properties
from src.logging_setup import configure_logging, get_logger
from src.paths import get_assets_dir, get_settings_path, is_frozen
from src.pet_animator import PetAnimator
from src.process_loopback import WindowAudioTarget
from src.settings import AppSettings, PetConfig, clamp, make_default_pets
from src.settings_ui import SettingsPage
from src.sprite_loader import SpriteCharacter, load_all_builtin_characters, load_custom_sprite
from src.tray_icon import SystemTrayIcon
from src.ui import (
    ACCENT_CYAN,
    ACCENT_PINK,
    PANEL_BG,
    PANEL_BORDER,
    TEXT_MAIN,
    TEXT_MUTED,
    Button,
    DeviceDropdown,
    MascotGallery,
    StageBackground,
    lerp_color,
    truncate_text,
)
from src.updater import AutoUpdater
from src.win_overlay import (
    GlobalHotkeyPoller,
    bring_stage_to_front,
    clamp_rect_to_monitors,
    force_show_stage_window,
    get_monitors_info,
    get_screen_size,
    get_window_pos,
    is_stage_window_shown,
    move_window,
    open_image_file_dialog_win32,
    set_always_on_top,
    set_stage_window_visible,
)

DEFAULT_STAGE_SIZE = (820, 668)
MIN_STAGE_SIZE = (680, 620)
BASE_SPRITE_LOAD_SIZE = 192

SUPPORTED_IMAGE_EXTS = {".png", ".gif", ".webp", ".jpg", ".jpeg", ".bmp"}

logger = get_logger("app")


def open_sprite_file_dialog(pet_label: str) -> Optional[str]:
    """Open native Windows file picker for custom 2D sprites (PNG/GIF/WEBP/JPG)."""
    title = t("file_dialog_title", pet=pet_label)
    flt_img = t("file_dialog_filter_sprites")
    flt_all = t("file_dialog_filter_all")
    if sys.platform == "win32":
        return open_image_file_dialog_win32(title, flt_img, flt_all)
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        path = filedialog.askopenfilename(
            title=title,
            filetypes=[
                (flt_img, "*.png *.gif *.webp *.jpg *.jpeg *.bmp"),
                (flt_all, "*.*"),
            ],
        )
        root.destroy()
        return path or None
    except Exception:
        return None


class MusicPetApp:
    """Main MusicPet application supporting 1-6 configurable pets, Settings page, drag/resize, and Click-Through."""

    def __init__(self, startup_action: Optional[str] = None) -> None:
        pygame.init()
        self.ipc = SingleInstanceIpcServer()
        self.jump_list = TaskbarJumpList()

        self.sprites_dir = get_assets_dir() / "sprites"
        self.settings_path = get_settings_path()
        self.updater = AutoUpdater()

        # Load persistent settings, then apply saved UI language
        self.settings = AppSettings.load(self.settings_path)
        set_language(self.settings.language)
        pygame.display.set_caption(t("app_caption"))
        scr_w, scr_h = get_screen_size()
        self.stage_size: Tuple[int, int] = (
            int(clamp(self.settings.stage_width, MIN_STAGE_SIZE[0], max(MIN_STAGE_SIZE[0], scr_w))),
            int(clamp(self.settings.stage_height, MIN_STAGE_SIZE[1], max(MIN_STAGE_SIZE[1], scr_h))),
        )
        self.transparent_mode = False
        self._last_bureau_toggle_ts: float = 0.0
        self.obs_mode = False
        self.obs_bg_index = 0
        self.obs_bg_options = [
            ("obs_bg_green", (0, 255, 0)),
            ("obs_bg_blue", (0, 0, 255)),
            ("obs_bg_magenta", (255, 0, 255)),
            ("obs_bg_dark", (14, 15, 30)),
        ]
        self.in_settings_page = False
        self.running = True

        self.screen = pygame.display.set_mode(self.stage_size, pygame.RESIZABLE)
        try:
            apply_window_taskbar_properties(int(pygame.display.get_wm_info().get("window", 0)))
        except Exception:
            logger.debug("Failed to apply taskbar window properties", exc_info=True)
        if self.settings.stage_x is not None and self.settings.stage_y is not None:
            sx, sy = clamp_rect_to_monitors(
                self.settings.stage_x, self.settings.stage_y, self.stage_size[0], self.stage_size[1]
            )
            move_window(sx, sy)
        set_always_on_top(self.settings.always_on_top)
        self.clock = pygame.time.Clock()
        self.hotkeys = GlobalHotkeyPoller()
        self.desktop_pets = DesktopPetManager()

        # Built-in pixel-art mascots
        self.builtin_characters: List[SpriteCharacter] = load_all_builtin_characters(
            self.sprites_dir, target_size=BASE_SPRITE_LOAD_SIZE
        )
        self.builtin_by_key: Dict[str, SpriteCharacter] = {c.key: c for c in self.builtin_characters}
        icon_surf = self.builtin_by_key["neko_beats"].frames[0]
        pygame.display.set_icon(icon_surf)

        # Native Windows System Tray icon (quick access even in Bureau + Click-Through)
        self.tray = SystemTrayIcon(
            icon_surf,
            state_provider=self._shell_menu_state,
        )

        # Custom sprite cache by path
        self._custom_cache: Dict[str, SpriteCharacter] = {}

        # Dynamic list of PetAnimators synced 1:1 with self.settings.pets
        self.animators: List[PetAnimator] = []
        self.selected_pet_idx: int = self.settings.selected_pet_idx
        self._sync_animators_from_settings()

        # Audio engine (restore saved global device if still available)
        self.audio = AudioEngine()
        self.audio.audio_mode = self.settings.audio_mode
        saved_dev = self.audio.find_device_by_name(self.settings.global_device_name)
        started = self.audio.start(saved_dev) if saved_dev is not None else self.audio.start()
        if not started and saved_dev is not None:
            started = self.audio.start()
        if not started:
            self.audio.demo_mode = True
        if self.settings.audio_mode == "per_pet":
            self.audio.sync_per_pet_sources_from_configs(self.settings.pets)
        self._reconnect_timer: float = 0.0

        # Fonts
        self.fonts = {
            "title": pygame.font.SysFont("segoeui", 20, bold=True),
            "ui": pygame.font.SysFont("segoeui", 14, bold=False),
            "bold": pygame.font.SysFont("segoeui", 14, bold=True),
            "small": pygame.font.SysFont("segoeui", 12, bold=False),
            "small_bold": pygame.font.SysFont("segoeui", 12, bold=True),
        }

        # Views & Modals
        self.bg = StageBackground(*self.stage_size)
        self.dropdown = DeviceDropdown(*self.stage_size)
        self.gallery = MascotGallery(*self.stage_size)
        self.settings_page = SettingsPage()

        # Interactive Stage buttons (repositioned dynamically on resize)
        self.btn_update = Button(pygame.Rect(0, 0, 10, 10), t("btn_update_check"), accent=(34, 156, 84))
        self.btn_settings = Button(pygame.Rect(0, 0, 10, 10), t("btn_settings"))
        self.btn_pin = Button(pygame.Rect(0, 0, 10, 10), t("btn_pin"), accent=(44, 128, 152))
        self.btn_demo = Button(pygame.Rect(0, 0, 10, 10), t("btn_demo"), accent=(196, 62, 148))
        self.btn_obs = Button(pygame.Rect(0, 0, 10, 10), "OBS", accent=(34, 156, 84))
        self.btn_bureau = Button(pygame.Rect(0, 0, 10, 10), t("btn_bureau"))
        self.btn_source = Button(pygame.Rect(0, 0, 10, 10), t("btn_source"))
        self.btn_refresh = Button(pygame.Rect(0, 0, 10, 10), "")
        self.btn_prev_mascot = Button(pygame.Rect(0, 0, 10, 10), "<")
        self.btn_gallery = Button(pygame.Rect(0, 0, 10, 10), t("btn_gallery"), active=True)
        self.btn_next_mascot = Button(pygame.Rect(0, 0, 10, 10), ">")
        self.btn_custom = Button(pygame.Rect(0, 0, 10, 10), t("btn_custom"))
        self.btn_hide = Button(pygame.Rect(0, 0, 10, 10), t("btn_hide"))
        self.btn_click_through = Button(pygame.Rect(0, 0, 10, 10), t("btn_click_through"), accent=(196, 62, 148))
        self.btn_recenter = Button(pygame.Rect(0, 0, 10, 10), t("btn_recenter"))
        self.btn_random = Button(pygame.Rect(0, 0, 10, 10), t("btn_random"))
        self.pet_tab_buttons: List[Button] = []

        # Stage hitboxes & drag/resize state
        self.pet_rects: List[pygame.Rect] = []
        self.badge_rects: List[pygame.Rect] = []
        self.resize_handle_rect: Optional[pygame.Rect] = None

        self._dragging_pet_idx: Optional[int] = None
        self._dragging_pet_moved: bool = False
        self._resizing_pet_idx: Optional[int] = None
        self._resize_start_y: int = 0
        self._resize_start_size: int = 152

        # Toast banner
        self.toast_text = ""
        self.toast_timer = 0.0

        self._layout_stage_buttons()
        if self.audio.current_device:
            self._notify(t("notif_audio_active", device=self.audio.current_device.display_name))
        elif self.audio.demo_mode:
            self._notify(t("notif_demo_active_hint"))

        # Optional background check for newer GitHub Releases
        if self.settings.auto_check_updates:
            self.updater.check_async(manual=False)

        # Apply startup Jump List action (or default start_in_bureau preference)
        if startup_action == "show_stage":
            bring_stage_to_front()
        elif startup_action == "open_settings":
            self.in_settings_page = True
            bring_stage_to_front()
        elif startup_action == "toggle_obs":
            self.toggle_obs_mode()
            bring_stage_to_front()
        else:
            if self.settings.start_in_bureau:
                self.toggle_transparent_mode()
            if startup_action == "toggle_bureau":
                if not self.transparent_mode:
                    self.toggle_transparent_mode()
            elif startup_action:
                self._execute_shell_action(startup_action)

        # Populate Windows Taskbar / Start Menu Jump List with current state
        self._sync_jump_list(force=True)

    def _shell_menu_state(self) -> Dict[str, Any]:
        audio = getattr(self, "audio", None)
        return {
            "transparent_mode": self.transparent_mode,
            "click_through": self.settings.click_through,
            "obs_mode": self.obs_mode,
            "demo_mode": bool(audio and audio.demo_mode),
            "update_version": (
                self.updater.available_update.version if self.updater.available_update is not None else ""
            ),
        }

    def _sync_jump_list(self, force: bool = False) -> None:
        self.jump_list.refresh(self._shell_menu_state(), running=True, force=force)

    def _resolve_character(self, cfg: PetConfig) -> SpriteCharacter:
        if cfg.custom_sprite_path:
            p = Path(cfg.custom_sprite_path)
            if p.exists():
                key = str(p)
                if key not in self._custom_cache:
                    try:
                        self._custom_cache[key] = load_custom_sprite(p, target_size=BASE_SPRITE_LOAD_SIZE)
                    except Exception:
                        logger.warning("Failed to load cached custom sprite %s", p, exc_info=True)
                if key in self._custom_cache:
                    return self._custom_cache[key]
        return self.builtin_by_key.get(cfg.mascot_key, self.builtin_characters[0])

    def _sync_animators_from_settings(self) -> None:
        new_anims: List[PetAnimator] = []
        for i, cfg in enumerate(self.settings.pets):
            char = self._resolve_character(cfg)
            if i < len(self.animators):
                anim = self.animators[i]
                if anim.character is None or anim.character.key != char.key:
                    anim.set_character(char)
                new_anims.append(anim)
            else:
                new_anims.append(PetAnimator(char))
        self.animators = new_anims
        self.selected_pet_idx = int(clamp(self.selected_pet_idx, 0, max(0, len(self.settings.pets) - 1)))

    def _capture_stage_geometry(self) -> None:
        if self.transparent_mode:
            return
        self.settings.stage_width = int(self.stage_size[0])
        self.settings.stage_height = int(self.stage_size[1])
        wx, wy = get_window_pos()
        if wx > -10000 and wy > -10000:
            self.settings.stage_x = wx
            self.settings.stage_y = wy

    def _sync_stage_size(self, req_w: Optional[int] = None, req_h: Optional[int] = None) -> None:
        if self.transparent_mode:
            return
        cur_w, cur_h = self.screen.get_size()
        tw = int(req_w) if req_w is not None else cur_w
        th = int(req_h) if req_h is not None else cur_h
        nw = max(MIN_STAGE_SIZE[0], tw)
        nh = max(MIN_STAGE_SIZE[1], th)
        # Only call set_mode when enforcing MIN_STAGE_SIZE; SDL2 already resized the surface on maximize/fullscreen
        if nw != cur_w or nh != cur_h:
            self.screen = pygame.display.set_mode((nw, nh), pygame.RESIZABLE)
            set_always_on_top(self.settings.always_on_top)
            nw, nh = self.screen.get_size()
        if (nw, nh) != self.stage_size:
            self.stage_size = (nw, nh)
            self.bg.resize(nw, nh)
            self._layout_stage_buttons()
            self._capture_stage_geometry()
            self._save_settings()

    def _save_settings(self) -> None:
        self.settings.selected_pet_idx = self.selected_pet_idx
        self.settings.save(self.settings_path)

    def _get_saved_custom_characters(self) -> List[Tuple[str, SpriteCharacter]]:
        out: List[Tuple[str, SpriteCharacter]] = []
        for path_str in self.settings.saved_custom_sprites:
            p = Path(path_str)
            if not p.exists():
                continue
            key = str(p)
            if key not in self._custom_cache:
                try:
                    self._custom_cache[key] = load_custom_sprite(p, target_size=BASE_SPRITE_LOAD_SIZE)
                except Exception:
                    continue
            out.append((key, self._custom_cache[key]))
        return out

    def _save_preset_to_slot(self, slot_idx: int) -> None:
        labels = {c.key: c.name for c in self.builtin_characters}
        pr = self.settings.save_sprite_preset(slot_idx, labels)
        if pr is not None:
            self._save_settings()
            self._notify(t("notif_preset_saved", slot=slot_idx + 1, name=pr.name), 2.4)

    def _save_preset_next_slot(self) -> None:
        for i, pr in enumerate(self.settings.sprite_presets):
            if pr is None:
                self._save_preset_to_slot(i)
                return
        self._save_preset_to_slot(0)

    def _load_preset_from_slot(self, slot_idx: int) -> None:
        if not (0 <= slot_idx < len(self.settings.sprite_presets)):
            return
        pr = self.settings.sprite_presets[slot_idx]
        if pr is None or (not pr.sprites and not pr.pets):
            # Clicking an empty slot saves the current configuration right into it!
            self._save_preset_to_slot(slot_idx)
            return

        if pr.pets:
            # Restore full saved pet configurations (count, sprites, frequencies, DSP, physics, layout!)
            restored: List[PetConfig] = []
            for rp in pr.pets[:6]:
                if isinstance(rp, dict):
                    valid = {k: v for k, v in rp.items() if k in PetConfig.__dataclass_fields__}
                    pc = PetConfig(**valid)
                    pc.sanitize()
                    restored.append(pc)
            if restored:
                self.settings.num_pets = len(restored)
                self.settings.pets = restored
        else:
            # Backward-compatible load for legacy sprite-only slots (also restores saved pet count!)
            target_count = int(clamp(pr.num_pets or len(pr.sprites), 1, 6))
            if target_count != len(self.settings.pets):
                self.settings.set_num_pets(target_count, preserve_existing=True)
            for i, cfg in enumerate(self.settings.pets):
                if i < len(pr.sprites):
                    ent = pr.sprites[i]
                    cfg.mascot_key = ent.mascot_key
                    cfg.custom_sprite_path = ent.custom_sprite_path
                    cfg.visible = ent.visible

        self._sync_animators_from_settings()
        if self.settings.audio_mode == "per_pet":
            self.audio.sync_per_pet_sources_from_configs(self.settings.pets)
        self._layout_stage_buttons()
        self._save_settings()
        self.gallery.close()
        self._notify(t("notif_preset_loaded", slot=slot_idx + 1, name=pr.name), 2.2)

    def _delete_saved_custom_sprite(self, path_str: str) -> None:
        self.settings.remove_custom_sprite(path_str)
        self._save_settings()
        self._notify(t("notif_custom_removed"), 1.8)

    def _notify(self, text: str, duration: float = 2.4) -> None:
        self.toast_text = text
        self.toast_timer = duration

    def _layout_stage_buttons(self) -> None:
        w, h = self.stage_size
        dock_top = h - 224
        inner_x = 34
        inner_w = w - 68

        # Header pills right-aligned
        self.btn_bureau.rect = pygame.Rect(w - 94, 16, 74, 30)
        self.btn_obs.rect = pygame.Rect(self.btn_bureau.rect.left - 62, 16, 54, 30)
        self.btn_demo.rect = pygame.Rect(self.btn_obs.rect.left - 74, 16, 66, 30)
        self.btn_pin.rect = pygame.Rect(self.btn_demo.rect.left - 80, 16, 72, 30)
        self.btn_settings.rect = pygame.Rect(self.btn_pin.rect.left - 90, 16, 82, 30)
        self.btn_update.rect = pygame.Rect(self.btn_settings.rect.left - 84 - 102, 16, 94, 30)

        # Row 1: Source + Refresh
        self.btn_refresh.rect = pygame.Rect(inner_x + inner_w - 34, dock_top + 16, 34, 34)
        self.btn_source.rect = pygame.Rect(inner_x, dock_top + 16, inner_w - 42, 34)

        # Row 2: Pet selector tabs (1..6)
        n = max(1, len(self.settings.pets))
        gap = 8
        tab_w = (inner_w - gap * (n - 1)) // n
        self.pet_tab_buttons = []
        for i, cfg in enumerate(self.settings.pets):
            tx = inner_x + i * (tab_w + gap)
            accent_bg = lerp_color((32, 34, 60), cfg.color, 0.36)
            self.pet_tab_buttons.append(Button(pygame.Rect(tx, dock_top + 60, tab_w, 36), cfg.name, accent=accent_bg))

        # Row 3: < | Galerie (23) | > | + Sprite Perso | Masquer
        row3_y = dock_top + 106
        self.btn_prev_mascot.rect = pygame.Rect(inner_x, row3_y, 38, 34)
        gal_w = max(160, inner_w - 38 - 38 - 134 - 94 - 32)
        self.btn_gallery.rect = pygame.Rect(self.btn_prev_mascot.rect.right + 8, row3_y, gal_w, 34)
        self.btn_next_mascot.rect = pygame.Rect(self.btn_gallery.rect.right + 8, row3_y, 38, 34)
        self.btn_custom.rect = pygame.Rect(self.btn_next_mascot.rect.right + 8, row3_y, 134, 34)
        self.btn_hide.rect = pygame.Rect(self.btn_custom.rect.right + 8, row3_y, 94, 34)

        # Row 4: Click-Through toggle + Recentrer + Random trio + Info
        row4_y = dock_top + 150
        self.btn_click_through.rect = pygame.Rect(inner_x, row4_y, 186, 32)
        self.btn_recenter.rect = pygame.Rect(self.btn_click_through.rect.right + 8, row4_y, 96, 32)
        self.btn_random.rect = pygame.Rect(inner_x + inner_w - 110, row4_y, 110, 32)

    def _assign_mascot_to_pet(self, pet_idx: int, choice_key: str) -> None:
        cfg = self.settings.pets[pet_idx]
        if choice_key == "custom":
            chosen = open_sprite_file_dialog(t("sprite_for_pet", n=pet_idx + 1, name=cfg.name))
            if chosen:
                self._load_custom_for_pet(pet_idx, chosen)
            return
        if choice_key.startswith("saved_custom:"):
            path_str = choice_key[len("saved_custom:") :]
            self._load_custom_for_pet(pet_idx, path_str)
            return
        if choice_key in self.builtin_by_key:
            cfg.mascot_key = choice_key
            cfg.custom_sprite_path = ""
            cfg.visible = True
            self.animators[pet_idx].set_character(self.builtin_by_key[choice_key])
            self._save_settings()
            self._notify(
                t("notif_pet_mascot", n=pet_idx + 1, name=cfg.name, mascot=self.builtin_by_key[choice_key].name), 1.8
            )

    def _load_custom_for_pet(self, pet_idx: int, path_str: str) -> None:
        try:
            norm_path = str(Path(path_str))
            char = load_custom_sprite(norm_path, target_size=BASE_SPRITE_LOAD_SIZE)
            self._custom_cache[norm_path] = char
            cfg = self.settings.pets[pet_idx]
            cfg.custom_sprite_path = norm_path
            cfg.visible = True
            self.settings.remember_custom_sprite(norm_path)
            self.animators[pet_idx].set_character(char)
            self._save_settings()
            frames_info = t("frames_suffix", n=len(char.frames)) if len(char.frames) > 1 else ""
            self._notify(t("notif_pet_custom", n=pet_idx + 1, name=char.name, frames=frames_info), 2.5)
        except Exception as exc:
            self._notify(t("notif_sprite_error", error=exc), 3.5)

    def _cycle_mascot(self, pet_idx: int, delta: int) -> None:
        keys = [c.key for c in self.builtin_characters]
        cfg = self.settings.pets[pet_idx]
        idx = (keys.index(cfg.mascot_key) + delta) % len(keys) if cfg.mascot_key in keys else 0
        self._assign_mascot_to_pet(pet_idx, keys[idx])

    def _randomize_pets(self) -> None:
        n = len(self.settings.pets)
        picks = random.sample(self.builtin_characters, k=min(n, len(self.builtin_characters)))
        for i, char in enumerate(picks):
            cfg = self.settings.pets[i]
            cfg.mascot_key = char.key
            cfg.custom_sprite_path = ""
            cfg.visible = True
            self.animators[i].set_character(char)
        self._save_settings()
        self._notify(t("notif_random_group"), 2.0)

    def _set_audio_mode(self, mode: str) -> None:
        if mode not in ("global", "per_pet"):
            return
        self.settings.audio_mode = mode
        self.audio.audio_mode = mode
        if mode == "per_pet":
            self.audio.demo_mode = False
            self.audio.sync_per_pet_sources_from_configs(self.settings.pets)
            self._notify(t("notif_mode_per_pet"), 2.4)
        else:
            self.audio.stop_all_pet_streams()
            # Global mode = every pet listens to the global source: drop per-pet overrides so the UI
            # (pet cards, picker) never shows a stale per-pet source while everything runs on global.
            self._clear_pet_sources()
            self._notify(t("notif_mode_global"), 2.2)
        self._save_settings()

    def _clear_pet_sources(self) -> None:
        """Put every pet back on the global source (and release their per-pet streams)."""
        for idx, cfg in enumerate(self.settings.pets):
            self.audio.set_pet_global_source(idx)
            cfg.source_kind = "global"
            cfg.source_id = ""
            cfg.source_label = ""

    def _on_dropdown_select_source(self, kind: str, obj: object) -> None:
        if self.settings.audio_mode == "global":
            if kind == "demo":
                self._select_audio_device(None)
            elif kind == "device" and isinstance(obj, AudioDevice):
                self._select_audio_device(obj)
            self.dropdown.close()
            return

        # Mode Source / Pet: assign to selected_pet_idx then close the modal (same as the Gallery picker).
        # On failure (capture refused) the modal stays open so another source can be picked.
        idx = self.selected_pet_idx
        cfg = self.settings.pets[idx]
        if kind == "window" and isinstance(obj, WindowAudioTarget):
            ok = self.audio.set_pet_window_source(idx, obj)
            if ok:
                cfg.source_kind = "window"
                cfg.source_id = obj.exe_name
                cfg.source_label = obj.display_name
                self._materialize_global_pets(keep_idx=idx)
                self._save_settings()
                self._notify(t("notif_pet_source", n=idx + 1, src=obj.display_name), 2.2)
                self.dropdown.close()
            else:
                self._notify(self.audio.error_message or t("notif_pet_window_err"), 3.2)
        elif kind == "device" and isinstance(obj, AudioDevice):
            ok = self.audio.set_pet_device_source(idx, obj)
            if ok:
                cfg.source_kind = "device"
                cfg.source_id = obj.name
                cfg.source_label = obj.display_name
                self._materialize_global_pets(keep_idx=idx)
                self._save_settings()
                self._notify(t("notif_pet_source", n=idx + 1, src=obj.display_name), 2.2)
                self.dropdown.close()
            else:
                self._notify(self.audio.error_message or t("notif_pet_device_err"), 3.2)
        elif kind == "demo":
            self.audio.set_pet_demo_source(idx)
            cfg.source_kind = "demo"
            cfg.source_id = "demo"
            cfg.source_label = t("demo_source_label")
            self._materialize_global_pets(keep_idx=idx)
            self._save_settings()
            self._notify(t("notif_pet_demo", n=idx + 1), 2.0)
            self.dropdown.close()

    def _materialize_global_pets(self, keep_idx: int = -1) -> None:
        """Once a pet gets its own target source, pin every still-'global' pet to the current global
        source as its own device source (spill-over to Source/Pet mode: no half-global pets left)."""
        dev = self.audio.current_device
        for i, pcfg in enumerate(self.settings.pets):
            if i == keep_idx or pcfg.source_kind != "global":
                continue
            if self.audio.demo_mode:
                self.audio.set_pet_demo_source(i)
                pcfg.source_kind = "demo"
                pcfg.source_id = "demo"
                pcfg.source_label = t("demo_source_label")
            elif dev is not None and self.audio.set_pet_device_source(i, dev):
                pcfg.source_kind = "device"
                pcfg.source_id = dev.name
                pcfg.source_label = dev.display_name

    def _refresh_all_audio_sources(self) -> None:
        self.audio.refresh_devices()
        self.audio.refresh_windows()
        self._notify(
            t("notif_sources_refreshed", windows=len(self.audio.windows), devices=len(self.audio.devices)),
            2.2,
        )

    def _set_num_pets(self, count: int) -> None:
        old_n = len(self.settings.pets)
        self.settings.set_num_pets(count, preserve_existing=True)
        self._sync_animators_from_settings()
        if self.settings.audio_mode == "per_pet":
            # In Source/Pet mode, newly added pets join the targeted setup on the default audio
            # output (Audio PC loopback) instead of being left in the "global" state.
            out_dev = self._default_output_device()
            for idx in range(old_n, len(self.settings.pets)):
                pcfg = self.settings.pets[idx]
                if out_dev is not None and self.audio.set_pet_device_source(idx, out_dev):
                    pcfg.source_kind = "device"
                    pcfg.source_id = out_dev.name
                    pcfg.source_label = out_dev.display_name
            self._materialize_global_pets()
            self.audio.sync_per_pet_sources_from_configs(self.settings.pets)
        self._layout_stage_buttons()
        self._save_settings()
        self._notify(t("notif_num_pets", count=count), 1.8)

    def _default_output_device(self) -> Optional[AudioDevice]:
        """Default PC audio output (WASAPI loopback), fallback: the current global device."""
        loopbacks = [d for d in self.audio.devices if d.is_loopback]
        if loopbacks:
            return next((d for d in loopbacks if d.is_default), loopbacks[0])
        return self.audio.current_device

    def _recenter_pets(self) -> None:
        n = len(self.settings.pets)
        for i, cfg in enumerate(self.settings.pets):
            cfg.pos_x_rel = round((i + 0.5) / max(1, n), 3)
            cfg.pos_y_rel = 0.84
            cfg.bureau_x = None
            cfg.bureau_y = None
        if self.transparent_mode:
            vis = self._visible_pet_indices()
            self._ensure_default_bureau_positions(vis)
            for pet_idx in vis:
                win = self.desktop_pets.windows.get(pet_idx)
                cfg = self.settings.pets[pet_idx]
                if win is not None and cfg.bureau_x is not None and cfg.bureau_y is not None:
                    win.x = cfg.bureau_x
                    win.y = cfg.bureau_y
        self._save_settings()
        self._notify(t("notif_recentered"), 1.8)

    def _reset_single_pet(self, pet_idx: int) -> None:
        if not (0 <= pet_idx < len(self.settings.pets)):
            return
        cur = self.settings.pets[pet_idx]
        defaults = make_default_pets(len(self.settings.pets))
        fresh = defaults[pet_idx]
        # Preserve sprite, visibility, mirror & placement — the audio source goes back to the global default
        fresh.mascot_key = cur.mascot_key
        fresh.custom_sprite_path = cur.custom_sprite_path
        fresh.visible = cur.visible
        fresh.flip_x = cur.flip_x
        fresh.pos_x_rel = cur.pos_x_rel
        fresh.pos_y_rel = cur.pos_y_rel
        fresh.bureau_x = cur.bureau_x
        fresh.bureau_y = cur.bureau_y
        self.settings.pets[pet_idx] = fresh
        self._sync_animators_from_settings()
        if self.settings.audio_mode == "per_pet":
            self.audio.sync_per_pet_sources_from_configs(self.settings.pets)
        self._layout_stage_buttons()
        self._save_settings()
        self._notify(t("notif_pet_reset", n=pet_idx + 1, name=fresh.name), 2.0)

    def _toggle_pet_mirror(self, pet_idx: int) -> None:
        if not (0 <= pet_idx < len(self.settings.pets)):
            return
        cfg = self.settings.pets[pet_idx]
        cfg.flip_x = not cfg.flip_x
        self._save_settings()
        key = "notif_pet_mirror_on" if cfg.flip_x else "notif_pet_mirror_off"
        self._notify(t(key, n=pet_idx + 1, name=cfg.name), 1.8)

    def _toggle_pet_spin(self, pet_idx: int) -> None:
        if not (0 <= pet_idx < len(self.settings.pets)):
            return
        cfg = self.settings.pets[pet_idx]
        cfg.allow_spin = not cfg.allow_spin
        self._save_settings()
        key = "notif_pet_spin_on" if cfg.allow_spin else "notif_pet_spin_off"
        self._notify(t(key, n=pet_idx + 1, name=cfg.name), 1.8)

    def toggle_start_in_bureau(self) -> None:
        self.settings.start_in_bureau = not self.settings.start_in_bureau
        self._save_settings()
        self._notify(
            t("notif_start_bureau_on") if self.settings.start_in_bureau else t("notif_start_bureau_off"),
            2.2,
        )

    def _finish_install_update(self) -> None:
        info = self.updater.available_update
        ver = info.version if info else ""
        self._capture_stage_geometry()
        self._save_settings()
        if self.updater.launch_installer():
            self._notify(t("notif_update_installing", ver=ver), 2.0)
            self.running = False
        else:
            self._notify(t("notif_update_error", error=self.updater.error_message or "launch failed"), 3.5)

    def _trigger_update_action(self) -> None:
        st = self.updater.state
        info = self.updater.available_update
        if st in ("checking", "downloading", "verifying"):
            return
        if st == "ready":
            self._finish_install_update()
            return
        if st == "available" and info is not None:
            if is_frozen() and info.download_url:
                if self.updater.start_download():
                    self._notify(t("notif_update_downloading", ver=info.version), 3.0)
            else:
                self.updater.open_release_page()
                self._notify(t("notif_update_dev_browser", ver=info.version), 3.0)
            return
        self.updater.check_async(manual=True)
        self._notify(t("notif_update_checking"), 2.0)

    def _poll_updater_notices(self) -> None:
        notice = self.updater.pop_notice()
        if notice is None:
            return
        kind, detail = notice
        if kind == "available":
            self._notify(t("notif_update_available", ver=detail), 4.0)
            self._sync_jump_list()
        elif kind == "up_to_date":
            self._notify(t("notif_update_up_to_date", ver=detail), 2.2)
        elif kind == "ready":
            self._finish_install_update()
        elif kind == "error":
            self._notify(t("notif_update_error", error=detail), 3.5)

    def _reset_defaults(self) -> None:
        # Reset DSP/physics defaults while preserving the user's selected sprites!
        old_sprites = [(p.mascot_key, p.custom_sprite_path, p.visible) for p in self.settings.pets]
        n = self.settings.num_pets
        self.settings.pets = make_default_pets(n)
        for i, p in enumerate(self.settings.pets):
            if i < len(old_sprites):
                p.mascot_key, p.custom_sprite_path, p.visible = old_sprites[i]
        self.settings.frame_rate = 60
        self._sync_animators_from_settings()
        if self.settings.audio_mode == "per_pet":
            # Every pet is back on its default "global" source — re-apply it to the audio streams
            self.audio.sync_per_pet_sources_from_configs(self.settings.pets)
        self._layout_stage_buttons()
        self._save_settings()
        self._notify(t("notif_defaults_restored"), 2.2)

    def _select_audio_device(self, device: Optional[AudioDevice]) -> None:
        if device is None:
            self.audio.stop_stream()
            self.audio.demo_mode = True
            self._notify(t("notif_demo_active"))
        else:
            ok = self.audio.start(device)
            if ok:
                self.settings.global_device_name = device.name
                self._save_settings()
                self._notify(t("notif_source", device=device.display_name))
            else:
                self._notify(self.audio.error_message or t("notif_audio_open_err"), 3.5)

    def _toggle_demo(self) -> None:
        if self.audio.demo_mode:
            if self.audio.devices:
                self._select_audio_device(self.audio.current_device or self.audio.devices[0])
            else:
                self._notify(t("notif_no_audio_device"))
        else:
            self._select_audio_device(None)

    def toggle_always_on_top(self) -> None:
        self.settings.always_on_top = not self.settings.always_on_top
        if not self.transparent_mode:
            set_always_on_top(self.settings.always_on_top)
        self._save_settings()
        self._notify(t("notif_topmost_on") if self.settings.always_on_top else t("notif_topmost_off"), 1.8)

    def toggle_visual_effects(self) -> None:
        """Toggle visual effects (equalizer, floor rings, particles). Sleepy zzz particles always stay."""
        self.settings.show_visualizer = not self.settings.show_visualizer
        self._save_settings()
        self._notify(t("notif_visual_on") if self.settings.show_visualizer else t("notif_visual_off"), 1.5)

    def toggle_click_through(self) -> None:
        self.settings.click_through = not self.settings.click_through
        if self.transparent_mode:
            self.desktop_pets.set_click_through_all(self.settings.click_through)
        self._save_settings()
        state = t("click_through_on_bureau") if self.settings.click_through else t("off")
        self._notify(t("notif_click_through", state=state), 2.6)

    def _visible_pet_indices(self) -> List[int]:
        vis = [i for i, cfg in enumerate(self.settings.pets) if cfg.visible]
        return vis if vis else [0]

    def _ensure_default_bureau_positions(self, visible_indices: List[int]) -> None:
        _, (wl, wt, wr, wb) = get_monitors_info()[0]
        work_w = max(320, wr - wl)
        n = len(visible_indices)
        span = min(work_w - 140, max(280, n * 240))
        start_x = wl + (work_w - span) // 2
        for slot_pos, pet_idx in enumerate(visible_indices):
            cfg = self.settings.pets[pet_idx]
            cw, ch = DesktopPetManager.canvas_size_for_pet(cfg.image_size)
            if cfg.bureau_x is None or cfg.bureau_y is None:
                cx = start_x + int((slot_pos + 0.5) * (span / max(1, n)))
                cfg.bureau_x = int(clamp(cx - cw // 2, wl + 10, max(wl + 10, wr - cw - 10)))
                # Place feet cleanly right on top of the primary taskbar!
                cfg.bureau_y = int(clamp(wb - (ch - 26), wt + 10, max(wt + 10, wb - ch + 26)))
            else:
                # Auto-clamp off-screen pets if a secondary monitor was disconnected
                cfg.bureau_x, cfg.bureau_y = clamp_rect_to_monitors(cfg.bureau_x, cfg.bureau_y, cw, ch)

    def toggle_obs_mode(self) -> None:
        if self.transparent_mode:
            self.toggle_transparent_mode()
        self.obs_mode = not self.obs_mode
        self.in_settings_page = False
        self.dropdown.close()
        self.gallery.close()
        self._dragging_pet_idx = None
        self._resizing_pet_idx = None
        if self.obs_mode:
            pygame.display.set_caption(t("caption_obs"))
            bg_key, _ = self.obs_bg_options[self.obs_bg_index]
            self._notify(t("notif_obs_mode", bg=t(bg_key)), 3.2)
        else:
            pygame.display.set_caption(t("app_caption"))
            self._notify(t("notif_back_stage"), 1.8)

    def toggle_obs_visible_bureau(self) -> None:
        self.settings.obs_visible_bureau = not self.settings.obs_visible_bureau
        self._save_settings()
        state = t("obs_bureau_on") if self.settings.obs_visible_bureau else t("obs_bureau_off")
        self._notify(t("notif_bureau_obs", state=state), 2.6)

    def toggle_transparent_mode(self) -> None:
        if not self.transparent_mode:
            self._capture_stage_geometry()
        self.transparent_mode = not self.transparent_mode
        self._last_bureau_toggle_ts = time.monotonic()
        self.obs_mode = False
        self.in_settings_page = False
        self.dropdown.close()
        self.gallery.close()
        self._dragging_pet_idx = None
        self._resizing_pet_idx = None

        if self.transparent_mode:
            vis = self._visible_pet_indices()
            self._ensure_default_bureau_positions(vis)
            self.desktop_pets.close_all()
            created_any = False
            for pet_idx in vis:
                cfg = self.settings.pets[pet_idx]
                win = self.desktop_pets.create_pet_window(
                    pet_idx,
                    cfg.bureau_x or 100,
                    cfg.bureau_y or 100,
                    cfg.image_size,
                    self.settings.click_through,
                    title=t("win_title_pet", n=pet_idx + 1) + f" ({cfg.name})",
                    obs_visible=self.settings.obs_visible_bureau,
                )
                if win is not None:
                    created_any = True
            if created_any:
                set_stage_window_visible(False)
                self._save_settings()
            else:
                self.transparent_mode = False
                self._notify(t("notif_bureau_unavailable"))
        else:
            self.desktop_pets.close_all()
            set_stage_window_visible(True)
            bring_stage_to_front()
            if not is_stage_window_shown():
                force_show_stage_window()
            pygame.display.set_caption(t("app_caption"))
            set_always_on_top(self.settings.always_on_top)
            self._layout_stage_buttons()
            self._notify(t("notif_back_stage"))

    def _resize_pet(self, pet_idx: int, delta_px: int) -> None:
        cfg = self.settings.pets[pet_idx]
        cfg.image_size = int(clamp(cfg.image_size + delta_px, 64, 1024))
        if self.transparent_mode and pet_idx in self.desktop_pets.windows:
            win = self.desktop_pets.windows[pet_idx]
            win.image_size = cfg.image_size
            cw, ch = DesktopPetManager.canvas_size_for_pet(cfg.image_size)
            win.ensure_size(cw, ch)
            cfg.bureau_x = win.x
            cfg.bureau_y = win.y
        self._save_settings()
        self._notify(t("notif_pet_resize", n=pet_idx + 1, name=cfg.name, size=cfg.image_size), 1.3)

    def _stage_area_rect(self) -> pygame.Rect:
        w, h = self.stage_size
        return pygame.Rect(20, 56, w - 40, h - 288)

    def _pet_stage_anchor(self, pet_idx: int) -> Tuple[int, int]:
        stage = self._stage_area_rect()
        cfg = self.settings.pets[pet_idx]
        ax = int(stage.left + cfg.pos_x_rel * stage.width)
        ay = int(stage.top + cfg.pos_y_rel * stage.height)
        return ax, ay

    def _nearest_pet_to_point(self, pos: Tuple[int, int]) -> int:
        for i in range(len(self.pet_rects) - 1, -1, -1):
            if self.pet_rects[i].collidepoint(pos):
                return i
        best_i = self.selected_pet_idx
        best_d = 1e9
        for i, r in enumerate(self.pet_rects):
            d = (r.centerx - pos[0]) ** 2 + (r.centery - pos[1]) ** 2
            if d < best_d:
                best_d = d
                best_i = i
        return best_i

    def _settings_callbacks(self) -> Dict[str, Callable[..., Any]]:
        return {
            "on_close": self._close_settings_page,
            "on_reset_defaults": self._reset_defaults,
            "on_reset_pet": lambda: self._reset_single_pet(self.selected_pet_idx),
            "on_toggle_mirror": lambda: self._toggle_pet_mirror(self.selected_pet_idx),
            "on_toggle_spin": lambda: self._toggle_pet_spin(self.selected_pet_idx),
            "on_set_num_pets": self._set_num_pets,
            "on_toggle_click_through": self.toggle_click_through,
            "on_toggle_topmost": self.toggle_always_on_top,
            "on_toggle_obs_bureau": self.toggle_obs_visible_bureau,
            "on_toggle_start_bureau": self.toggle_start_in_bureau,
            "on_toggle_effects": self.toggle_visual_effects,
            "on_update_action": self._trigger_update_action,
            "on_open_support": self._open_support_page,
            "on_select_pet": self._select_pet,
            "on_open_gallery": self.gallery.open,
            "on_open_source": lambda: self._open_source_picker(self.selected_pet_idx),
            "on_set_language": self._set_language,
            "on_settings_changed": self._on_settings_changed,
        }

    def _select_pet(self, idx: int) -> None:
        self.selected_pet_idx = int(clamp(idx, 0, len(self.settings.pets) - 1))

    def _set_language(self, lang: str) -> None:
        if lang not in ("fr", "en") or lang == self.settings.language:
            return
        self.settings.language = lang
        set_language(lang)
        self.tray.update_tooltip()
        self._sync_jump_list()
        self._save_settings()
        self._layout_stage_buttons()
        self._notify(t("notif_language_changed", lang=t(f"lang_name_{lang}")), 2.0)

    def _close_settings_page(self) -> None:
        self.settings_page.clear_focus(self.settings.pets[self.selected_pet_idx])
        self.settings_page.info_open = False
        self.in_settings_page = False
        self._save_settings()

    def _open_support_page(self) -> None:
        """Open the Ko-fi support page in the user's default browser."""
        try:
            webbrowser.open(APP_KOFI_URL)
        except Exception:
            logger.warning("Failed to open support URL %s", APP_KOFI_URL, exc_info=True)
        self._notify(t("notif_support_opened"), 2.8)

    def _on_settings_changed(self) -> None:
        self._sync_animators_from_settings()
        self._save_settings()

    def _handle_desktop_pet_events(self) -> None:
        for ev in self.desktop_pets.pump_events():
            kind = ev[0]
            if kind == "moved":
                _, pet_idx, x, y = ev
                if 0 <= pet_idx < len(self.settings.pets):
                    self.settings.pets[pet_idx].bureau_x = x
                    self.settings.pets[pet_idx].bureau_y = y
                    self._save_settings()
            elif kind == "poke":
                _, pet_idx = ev
                if 0 <= pet_idx < len(self.animators):
                    cfg = self.settings.pets[pet_idx]
                    self.animators[pet_idx].trigger_pet_poke(cfg.color, allow_spin=cfg.allow_spin)
            elif kind == "resize":
                _, pet_idx, delta = ev
                if 0 <= pet_idx < len(self.settings.pets):
                    self._resize_pet(pet_idx, delta)
            elif kind == "drop_file":
                _, pet_idx, path_str = ev
                if 0 <= pet_idx < len(self.settings.pets) and Path(path_str).suffix.lower() in SUPPORTED_IMAGE_EXTS:
                    self._load_custom_for_pet(pet_idx, path_str)
            elif kind == "exit_bureau":
                if self.transparent_mode:
                    self.toggle_transparent_mode()
                break

    def _execute_shell_action(self, action: str) -> None:
        if action == "show_stage":
            if self.transparent_mode:
                self.toggle_transparent_mode()
            elif self.obs_mode:
                self.toggle_obs_mode()
            self.in_settings_page = False
            bring_stage_to_front()
            if not is_stage_window_shown():
                force_show_stage_window()
        elif action == "open_settings":
            if self.transparent_mode:
                self.toggle_transparent_mode()
            elif self.obs_mode:
                self.toggle_obs_mode()
            self.dropdown.close()
            self.gallery.close()
            self.in_settings_page = True
            bring_stage_to_front()
            if not is_stage_window_shown():
                force_show_stage_window()
        elif action == "toggle_bureau":
            self.toggle_transparent_mode()
        elif action == "toggle_click_through":
            self.toggle_click_through()
        elif action == "toggle_obs":
            self.toggle_obs_mode()
            if self.obs_mode:
                bring_stage_to_front()
        elif action == "toggle_demo":
            self._toggle_demo()
        elif action == "recenter":
            self._recenter_pets()
        elif action == "update_action":
            self._trigger_update_action()
        elif action == "quit":
            self.running = False

    def _handle_tray_events(self) -> None:
        for action in self.tray.pump_events():
            self._execute_shell_action(action)
            if not self.running:
                return
        for action in self.ipc.pump_actions():
            self._execute_shell_action(action)
            if not self.running:
                return

    def _open_source_picker(self, pet_idx: Optional[int] = None) -> None:
        """Refresh audio sources and open the Audio Source picker modal (Stage & Settings).

        When opened from a pet (Settings pet card / A shortcut in Settings) and the app is in Global
        mode, switch to Source/Pet mode straight away: picking e.g. the mic then targets ONLY that
        pet, and the other pets are pinned to the source that used to be global (now a targeted
        source on its own).
        """
        self.audio.refresh_devices()
        self.audio.refresh_windows()
        if pet_idx is not None and 0 <= pet_idx < len(self.settings.pets):
            self.selected_pet_idx = pet_idx
            if self.settings.audio_mode == "global":
                was_demo = self.audio.demo_mode
                self._set_audio_mode("per_pet")
                if was_demo:
                    # Global source was the 124 BPM demo: keep every pet on demo as a targeted source
                    for i, pcfg in enumerate(self.settings.pets):
                        self.audio.set_pet_demo_source(i)
                        pcfg.source_kind = "demo"
                        pcfg.source_id = "demo"
                        pcfg.source_label = t("demo_source_label")
                    self._save_settings()
        self.dropdown.open()

    def _handle_view_shortcut(self, event: pygame.event.Event, allow_randomize: bool = False) -> bool:
        """Apply a Stage-style keyboard shortcut (pet select, mascot cycle, toggles...).

        Shared by the Stage view and the Settings page. R (randomize) is Stage-only.
        Returns True when the key was recognized and handled.
        """
        key = event.key
        if key == pygame.K_o:
            self.toggle_obs_mode()
        elif key == pygame.K_b and self.obs_mode:
            self.obs_bg_index = (self.obs_bg_index + 1) % len(self.obs_bg_options)
            bg_key, _ = self.obs_bg_options[self.obs_bg_index]
            self._notify(t("notif_obs_bg", bg=t(bg_key)), 1.5)
        elif key == pygame.K_t:
            # Right after a Ctrl+Alt+T hotkey toggle the Stage window regains focus while T is
            # still held: its repeated KEYDOWN would toggle straight back to Bureau mode (the
            # window "blinks" open then closes again). Ignore T for a short grace period.
            if time.monotonic() - self._last_bureau_toggle_ts >= 0.6:
                self.toggle_transparent_mode()
        elif key == pygame.K_p and not self.transparent_mode:
            self.toggle_always_on_top()
        elif key == pygame.K_c:
            self.toggle_click_through()
        elif key == pygame.K_v:
            self.toggle_visual_effects()
        elif key == pygame.K_d:
            self._toggle_demo()
        elif key == pygame.K_r and allow_randomize:
            self._randomize_pets()
        elif key == pygame.K_f:
            self._toggle_pet_mirror(self.selected_pet_idx)
        elif key == pygame.K_g and not self.transparent_mode:
            self.dropdown.close()
            self.gallery.open()
        elif key == pygame.K_a and not self.transparent_mode:
            # In Settings, A opens the picker for the selected pet (switching out of Global mode if needed)
            self._open_source_picker(self.selected_pet_idx if self.in_settings_page else None)
        elif key == pygame.K_LEFT:
            self._cycle_mascot(self.selected_pet_idx, -1)
        elif key == pygame.K_RIGHT:
            self._cycle_mascot(self.selected_pet_idx, 1)
        elif key == pygame.K_SPACE:
            for i, anim in enumerate(self.animators):
                cfg = self.settings.pets[i]
                anim.trigger_pet_poke(cfg.color, allow_spin=cfg.allow_spin)
        elif pygame.K_1 <= key <= pygame.K_6:
            idx = key - pygame.K_1
            if idx < len(self.settings.pets):
                self._select_pet(idx)
        else:
            return False
        return True

    def _handle_events(self) -> None:
        self._handle_tray_events()
        if not self.running:
            return

        # Check Windows global hotkeys (works even when Click-Through is ON and unfocused!)
        for hk in self.hotkeys.poll():
            if hk == "toggle_click_through":
                self.toggle_click_through()
            elif hk == "toggle_bureau":
                self.toggle_transparent_mode()

        if self.transparent_mode:
            self.desktop_pets.sync_click_through_with_ctrl(self.settings.click_through)
            self._handle_desktop_pet_events()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return
            return

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.VIDEORESIZE and not self.transparent_mode:
                self._sync_stage_size(event.w, event.h)
                continue

            if (
                event.type
                in (
                    getattr(pygame, "WINDOWSIZECHANGED", -1),
                    getattr(pygame, "WINDOWMAXIMIZED", -1),
                    getattr(pygame, "WINDOWRESTORED", -1),
                )
                and not self.transparent_mode
            ):
                self._sync_stage_size()
                continue

            # Drag & Drop a PNG/GIF file from Windows Explorer onto any pet!
            if event.type == pygame.DROPFILE:
                dropped = Path(event.file)
                if dropped.suffix.lower() in SUPPORTED_IMAGE_EXTS:
                    if not self.in_settings_page and self.pet_rects:
                        target_idx = self._nearest_pet_to_point(pygame.mouse.get_pos())
                    else:
                        target_idx = self.selected_pet_idx
                    self.selected_pet_idx = target_idx
                    self._load_custom_for_pet(target_idx, str(dropped))
                else:
                    self._notify(t("notif_formats"))
                continue

            # Gallery modal takes priority on BOTH Stage and Settings pages!
            if self.gallery.is_open:
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_g):
                    self.gallery.close()
                elif event.type == pygame.MOUSEWHEEL:
                    self.gallery.handle_scroll(event.y)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                    self.gallery.handle_click(
                        event.pos,
                        event.button,
                        on_select=lambda k: self._assign_mascot_to_pet(self.selected_pet_idx, k),
                        on_load_preset=self._load_preset_from_slot,
                        on_save_preset=self._save_preset_to_slot,
                        on_save_next_preset=self._save_preset_next_slot,
                        on_delete_custom=self._delete_saved_custom_sprite,
                    )
                continue

            # Audio source picker modal (works over Stage and Settings alike)
            if self.dropdown.is_open:
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_a):
                    self.dropdown.close()
                elif event.type == pygame.MOUSEWHEEL:
                    self.dropdown.handle_scroll(event.y)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.dropdown.handle_click(
                        event.pos,
                        on_set_mode=self._set_audio_mode,
                        on_select_pet=self._select_pet,
                        on_select_source=self._on_dropdown_select_source,
                        on_refresh=self._refresh_all_audio_sources,
                    )
                continue

            # Settings page mode (same view shortcuts as Stage — R stays Stage-only)
            if self.in_settings_page and not self.transparent_mode:
                if (
                    event.type == pygame.KEYDOWN
                    and self.settings_page.focused_attr is None
                    and not self.settings_page.info_open
                    and event.key not in (pygame.K_ESCAPE, pygame.K_s)
                    and self._handle_view_shortcut(event, allow_randomize=False)
                ):
                    continue
                self.settings_page.handle_event(event, self.settings, self.selected_pet_idx, self._settings_callbacks())
                continue

            # Global keys in Stage / Bureau mode
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.dropdown.is_open:
                        self.dropdown.close()
                    elif self.obs_mode:
                        self.toggle_obs_mode()
                    elif self.transparent_mode:
                        self.toggle_transparent_mode()
                    else:
                        self.running = False
                elif event.key == pygame.K_s and not self.transparent_mode:
                    self.dropdown.close()
                    self.in_settings_page = True
                else:
                    self._handle_view_shortcut(event, allow_randomize=True)
                continue

            # ---- Stage Mode ----
            # Right-click exits Mode OBS cleanly back to Stage
            if self.obs_mode and event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                self.toggle_obs_mode()
                continue

            # Mouse wheel over a pet on stage (or in Mode OBS) resizes it smoothly!
            if event.type == pygame.MOUSEWHEEL:
                mpos = pygame.mouse.get_pos()
                area = self.screen.get_rect() if self.obs_mode else self._stage_area_rect()
                if area.collidepoint(mpos) and self.pet_rects:
                    target = self._nearest_pet_to_point(mpos)
                    self.selected_pet_idx = target
                    self._resize_pet(target, 16 if event.y > 0 else -16)
                continue

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self._dragging_pet_idx is not None:
                    if not self._dragging_pet_moved:
                        i = self._dragging_pet_idx
                        cfg = self.settings.pets[i]
                        self.animators[i].trigger_pet_poke(cfg.color, allow_spin=cfg.allow_spin)
                    else:
                        self._save_settings()
                    self._dragging_pet_idx = None
                if self._resizing_pet_idx is not None:
                    self._save_settings()
                    self._resizing_pet_idx = None
                continue

            if event.type == pygame.MOUSEMOTION:
                if self._resizing_pet_idx is not None:
                    dy = self._resize_start_y - event.pos[1]
                    cfg = self.settings.pets[self._resizing_pet_idx]
                    cfg.image_size = int(clamp(self._resize_start_size + dy * 2, 64, 1024))
                    continue
                if self._dragging_pet_idx is not None:
                    stage = self.screen.get_rect() if self.obs_mode else self._stage_area_rect()
                    cfg = self.settings.pets[self._dragging_pet_idx]
                    cfg.pos_x_rel = clamp((event.pos[0] - stage.left) / max(1, stage.width), 0.06, 0.94)
                    cfg.pos_y_rel = clamp((event.pos[1] - stage.top) / max(1, stage.height), 0.25, 0.95)
                    self._dragging_pet_moved = True
                    continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if self.obs_mode:
                    for idx in range(len(self.pet_rects) - 1, -1, -1):
                        if self.pet_rects[idx].collidepoint(pos):
                            self.selected_pet_idx = idx
                            self._dragging_pet_idx = idx
                            self._dragging_pet_moved = False
                            break
                    continue
                if self._stage_update_visible() and self.btn_update.hit(pos):
                    self._trigger_update_action()
                elif self.btn_settings.hit(pos):
                    self.in_settings_page = True
                elif self.btn_pin.hit(pos):
                    self.toggle_always_on_top()
                elif self.btn_demo.hit(pos):
                    self._toggle_demo()
                elif self.btn_obs.hit(pos):
                    self.toggle_obs_mode()
                elif self.btn_bureau.hit(pos):
                    self.toggle_transparent_mode()
                elif self.btn_source.hit(pos):
                    self._open_source_picker()
                elif self.btn_refresh.hit(pos):
                    self._refresh_all_audio_sources()
                elif self.btn_prev_mascot.hit(pos):
                    self._cycle_mascot(self.selected_pet_idx, -1)
                elif self.btn_next_mascot.hit(pos):
                    self._cycle_mascot(self.selected_pet_idx, 1)
                elif self.btn_gallery.hit(pos):
                    self.gallery.open()
                elif self.btn_custom.hit(pos):
                    self._assign_mascot_to_pet(self.selected_pet_idx, "custom")
                elif self.btn_hide.hit(pos):
                    cfg = self.settings.pets[self.selected_pet_idx]
                    if cfg.visible and len(self._visible_pet_indices()) <= 1:
                        self._notify(t("notif_keep_one_visible"), 2.0)
                    else:
                        cfg.visible = not cfg.visible
                        self._save_settings()
                elif self.btn_click_through.hit(pos):
                    self.toggle_click_through()
                elif self.btn_recenter.hit(pos):
                    self._recenter_pets()
                elif self.btn_random.hit(pos):
                    self._randomize_pets()
                elif self.resize_handle_rect and self.resize_handle_rect.collidepoint(pos):
                    self._resizing_pet_idx = self.selected_pet_idx
                    self._resize_start_y = pos[1]
                    self._resize_start_size = self.settings.pets[self.selected_pet_idx].image_size
                else:
                    handled = False
                    for idx, btn in enumerate(self.pet_tab_buttons):
                        if btn.hit(pos):
                            self.selected_pet_idx = idx
                            cfg = self.settings.pets[idx]
                            self.animators[idx].trigger_pet_poke(cfg.color, allow_spin=cfg.allow_spin)
                            handled = True
                            break
                    if not handled:
                        # Hit test floor badges first
                        for idx, br in enumerate(self.badge_rects):
                            if br.collidepoint(pos):
                                self.selected_pet_idx = idx
                                cfg = self.settings.pets[idx]
                                self.animators[idx].trigger_pet_poke(cfg.color, allow_spin=cfg.allow_spin)
                                handled = True
                                break
                    if not handled:
                        # Hit test pets for drag-and-drop repositioning (top-most first)
                        for idx in range(len(self.pet_rects) - 1, -1, -1):
                            if self.pet_rects[idx].collidepoint(pos):
                                self.selected_pet_idx = idx
                                self._dragging_pet_idx = idx
                                self._dragging_pet_moved = False
                                break

    def _draw_pet_badge(
        self,
        idx: int,
        cfg: PetConfig,
        cx: int,
        top_y: int,
        sig: PetAudioSignal,
        selected: bool,
    ) -> pygame.Rect:
        bw = 112 if len(self.settings.pets) <= 4 else 94
        rect = pygame.Rect(cx - bw // 2, top_y, bw, 32)
        bg = (34, 32, 58) if selected else (24, 24, 44)
        border = cfg.color if selected else PANEL_BORDER
        pygame.draw.rect(self.screen, bg, rect, border_radius=8)
        pygame.draw.rect(self.screen, border, rect, width=2 if selected else 1, border_radius=8)

        if self.settings.audio_mode == "per_pet":
            short_src = cfg.source_label
            for _pfx in ("prefix_window_audio", "prefix_window", "prefix_audio_pc", "prefix_input"):
                short_src = short_src.replace(t(_pfx) + " ", "")
            hz_lbl = short_src if short_src else f"{cfg.name} ({t('badge_global_suffix')})"
        else:
            hz_lbl = f"{cfg.name} ({int(cfg.freq_min)}-{int(cfg.freq_max)})"
        lbl = self.fonts["small_bold"].render(
            truncate_text(self.fonts["small_bold"], hz_lbl, bw - 12),
            True,
            cfg.color if selected else TEXT_MAIN,
        )
        self.screen.blit(lbl, (rect.left + 6, rect.top + 3))

        bar_bg = pygame.Rect(rect.left + 6, rect.top + 21, rect.width - 12, 5)
        pygame.draw.rect(self.screen, (42, 44, 72), bar_bg, border_radius=3)
        fill_w = max(0, int(bar_bg.width * clamp(sig.energy, 0.0, 1.0)))
        if fill_w > 0:
            pygame.draw.rect(self.screen, cfg.color, (bar_bg.left, bar_bg.top, fill_w, bar_bg.height), border_radius=3)
        return rect

    def _stage_update_visible(self) -> bool:
        return self.updater.state in ("available", "downloading", "verifying", "ready")

    def _draw_stage(self, audio: AudioFrame) -> None:
        if self.screen.get_size() != self.stage_size:
            self._sync_stage_size()
        w, h = self.stage_size
        mouse_pos = pygame.mouse.get_pos()
        stage = self._stage_area_rect()
        floor_y = int(stage.top + 0.84 * stage.height)

        max_flash = max((a.beat_flash for a in self.animators), default=0.0)
        self.bg.draw(self.screen, audio, max_flash, floor_y, self.settings.show_visualizer)

        # Header bar
        title = self.fonts["title"].render("MusicPet", True, TEXT_MAIN)
        self.screen.blit(title, (24, 16))
        dot_r = int(5 + max_flash * 4)
        dot_col = lerp_color(
            (70, 74, 112), ACCENT_PINK if audio.beat else ACCENT_CYAN, min(1.0, audio.volume + max_flash)
        )
        pygame.draw.circle(self.screen, dot_col, (128, 30), dot_r)

        # BPM pill left of Settings button
        bpm_text = t("bpm_format", bpm=int(round(audio.bpm))) if audio.bpm >= 30 else t("bpm_none")
        bpm_rect = pygame.Rect(self.btn_settings.rect.left - 84, 16, 76, 30)
        pygame.draw.rect(self.screen, (28, 30, 54), bpm_rect, border_radius=9)
        pygame.draw.rect(
            self.screen, lerp_color(PANEL_BORDER, ACCENT_CYAN, max_flash), bpm_rect, width=1, border_radius=9
        )
        bpm_surf = self.fonts["bold"].render(bpm_text, True, ACCENT_CYAN if audio.bpm >= 30 else TEXT_MUTED)
        self.screen.blit(bpm_surf, bpm_surf.get_rect(center=bpm_rect.center))

        # Subtle update pill left of BPM only when a newer release is available / downloading
        if self._stage_update_visible():
            ust = self.updater.state
            uinfo = self.updater.available_update
            if ust in ("downloading", "verifying"):
                self.btn_update.label = t("btn_update_dl", pct=int(round(self.updater.progress * 100)))
                self.btn_update.accent = (44, 128, 152)
            elif ust == "ready" and uinfo is not None:
                self.btn_update.label = t("btn_update_install", ver=uinfo.version)
                self.btn_update.accent = (34, 156, 84)
            else:
                self.btn_update.label = t("btn_update_avail", ver=uinfo.version if uinfo else "")
                self.btn_update.accent = (34, 156, 84)
            self.btn_update.active = True
            uw = max(84, min(116, self.fonts["small_bold"].size(self.btn_update.label)[0] + 20))
            self.btn_update.rect = pygame.Rect(bpm_rect.left - 8 - uw, 16, uw, 30)
            if self.btn_update.rect.left > 142:
                self.btn_update.draw(self.screen, self.fonts["small_bold"], mouse_pos)

        self.btn_settings.label = t("btn_settings")
        self.btn_pin.label = t("btn_pin")
        self.btn_demo.label = t("btn_demo")
        self.btn_bureau.label = t("btn_bureau")
        self.btn_custom.label = t("btn_custom")
        self.btn_recenter.label = t("btn_recenter")
        self.btn_random.label = t("btn_random")

        self.btn_settings.draw(self.screen, self.fonts["bold"], mouse_pos)
        self.btn_pin.active = self.settings.always_on_top
        self.btn_pin.draw(self.screen, self.fonts["bold"], mouse_pos)
        self.btn_demo.active = self.audio.demo_mode
        self.btn_demo.draw(self.screen, self.fonts["bold"], mouse_pos)
        self.btn_obs.active = self.obs_mode
        self.btn_obs.draw(self.screen, self.fonts["bold"], mouse_pos)
        self.btn_bureau.draw(self.screen, self.fonts["bold"], mouse_pos)

        # Draw all active pets (1..6) at their drag-and-drop anchors!
        self.pet_rects = []
        self.badge_rects = []
        self.resize_handle_rect = None

        for i, cfg in enumerate(self.settings.pets):
            sig = audio.pet_signals[i] if i < len(audio.pet_signals) else PetAudioSignal()
            ax, ay = self._pet_stage_anchor(i)
            is_sel = i == self.selected_pet_idx

            if cfg.visible:
                r = self.animators[i].draw(
                    self.screen,
                    anchor_x=ax,
                    ground_y=ay,
                    cfg=cfg,
                    sig=sig,
                    show_effects=self.settings.show_visualizer,
                    transparent_mode=False,
                    selected=is_sel,
                )
                self.pet_rects.append(r)

                # Interactive resize handle on top-right corner of selected pet when hovered or resizing
                if is_sel and (r.inflate(24, 24).collidepoint(mouse_pos) or self._resizing_pet_idx == i):
                    hr = pygame.Rect(r.right - 8, r.top - 8, 16, 16)
                    pygame.draw.rect(self.screen, (22, 24, 44), hr, border_radius=4)
                    pygame.draw.rect(self.screen, ACCENT_CYAN, hr, width=2, border_radius=4)
                    pygame.draw.line(
                        self.screen, ACCENT_CYAN, (hr.left + 4, hr.bottom - 4), (hr.right - 4, hr.top + 4), 2
                    )
                    self.resize_handle_rect = hr
            else:
                ph = pygame.Rect(ax - 46, ay - 96, 92, 92)
                self.pet_rects.append(ph)
                ph_s = pygame.Surface(ph.size, pygame.SRCALPHA)
                pygame.draw.rect(ph_s, (*cfg.color, 20 if is_sel else 10), ph_s.get_rect(), border_radius=14)
                pygame.draw.rect(ph_s, (*cfg.color, 90 if is_sel else 45), ph_s.get_rect(), width=1, border_radius=14)
                self.screen.blit(ph_s, ph.topleft)
                mt = self.fonts["small"].render(t("masked_label"), True, TEXT_MUTED)
                self.screen.blit(mt, mt.get_rect(center=ph.center))

            badge_y = min(stage.bottom - 26, ay + 12)
            self.badge_rects.append(self._draw_pet_badge(i, cfg, ax, badge_y, sig, is_sel))

        # ---- Bottom Control Dock ----
        dock_top = h - 224
        dock = pygame.Rect(20, dock_top, w - 40, 210)
        pygame.draw.rect(self.screen, PANEL_BG, dock, border_radius=16)
        pygame.draw.rect(self.screen, PANEL_BORDER, dock, width=1, border_radius=16)

        # Row 1: Source Audio + Refresh
        sel_cfg_top = self.settings.pets[self.selected_pet_idx]
        if self.settings.audio_mode == "per_pet":
            pet_src = sel_cfg_top.source_label or (
                t("source_global_dev", dev=self.audio.current_device.display_name)
                if self.audio.current_device
                else t("source_global_audio_pc")
            )
            src_label = t("source_pet_fmt", n=self.selected_pet_idx + 1, src=pet_src)
        elif self.audio.demo_mode:
            src_label = t("source_global_demo")
        elif self.audio.current_device:
            src_label = t("source_global_fmt", dev=self.audio.current_device.display_name)
        else:
            src_label = t("source_global_none")
        self.btn_source.label = src_label
        self.btn_source.draw(self.screen, self.fonts["ui"], mouse_pos)
        cx_ch, cy_ch = self.btn_source.rect.right - 16, self.btn_source.rect.centery
        pygame.draw.polygon(
            self.screen, TEXT_MUTED, [(cx_ch - 5, cy_ch - 2), (cx_ch + 5, cy_ch - 2), (cx_ch, cy_ch + 4)]
        )

        self.btn_refresh.draw(self.screen, self.fonts["bold"], mouse_pos)
        rcx, rcy = self.btn_refresh.rect.center
        pygame.draw.arc(
            self.screen, TEXT_MAIN, pygame.Rect(rcx - 7, rcy - 7, 14, 14), math.radians(35), math.radians(325), 2
        )
        pygame.draw.polygon(self.screen, TEXT_MAIN, [(rcx + 4, rcy - 7), (rcx + 8, rcy - 3), (rcx + 2, rcy - 2)])

        # Row 2: Pet selector tabs
        for i, btn in enumerate(self.pet_tab_buttons):
            cfg = self.settings.pets[i]
            char = self.animators[i].character
            cname = char.name if (cfg.visible and char is not None) else t("masked_label")
            btn.label = f"{cfg.name}: {cname}" if len(self.settings.pets) <= 3 else f"P{i + 1}: {cname}"
            btn.active = i == self.selected_pet_idx
            btn.draw(self.screen, self.fonts["small_bold"] if btn.active else self.fonts["small"], mouse_pos)
            pygame.draw.circle(self.screen, cfg.color, (btn.rect.left + 10, btn.rect.centery), 4)

        # Row 3: Mascot controls for selected pet
        sel_cfg = self.settings.pets[self.selected_pet_idx]
        self.btn_prev_mascot.draw(self.screen, self.fonts["bold"], mouse_pos)
        self.btn_gallery.label = t("btn_gallery_fmt", count=len(self.builtin_characters), n=self.selected_pet_idx + 1)
        self.btn_gallery.draw(self.screen, self.fonts["bold"], mouse_pos)
        self.btn_next_mascot.draw(self.screen, self.fonts["bold"], mouse_pos)
        self.btn_custom.active = bool(sel_cfg.custom_sprite_path)
        self.btn_custom.draw(self.screen, self.fonts["ui"], mouse_pos)
        self.btn_hide.label = t("btn_hide") if sel_cfg.visible else t("btn_show")
        self.btn_hide.active = not sel_cfg.visible
        self.btn_hide.draw(self.screen, self.fonts["ui"], mouse_pos)

        # Row 4: Click-Through quick toggle + quick info + Random
        self.btn_click_through.label = (
            f"{t('btn_click_through')} : {t('on') if self.settings.click_through else t('off')}"
        )
        self.btn_click_through.active = self.settings.click_through
        self.btn_click_through.draw(self.screen, self.fonts["small_bold"], mouse_pos)
        self.btn_recenter.draw(self.screen, self.fonts["small_bold"], mouse_pos)

        info_x = self.btn_recenter.rect.right + 14
        info_max_w = max(60, self.btn_random.rect.left - 14 - info_x)
        info_s = t(
            "stage_info_fmt",
            n=self.selected_pet_idx + 1,
            fmin=int(sel_cfg.freq_min),
            fmax=int(sel_cfg.freq_max),
            size=sel_cfg.image_size,
            opacity=int(sel_cfg.opacity),
            fps=self.settings.frame_rate,
        )
        info_surf = self.fonts["small"].render(truncate_text(self.fonts["small"], info_s, info_max_w), True, TEXT_MUTED)
        self.screen.blit(info_surf, (info_x, self.btn_click_through.rect.top + 8))

        self.btn_random.draw(self.screen, self.fonts["small_bold"], mouse_pos)

        # Footer hints
        tip = self.fonts["small"].render(
            t("stage_tip"),
            True,
            (122, 128, 164),
        )
        self.screen.blit(tip, tip.get_rect(center=(w // 2, dock.bottom - 14)))

        # Toast pill
        if self.toast_timer > 0.0 and self.toast_text:
            alpha = min(235, int(235 * min(1.0, self.toast_timer * 2.0)))
            msg = truncate_text(self.fonts["small"], self.toast_text, w - 120)
            tw, th = self.fonts["small"].size(msg)
            toast_surf = pygame.Surface((tw + 26, th + 10), pygame.SRCALPHA)
            pygame.draw.rect(toast_surf, (18, 20, 40, alpha), toast_surf.get_rect(), border_radius=12)
            pygame.draw.rect(toast_surf, (*ACCENT_CYAN, alpha), toast_surf.get_rect(), width=1, border_radius=12)
            txt = self.fonts["small"].render(msg, True, TEXT_MAIN)
            toast_surf.blit(txt, (13, 5))
            self.screen.blit(toast_surf, toast_surf.get_rect(midtop=(w // 2, 56)))

        # Modals
        self._draw_dropdown_if_open(mouse_pos)
        self._draw_gallery_if_open(mouse_pos)

    def _draw_dropdown_if_open(self, mouse_pos: Tuple[int, int]) -> None:
        if not self.dropdown.is_open:
            return
        self.dropdown.draw(
            self.screen,
            self.settings.audio_mode,
            self.audio.devices,
            self.audio.windows,
            self.audio.current_device,
            self.audio.demo_mode,
            self.settings.pets,
            self.selected_pet_idx,
            self.fonts["ui"],
            self.fonts["title"],
            self.fonts["small"],
            mouse_pos,
        )

    def _draw_gallery_if_open(self, mouse_pos: Tuple[int, int]) -> None:
        if not self.gallery.is_open:
            return
        sel_cfg = self.settings.pets[self.selected_pet_idx]
        cur_key = "custom" if sel_cfg.custom_sprite_path else sel_cfg.mascot_key
        self.gallery.draw(
            self.screen,
            self.builtin_characters,
            self._get_saved_custom_characters(),
            self.settings.sprite_presets,
            cur_key,
            sel_cfg.custom_sprite_path,
            t("gallery_band", n=self.selected_pet_idx + 1, name=sel_cfg.name),
            sel_cfg.color,
            self.fonts["small"],
            self.fonts["title"],
            mouse_pos,
        )

    def _draw_obs_stage(self, audio: AudioFrame) -> None:
        """Clean UI-free Chroma Key / OBS Window Capture mode (press B for Green/Blue/Magenta/Dark)."""
        if self.screen.get_size() != self.stage_size:
            self._sync_stage_size()
        w, h = self.stage_size
        _, bg_col = self.obs_bg_options[self.obs_bg_index]
        self.screen.fill(bg_col)
        self.pet_rects = []

        for i, cfg in enumerate(self.settings.pets):
            sig = audio.pet_signals[i] if i < len(audio.pet_signals) else PetAudioSignal()
            ax = int(cfg.pos_x_rel * w)
            ay = int(cfg.pos_y_rel * h)
            if cfg.visible:
                r = self.animators[i].draw(
                    self.screen,
                    anchor_x=ax,
                    ground_y=ay,
                    cfg=cfg,
                    sig=sig,
                    show_effects=self.settings.show_visualizer,
                    transparent_mode=True,
                    selected=False,
                )
                self.pet_rects.append(r)
            else:
                self.pet_rects.append(pygame.Rect(0, 0, 0, 0))

        # Brief fade-out hint toast only right after entering OBS mode (disappears completely for clean capture!)
        if self.toast_timer > 0.0 and self.toast_text:
            alpha = min(220, int(220 * min(1.0, self.toast_timer * 2.0)))
            msg = truncate_text(self.fonts["small"], self.toast_text, w - 80)
            tw, th = self.fonts["small"].size(msg)
            toast_surf = pygame.Surface((tw + 24, th + 10), pygame.SRCALPHA)
            pygame.draw.rect(toast_surf, (18, 20, 40, alpha), toast_surf.get_rect(), border_radius=10)
            txt = self.fonts["small"].render(msg, True, TEXT_MAIN)
            toast_surf.blit(txt, (12, 5))
            self.screen.blit(toast_surf, toast_surf.get_rect(midtop=(w // 2, 16)))

    def _draw_transparent_pets(self, audio: AudioFrame) -> None:
        for pet_idx, win in list(self.desktop_pets.windows.items()):
            if pet_idx >= len(self.settings.pets):
                continue
            cfg = self.settings.pets[pet_idx]
            sig = audio.pet_signals[pet_idx] if pet_idx < len(audio.pet_signals) else PetAudioSignal()
            win.surface.fill((0, 0, 0, 0))
            self.animators[pet_idx].draw(
                win.surface,
                anchor_x=win.width // 2,
                ground_y=win.height - 26,
                cfg=cfg,
                sig=sig,
                show_effects=self.settings.show_visualizer,
                transparent_mode=True,
                selected=False,
            )
            win.present()

    def run(self) -> None:
        try:
            while self.running:
                dt = self.clock.tick(self.settings.frame_rate) / 1000.0
                self._handle_events()
                if not self.running:
                    break

                if self.toast_timer > 0.0:
                    self.toast_timer = max(0.0, self.toast_timer - dt)

                self._poll_updater_notices()
                if not self.running:
                    break
                self._sync_jump_list()

                # Periodically auto-reattach per-pet window captures if a target app opens/restarts
                if self.settings.audio_mode == "per_pet" and not self.audio.demo_mode:
                    self._reconnect_timer += dt
                    if self._reconnect_timer >= 3.0:
                        self._reconnect_timer = 0.0
                        reconn = self.audio.poll_per_pet_auto_reconnect(self.settings.pets)
                        if reconn:
                            self._save_settings()
                            p_idx, src_name = reconn[0]
                            self._notify(t("notif_pet_reconnected", n=p_idx + 1, src=src_name), 2.4)

                audio_frame = self.audio.analyze(dt, self.settings.pets, focus_pet_idx=self.selected_pet_idx)
                for i, (anim, cfg) in enumerate(zip(self.animators, self.settings.pets, strict=False)):
                    sig = audio_frame.pet_signals[i] if i < len(audio_frame.pet_signals) else PetAudioSignal()
                    anim.update(dt, cfg, sig, sig.source_active, bpm=audio_frame.bpm)

                if self.transparent_mode:
                    self._draw_transparent_pets(audio_frame)
                elif self.obs_mode:
                    self._draw_obs_stage(audio_frame)
                    pygame.display.flip()
                elif self.in_settings_page:
                    self.settings_page.update_hold(dt, self.settings, self.selected_pet_idx, self._settings_callbacks())
                    sel_sig = (
                        audio_frame.pet_signals[self.selected_pet_idx]
                        if self.selected_pet_idx < len(audio_frame.pet_signals)
                        else PetAudioSignal()
                    )
                    sel_char = self.animators[self.selected_pet_idx].character
                    self.settings_page.draw(
                        self.screen,
                        dt,
                        self.settings,
                        self.selected_pet_idx,
                        sel_sig,
                        sel_char.name if sel_char else t("mascot_fallback"),
                        self.fonts,
                        pet_animator=self.animators[self.selected_pet_idx],
                        updater=self.updater,
                        spectrum=audio_frame.eq_spectrum,
                    )
                    self._draw_dropdown_if_open(pygame.mouse.get_pos())
                    self._draw_gallery_if_open(pygame.mouse.get_pos())
                    pygame.display.flip()
                else:
                    self._draw_stage(audio_frame)
                    pygame.display.flip()
        finally:
            if self.in_settings_page and 0 <= self.selected_pet_idx < len(self.settings.pets):
                self.settings_page.clear_focus(self.settings.pets[self.selected_pet_idx])
            self._capture_stage_geometry()
            self._save_settings()
            self.jump_list.destroy()
            self.ipc.destroy()
            self.tray.destroy()
            self.desktop_pets.close_all()
            set_stage_window_visible(True)
            self.audio.close()
            pygame.quit()


def main() -> None:
    if "--smoke-test" in sys.argv:
        # Headless CI verification mode for frozen MusicPet.exe builds
        pygame.init()
        pygame.display.set_mode((320, 240), pygame.HIDDEN)
        set_language("fr")
        assert t("btn_settings") == "Réglages"
        chars = load_all_builtin_characters(get_assets_dir() / "sprites", target_size=64)
        assert len(chars) >= 30
        pygame.quit()
        print(f"MusicPet smoke-test OK ({len(chars)} mascots, frozen={is_frozen()})")
        return

    mutex_handle = _EARLY_MUTEX_HANDLE
    startup_action = _EARLY_CLI_ACTION
    if not mutex_handle:
        startup_action = parse_cli_action(sys.argv)
        mutex_handle, already_running = acquire_single_instance_mutex(APP_MUTEX_NAME)
        if already_running:
            send_action_to_running_instance(startup_action or "show_stage")
            release_single_instance_mutex(mutex_handle)
            return
        if startup_action == "quit":
            release_single_instance_mutex(mutex_handle)
            return
        set_process_app_user_model_id(APP_USER_MODEL_ID)
    configure_logging()
    logger.info("Starting MusicPet (frozen=%s, startup_action=%s)", is_frozen(), startup_action)
    try:
        app = MusicPetApp(startup_action=startup_action)
        app.run()
    finally:
        logger.info("Shutting down MusicPet")
        release_single_instance_mutex(mutex_handle)


if __name__ == "__main__":
    main()
