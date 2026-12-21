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

import os
import random
import sys
import time
import webbrowser
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from src.version import APP_KOFI_URL, APP_MUTEX_NAME, APP_URL, APP_USER_MODEL_ID, APP_VERSION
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
from src.obs_view import OBS_BG_OPTIONS, draw_obs_stage
from src.paths import get_assets_dir, get_settings_path, is_frozen
from src.pet_animator import PetAnimator
from src.process_loopback import WindowAudioTarget
from src.settings import AppSettings, PetConfig, clamp, make_default_pets
from src.settings_ui import SettingsPage
from src.sprite_loader import SpriteCharacter, load_all_builtin_characters, load_custom_sprite
from src.stage_view import draw_stage, layout_stage_buttons
from src.themes import is_valid_theme, next_theme_key, set_theme
from src.tray_icon import SystemTrayIcon
from src.ui import (
    Button,
    DeviceDropdown,
    MascotGallery,
    StageBackground,
)
from src.updater import AutoUpdater
from src.whats_new import WhatsNewModal, should_show_whats_new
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

        # Load persistent settings, then apply saved UI language & theme
        settings_existed = self.settings_path.exists()
        self.settings = AppSettings.load(self.settings_path)
        set_language(self.settings.language)
        set_theme(self.settings.theme)
        self.whats_new = WhatsNewModal()
        self._whats_new_prev_version: str = self.settings.last_seen_version
        self._pending_whats_new: bool = False
        if not settings_existed:
            self.settings.last_seen_version = APP_VERSION
        elif should_show_whats_new(APP_VERSION, self.settings.last_seen_version, settings_existed=True):
            self._pending_whats_new = True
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
        self.obs_bg_options = list(OBS_BG_OPTIONS)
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
        self._maybe_open_pending_whats_new()

    def _maybe_open_pending_whats_new(self) -> None:
        if not self._pending_whats_new or self.transparent_mode or self.obs_mode:
            return
        self._pending_whats_new = False
        opened = self.whats_new.open(
            current_version=APP_VERSION,
            last_seen_version=self._whats_new_prev_version,
            max_sections=4,
        )
        if not opened:
            self.settings.last_seen_version = APP_VERSION
            self._save_settings()

    def _open_whats_new_manual(self) -> None:
        self.dropdown.close()
        self.gallery.close()
        self.whats_new.open(current_version=APP_VERSION, last_seen_version="", max_sections=6)

    def _on_close_whats_new(self) -> None:
        if self.settings.last_seen_version != APP_VERSION:
            self.settings.last_seen_version = APP_VERSION
            self._save_settings()

    def _open_releases_page(self) -> None:
        url = f"{APP_URL}/releases"
        try:
            webbrowser.open(url)
        except Exception:
            logger.warning("Failed to open releases URL %s", url, exc_info=True)

    def _shell_menu_state(self) -> Dict[str, Any]:
        audio = getattr(self, "audio", None)
        return {
            "transparent_mode": self.transparent_mode,
            "click_through": self.settings.click_through,
            "obs_mode": self.obs_mode,
            "demo_mode": bool(audio and audio.demo_mode),
            "theme": self.settings.theme,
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
        layout_stage_buttons(self)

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

    def toggle_idle_walk(self) -> None:
        """Allow / forbid the little left-right stroll all pets do before falling asleep."""
        self.settings.idle_walk_enabled = not self.settings.idle_walk_enabled
        self._save_settings()
        self._notify(
            t("notif_idle_walk_on") if self.settings.idle_walk_enabled else t("notif_idle_walk_off"),
            1.8,
        )

    def toggle_bureau_shockwave(self) -> None:
        """Show / hide the beat shockwave ring under each pet in Desktop (Mode Bureau)."""
        self.settings.bureau_shockwave = not self.settings.bureau_shockwave
        self._save_settings()
        self._notify(
            t("notif_bureau_rings_on") if self.settings.bureau_shockwave else t("notif_bureau_rings_off"),
            1.8,
        )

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
            "on_toggle_idle_walk": self.toggle_idle_walk,
            "on_toggle_bureau_shockwave": self.toggle_bureau_shockwave,
            "on_update_action": self._trigger_update_action,
            "on_open_whats_new": self._open_whats_new_manual,
            "on_open_support": self._open_support_page,
            "on_select_pet": self._select_pet,
            "on_open_gallery": self.gallery.open,
            "on_open_source": lambda: self._open_source_picker(self.selected_pet_idx),
            "on_set_language": self._set_language,
            "on_set_theme": self._set_theme,
            "on_settings_changed": self._on_settings_changed,
        }

    def _select_pet(self, idx: int) -> None:
        self.selected_pet_idx = int(clamp(idx, 0, len(self.settings.pets) - 1))

    def _set_theme(self, theme_key: str) -> None:
        if not is_valid_theme(theme_key) or theme_key == self.settings.theme:
            return
        self.settings.theme = theme_key
        th = set_theme(theme_key)
        self.bg.resize(*self.stage_size)
        self._layout_stage_buttons()
        self._save_settings()
        self._notify(t("notif_theme_changed", theme=t(th.name_key)), 2.0)

    def _cycle_theme(self) -> None:
        self._set_theme(next_theme_key(self.settings.theme))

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
        elif action.startswith("set_theme:"):
            self._set_theme(action.split(":", 1)[1])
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
        elif key == pygame.K_m:
            self._cycle_theme()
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

    def _handle_modal_or_settings_event(self, event: pygame.event.Event) -> bool:
        """Route What's New modal, DROPFILE, Gallery modal, Audio Source modal, and Settings page events."""
        if self.whats_new.is_open:
            return self.whats_new.handle_event(
                event,
                on_close=self._on_close_whats_new,
                on_open_releases=self._open_releases_page,
            )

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
            return True

        if self.gallery.is_open:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_g):
                self.gallery.close()
            elif event.type == pygame.MOUSEWHEEL:
                self.gallery.handle_scroll(event.y)
            elif event.type == pygame.MOUSEMOTION:
                self.gallery.handle_mouse_motion(event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.gallery.handle_mouse_up()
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
            return True

        if self.dropdown.is_open:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_a):
                self.dropdown.close()
            elif event.type == pygame.MOUSEWHEEL:
                self.dropdown.handle_scroll(event.y)
            elif event.type == pygame.MOUSEMOTION:
                self.dropdown.handle_mouse_motion(event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dropdown.handle_mouse_up()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.dropdown.handle_click(
                    event.pos,
                    on_set_mode=self._set_audio_mode,
                    on_select_pet=self._select_pet,
                    on_select_source=self._on_dropdown_select_source,
                    on_refresh=self._refresh_all_audio_sources,
                )
            return True

        if self.in_settings_page and not self.transparent_mode:
            if (
                event.type == pygame.KEYDOWN
                and self.settings_page.focused_attr is None
                and not self.settings_page.info_open
                and not self.settings_page.theme_dropdown_open
                and event.key not in (pygame.K_ESCAPE, pygame.K_s)
                and self._handle_view_shortcut(event, allow_randomize=False)
            ):
                return True
            self.settings_page.handle_event(event, self.settings, self.selected_pet_idx, self._settings_callbacks())
            return True

        return False

    def _handle_stage_key_down(self, event: pygame.event.Event) -> None:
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

    def _handle_stage_left_click(self, pos: Tuple[int, int]) -> None:
        if self.obs_mode:
            for idx in range(len(self.pet_rects) - 1, -1, -1):
                if self.pet_rects[idx].collidepoint(pos):
                    self.selected_pet_idx = idx
                    self._dragging_pet_idx = idx
                    self._dragging_pet_moved = False
                    break
            return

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
            for idx, btn in enumerate(self.pet_tab_buttons):
                if btn.hit(pos):
                    self.selected_pet_idx = idx
                    cfg = self.settings.pets[idx]
                    self.animators[idx].trigger_pet_poke(cfg.color, allow_spin=cfg.allow_spin)
                    return
            for idx, br in enumerate(self.badge_rects):
                if br.collidepoint(pos):
                    self.selected_pet_idx = idx
                    cfg = self.settings.pets[idx]
                    self.animators[idx].trigger_pet_poke(cfg.color, allow_spin=cfg.allow_spin)
                    return
            for idx in range(len(self.pet_rects) - 1, -1, -1):
                if self.pet_rects[idx].collidepoint(pos):
                    self.selected_pet_idx = idx
                    self._dragging_pet_idx = idx
                    self._dragging_pet_moved = False
                    return

    def _handle_events(self) -> None:
        self._handle_tray_events()
        if not self.running:
            return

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

            if self._handle_modal_or_settings_event(event):
                continue

            if event.type == pygame.KEYDOWN:
                self._handle_stage_key_down(event)
                continue

            if self.obs_mode and event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                self.toggle_obs_mode()
                continue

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
                elif self._dragging_pet_idx is not None:
                    stage = self.screen.get_rect() if self.obs_mode else self._stage_area_rect()
                    cfg = self.settings.pets[self._dragging_pet_idx]
                    cfg.pos_x_rel = clamp((event.pos[0] - stage.left) / max(1, stage.width), 0.06, 0.94)
                    cfg.pos_y_rel = clamp((event.pos[1] - stage.top) / max(1, stage.height), 0.25, 0.95)
                    self._dragging_pet_moved = True
                continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_stage_left_click(event.pos)

    def _stage_update_visible(self) -> bool:
        return self.updater.state in ("available", "downloading", "verifying", "ready")

    def _draw_stage(self, audio: AudioFrame) -> None:
        draw_stage(self, audio)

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
        _, bg_col = self.obs_bg_options[self.obs_bg_index]
        self.pet_rects = draw_obs_stage(
            self.screen,
            self.stage_size,
            bg_col,
            self.settings,
            self.animators,
            audio,
            self.fonts,
            self.toast_text,
            self.toast_timer,
        )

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
                bureau_rings=self.settings.bureau_shockwave,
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
                self._maybe_open_pending_whats_new()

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
                    anim.update(
                        dt,
                        cfg,
                        sig,
                        sig.source_active,
                        bpm=audio_frame.bpm,
                        idle_walk=self.settings.idle_walk_enabled,
                    )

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
                    self.whats_new.draw(self.screen, self.fonts, pygame.mouse.get_pos())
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
