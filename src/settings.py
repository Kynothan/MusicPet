"""Persistent settings models for MusicPet (multi-pet config, per-pet DSP & physics)."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .i18n import t as _tr
from .logging_setup import get_logger
from .themes import DEFAULT_THEME_KEY, is_valid_theme

logger = get_logger("settings")

FRAME_RATE_OPTIONS: Tuple[int, ...] = (30, 60, 90, 120, 144, 240)

PET_COLORS: Tuple[Tuple[int, int, int], ...] = (
    (255, 98, 190),  # Pink (Bass)
    (255, 216, 92),  # Gold (Mid)
    (104, 248, 174),  # Mint (High)
    (76, 238, 250),  # Cyan
    (176, 138, 255),  # Lavender
    (255, 148, 86),  # Coral/Orange
)

DEFAULT_MASCOT_ORDER: Tuple[str, ...] = (
    "slime_groove",
    "neko_beats",
    "robo_dj",
    "capy_vibe",
    "axolotl_pop",
    "cassette_retro",
)

# Default frequency splits for 1..6 pets: (label, freq_min, freq_max)
DEFAULT_BAND_PRESETS: Dict[int, List[Tuple[str, float, float]]] = {
    1: [("band_full", 20.0, 16000.0)],
    2: [("band_basses", 20.0, 220.0), ("band_mids_aigus", 220.0, 14000.0)],
    3: [("band_basses", 20.0, 165.0), ("band_mids", 165.0, 2000.0), ("band_aigus", 2000.0, 14000.0)],
    4: [
        ("band_sub", 20.0, 90.0),
        ("band_basses", 90.0, 260.0),
        ("band_mids", 260.0, 2200.0),
        ("band_aigus", 2200.0, 14000.0),
    ],
    5: [
        ("band_sub", 20.0, 80.0),
        ("band_basses", 80.0, 220.0),
        ("band_low_mid", 220.0, 900.0),
        ("band_hi_mid", 900.0, 3200.0),
        ("band_aigus", 3200.0, 14000.0),
    ],
    6: [
        ("band_sub", 20.0, 70.0),
        ("band_kick", 70.0, 180.0),
        ("band_low_mid", 180.0, 650.0),
        ("band_vocals", 650.0, 2200.0),
        ("band_presence", 2200.0, 6000.0),
        ("band_air", 6000.0, 16000.0),
    ],
}


def clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


LEGACY_MASCOT_KEY_MAP: Dict[str, str] = {
    "cat_boy": "cat_felix",
    "cat_girl": "cat_mimi",
    "duck_boy": "duck_loulou",
    "duck_girl": "duck_daisy",
    "bunny_boy": "bunny_lino",
    "bunny_girl": "bunny_lily",
}


@dataclass
class SpritePresetEntry:
    """Saved sprite choice for one pet inside a SpritePreset."""

    mascot_key: str = "neko_beats"
    custom_sprite_path: str = ""
    visible: bool = True


@dataclass
class SpritePreset:
    """Named saved full configuration (pet count, sprites, DSP/physics/layout settings)."""

    name: str = field(default_factory=lambda: _tr("preset_default_name"))
    sprites: List[SpritePresetEntry] = field(default_factory=list)
    num_pets: int = 0
    pets: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class PetConfig:
    """Full per-pet configuration matching all DSP, physics, visual, and layout settings."""

    name: str = field(default_factory=lambda: _tr("band_basses"))
    mascot_key: str = "neko_beats"
    custom_sprite_path: str = ""
    visible: bool = True
    color: Tuple[int, int, int] = (255, 98, 190)

    # Per-pet audio source (used when AppSettings.audio_mode == "per_pet")
    # source_kind: "global" | "window" | "device" | "demo"
    source_kind: str = "global"
    source_id: str = ""  # exe name (e.g. "discord.exe") or device name
    source_label: str = ""  # human-readable label shown in UI

    # Frequency band (Hz)
    freq_min: float = 20.0
    freq_max: float = 165.0

    # Audio & envelope settings
    sensitivity: float = 1.0  # 0.1 ~ 10.0x
    threshold: float = 0.08  # 0.0 ~ 0.95
    attack_ms: float = 26.0  # 1 ~ 2000 ms
    release_ms: float = 125.0  # 1 ~ 5000 ms
    peak_threshold: float = 0.15  # 0.0 ~ 1.0
    min_peak_gap_ms: float = 165.0  # 20 ~ 2000 ms
    timing_offset_ms: float = 0.0  # -500 ~ 500 ms

    # Spring & squash physics
    squash_amount: float = 38.0  # 0 ~ 60 %
    horizontal_link: float = 75.0  # 0 ~ 150 %
    spring_freq: float = 4.2  # 1 ~ 12 Hz
    spring_damping: float = 13.5  # 1 ~ 40
    dance_speed: float = 1.0  # 0.3 ~ 1.5x overall dance tempo & energy

    # Visual size, opacity & free drag positions (stage relative + independent Bureau screen coords)
    image_size: int = 152  # 64 ~ 1024 px
    opacity: float = 100.0  # 6 ~ 100 %
    flip_x: bool = False  # Horizontal mirror flip
    allow_spin: bool = True  # Allow 360-degree spin-jumps on big drops / pokes
    pos_x_rel: float = 0.5  # 0.05 ~ 0.95 (Stage mode)
    pos_y_rel: float = 0.84  # 0.25 ~ 0.96 (Stage mode)
    bureau_x: Optional[int] = None  # Independent desktop X coordinate (Mode Bureau)
    bureau_y: Optional[int] = None  # Independent desktop Y coordinate (Mode Bureau)

    def sanitize(self) -> None:
        if self.mascot_key in LEGACY_MASCOT_KEY_MAP:
            self.mascot_key = LEGACY_MASCOT_KEY_MAP[self.mascot_key]
        self.freq_min = clamp(float(self.freq_min), 20.0, 18000.0)
        self.freq_max = clamp(float(self.freq_max), max(30.0, self.freq_min + 10.0), 20000.0)
        self.sensitivity = clamp(float(self.sensitivity), 0.1, 10.0)
        self.threshold = clamp(float(self.threshold), 0.0, 0.95)
        self.attack_ms = clamp(float(self.attack_ms), 1.0, 2000.0)
        self.release_ms = clamp(float(self.release_ms), 1.0, 5000.0)
        self.squash_amount = clamp(float(self.squash_amount), 0.0, 60.0)
        self.horizontal_link = clamp(float(self.horizontal_link), 0.0, 150.0)
        self.spring_freq = clamp(float(self.spring_freq), 1.0, 12.0)
        self.spring_damping = clamp(float(self.spring_damping), 1.0, 40.0)
        self.dance_speed = clamp(float(self.dance_speed), 0.3, 1.5)
        self.peak_threshold = clamp(float(self.peak_threshold), 0.0, 1.0)
        self.min_peak_gap_ms = clamp(float(self.min_peak_gap_ms), 20.0, 2000.0)
        self.image_size = int(clamp(round(float(self.image_size)), 64, 1024))
        self.opacity = clamp(float(self.opacity), 6.0, 100.0)
        self.flip_x = bool(self.flip_x)
        self.allow_spin = bool(self.allow_spin)
        self.timing_offset_ms = clamp(float(self.timing_offset_ms), -500.0, 500.0)
        self.pos_x_rel = clamp(float(self.pos_x_rel), 0.06, 0.94)
        self.pos_y_rel = clamp(float(self.pos_y_rel), 0.22, 0.96)
        if self.source_kind not in ("global", "window", "device", "demo"):
            self.source_kind = "global"
        if self.bureau_x is not None:
            self.bureau_x = int(self.bureau_x)
        if self.bureau_y is not None:
            self.bureau_y = int(self.bureau_y)
        if isinstance(self.color, list):
            self.color = (int(self.color[0]), int(self.color[1]), int(self.color[2]))


def make_default_pets(count: int) -> List[PetConfig]:
    """Generate cleanly spaced default PetConfig entries for 1..6 pets."""
    count = int(clamp(count, 1, 6))
    presets = DEFAULT_BAND_PRESETS[count]
    pets: List[PetConfig] = []
    default_size = 184 if count == 1 else (164 if count == 2 else (152 if count == 3 else (132 if count == 4 else 116)))

    for i in range(count):
        lbl_key, fmin, fmax = presets[i]
        lbl = _tr(lbl_key)
        rel_x = (i + 0.5) / count
        # Tune balanced, musical spring & squash feel for low vs high bands
        t = i / max(1, count - 1)
        squash = 42.0 - t * 12.0
        s_freq = 3.8 + t * 1.0
        gap_ms = 185.0 - t * 30.0
        pets.append(
            PetConfig(
                name=lbl,
                mascot_key=DEFAULT_MASCOT_ORDER[i % len(DEFAULT_MASCOT_ORDER)],
                color=PET_COLORS[i % len(PET_COLORS)],
                freq_min=fmin,
                freq_max=fmax,
                sensitivity=1.0,
                threshold=0.08,
                attack_ms=round(28.0 - t * 4.0, 1),
                release_ms=round(135.0 - t * 20.0, 1),
                squash_amount=round(squash, 1),
                horizontal_link=75.0,
                spring_freq=round(s_freq, 2),
                spring_damping=13.5,
                dance_speed=1.0,
                peak_threshold=0.15,
                min_peak_gap_ms=round(gap_ms, 1),
                image_size=default_size,
                opacity=100.0,
                timing_offset_ms=0.0,
                pos_x_rel=round(rel_x, 3),
                pos_y_rel=0.84,
            )
        )
    return pets


@dataclass
class AppSettings:
    """Global application settings plus per-pet configs."""

    num_pets: int = 3
    frame_rate: int = 60
    language: str = "fr"
    theme: str = DEFAULT_THEME_KEY
    always_on_top: bool = True
    click_through: bool = False
    show_visualizer: bool = True
    idle_walk_enabled: bool = True  # Little left/right stroll before falling asleep (all pets)
    bureau_shockwave: bool = True  # Beat shockwave ring under pets in Desktop (Mode Bureau)
    obs_visible_bureau: bool = True
    start_in_bureau: bool = False
    auto_check_updates: bool = True
    last_seen_version: str = ""  # Last APP_VERSION acknowledged in the What's New modal
    audio_mode: str = "global"  # "global" (1 shared source) | "per_pet" (source per pet)
    global_device_name: str = ""  # Saved WASAPI device name for Global mode
    stage_width: int = 820
    stage_height: int = 668
    stage_x: Optional[int] = None
    stage_y: Optional[int] = None
    selected_pet_idx: int = 0
    saved_custom_sprites: List[str] = field(default_factory=list)
    sprite_presets: List[Optional[SpritePreset]] = field(default_factory=lambda: [None, None, None, None])
    pets: List[PetConfig] = field(default_factory=lambda: make_default_pets(3))

    def sanitize(self) -> None:
        self.num_pets = int(clamp(self.num_pets, 1, 6))
        if self.language not in ("fr", "en"):
            self.language = "fr"
        if not is_valid_theme(self.theme):
            self.theme = DEFAULT_THEME_KEY
        if self.audio_mode not in ("global", "per_pet"):
            self.audio_mode = "global"
        self.show_visualizer = bool(self.show_visualizer)
        self.idle_walk_enabled = bool(self.idle_walk_enabled)
        self.bureau_shockwave = bool(self.bureau_shockwave)
        self.start_in_bureau = bool(self.start_in_bureau)
        self.auto_check_updates = bool(self.auto_check_updates)
        self.last_seen_version = str(self.last_seen_version or "").strip()
        self.global_device_name = str(self.global_device_name or "")
        self.stage_width = int(clamp(int(self.stage_width), 680, 3840))
        self.stage_height = int(clamp(int(self.stage_height), 620, 2160))
        if self.stage_x is not None:
            self.stage_x = int(self.stage_x)
        if self.stage_y is not None:
            self.stage_y = int(self.stage_y)
        if self.frame_rate not in FRAME_RATE_OPTIONS:
            # Snap to nearest supported frame rate
            self.frame_rate = min(FRAME_RATE_OPTIONS, key=lambda r: abs(r - int(self.frame_rate)))
        if not self.pets:
            self.pets = make_default_pets(self.num_pets)
        if len(self.pets) != self.num_pets:
            self.set_num_pets(self.num_pets, preserve_existing=True)
        for p in self.pets:
            p.sanitize()
        self.selected_pet_idx = int(clamp(self.selected_pet_idx, 0, max(0, len(self.pets) - 1)))
        # Keep only valid unique custom sprite paths
        dedup_custom: List[str] = []
        for sp in self.saved_custom_sprites:
            if isinstance(sp, str) and sp and sp not in dedup_custom and Path(sp).exists():
                dedup_custom.append(sp)
        self.saved_custom_sprites = dedup_custom[:12]
        # Ensure exactly 4 preset slots
        while len(self.sprite_presets) < 4:
            self.sprite_presets.append(None)
        self.sprite_presets = self.sprite_presets[:4]
        for pr in self.sprite_presets:
            if pr is not None:
                for ent in pr.sprites:
                    if ent.mascot_key in LEGACY_MASCOT_KEY_MAP:
                        ent.mascot_key = LEGACY_MASCOT_KEY_MAP[ent.mascot_key]

    def remember_custom_sprite(self, path_str: str) -> None:
        if not path_str:
            return
        if path_str in self.saved_custom_sprites:
            self.saved_custom_sprites.remove(path_str)
        self.saved_custom_sprites.insert(0, path_str)
        self.saved_custom_sprites = self.saved_custom_sprites[:12]

    def remove_custom_sprite(self, path_str: str) -> None:
        self.saved_custom_sprites = [p for p in self.saved_custom_sprites if p != path_str]

    def save_sprite_preset(self, slot_idx: int, label_lookup: Dict[str, str]) -> Optional[SpritePreset]:
        if not (0 <= slot_idx < 4):
            return None
        entries: List[SpritePresetEntry] = []
        pet_dicts: List[Dict[str, Any]] = []
        names: List[str] = []
        for pc in self.pets:
            pc.sanitize()
            entries.append(
                SpritePresetEntry(
                    mascot_key=pc.mascot_key,
                    custom_sprite_path=pc.custom_sprite_path,
                    visible=pc.visible,
                )
            )
            pet_dicts.append(asdict(pc))
            if not pc.visible:
                continue
            if pc.custom_sprite_path:
                names.append(Path(pc.custom_sprite_path).stem[:10])
            else:
                names.append(label_lookup.get(pc.mascot_key, pc.mascot_key)[:10])
        preset_name = " + ".join(names[:3]) if names else _tr("slot_name", n=slot_idx + 1)
        preset = SpritePreset(
            name=preset_name,
            sprites=entries,
            num_pets=len(self.pets),
            pets=pet_dicts,
        )
        self.sprite_presets[slot_idx] = preset
        return preset

    def set_num_pets(self, count: int, preserve_existing: bool = True) -> None:
        count = int(clamp(count, 1, 6))
        old_count = len(self.pets)
        self.num_pets = count
        defaults = make_default_pets(count)
        if not preserve_existing:
            self.pets = defaults
            return

        new_list: List[PetConfig] = []
        for i in range(count):
            if i < len(self.pets):
                p = self.pets[i]
                # Only re-center evenly along x when pet count actually changed!
                if count != old_count:
                    p.pos_x_rel = round((i + 0.5) / count, 3)
                new_list.append(p)
            else:
                new_list.append(defaults[i])
        self.pets = new_list

    def save(self, path: Path) -> None:
        try:
            self.sanitize()
            data = asdict(self)
            payload = json.dumps(data, indent=2, ensure_ascii=False)
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = path.with_suffix(".json.tmp")
            tmp_path.write_text(payload, encoding="utf-8")
            os.replace(tmp_path, path)
        except Exception:
            logger.warning("Failed to save settings to %s", path, exc_info=True)

    @classmethod
    def load(cls, path: Path) -> AppSettings:
        if not path.exists():
            return cls()
        try:
            raw: Dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
            raw_pets = raw.get("pets", [])
            pets: List[PetConfig] = []
            for rp in raw_pets:
                if isinstance(rp, dict):
                    valid_fields = {k: v for k, v in rp.items() if k in PetConfig.__dataclass_fields__}
                    pc = PetConfig(**valid_fields)
                    pc.sanitize()
                    pets.append(pc)
            raw_presets = raw.get("sprite_presets", [None, None, None, None])
            presets: List[Optional[SpritePreset]] = []
            for rp in raw_presets[:4]:
                if isinstance(rp, dict):
                    ents = [
                        SpritePresetEntry(
                            mascot_key=str(e.get("mascot_key", "neko_beats")),
                            custom_sprite_path=str(e.get("custom_sprite_path", "")),
                            visible=bool(e.get("visible", True)),
                        )
                        for e in rp.get("sprites", [])
                        if isinstance(e, dict)
                    ]
                    saved_pet_dicts = [dict(p) for p in rp.get("pets", []) if isinstance(p, dict)]
                    saved_num = int(rp.get("num_pets", len(saved_pet_dicts) or len(ents)))
                    presets.append(
                        SpritePreset(
                            name=str(rp.get("name", _tr("preset_default_name"))),
                            sprites=ents,
                            num_pets=saved_num,
                            pets=saved_pet_dicts,
                        )
                    )
                else:
                    presets.append(None)

            settings = cls(
                num_pets=int(raw.get("num_pets", len(pets) or 3)),
                frame_rate=int(raw.get("frame_rate", 60)),
                language=str(raw.get("language", "fr")),
                theme=str(raw.get("theme", DEFAULT_THEME_KEY)),
                always_on_top=bool(raw.get("always_on_top", True)),
                click_through=bool(raw.get("click_through", False)),
                show_visualizer=bool(raw.get("show_visualizer", True)),
                idle_walk_enabled=bool(raw.get("idle_walk_enabled", True)),
                bureau_shockwave=bool(raw.get("bureau_shockwave", True)),
                obs_visible_bureau=bool(raw.get("obs_visible_bureau", True)),
                start_in_bureau=bool(raw.get("start_in_bureau", False)),
                auto_check_updates=bool(raw.get("auto_check_updates", True)),
                last_seen_version=str(raw.get("last_seen_version", "")),
                audio_mode=str(raw.get("audio_mode", "global")),
                global_device_name=str(raw.get("global_device_name", "")),
                stage_width=int(raw.get("stage_width", 820)),
                stage_height=int(raw.get("stage_height", 668)),
                stage_x=raw.get("stage_x"),
                stage_y=raw.get("stage_y"),
                selected_pet_idx=int(raw.get("selected_pet_idx", 0)),
                saved_custom_sprites=[str(x) for x in raw.get("saved_custom_sprites", []) if isinstance(x, str)],
                sprite_presets=presets,
                pets=pets if pets else make_default_pets(3),
            )
            settings.sanitize()
            return settings
        except Exception:
            logger.warning("Failed to load settings from %s; falling back to defaults", path, exc_info=True)
            return cls()
