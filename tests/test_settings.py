"""Unit tests for AppSettings, PetConfig sanitization, legacy migration, and atomic JSON persistence."""

from __future__ import annotations

from pathlib import Path

from src.settings import (
    FRAME_RATE_OPTIONS,
    LEGACY_MASCOT_KEY_MAP,
    AppSettings,
    PetConfig,
    clamp,
    make_default_pets,
)


def test_clamp_bounds() -> None:
    assert clamp(-5.0, 0.0, 10.0) == 0.0
    assert clamp(5.0, 0.0, 10.0) == 5.0
    assert clamp(99.0, 0.0, 10.0) == 10.0


def test_pet_config_sanitize_clamps_and_migrates_legacy_keys() -> None:
    legacy_old, legacy_new = next(iter(LEGACY_MASCOT_KEY_MAP.items()))
    cfg = PetConfig(
        mascot_key=legacy_old,
        freq_min=-100.0,
        freq_max=5.0,
        sensitivity=999.0,
        threshold=2.0,
        attack_ms=0.0,
        release_ms=99999.0,
        squash_amount=150.0,
        horizontal_link=-10.0,
        spring_freq=50.0,
        spring_damping=0.0,
        dance_speed=10.0,
        peak_threshold=5.0,
        min_peak_gap_ms=1.0,
        image_size=4096,
        opacity=1.0,
        timing_offset_ms=9999.0,
        pos_x_rel=2.0,
        pos_y_rel=-1.0,
        source_kind="invalid_kind",
    )
    cfg.sanitize()

    assert cfg.mascot_key == legacy_new
    assert cfg.freq_min == 20.0
    assert cfg.freq_max >= cfg.freq_min + 10.0
    assert cfg.sensitivity == 10.0
    assert cfg.threshold == 0.95
    assert cfg.attack_ms == 1.0
    assert cfg.release_ms == 5000.0
    assert cfg.squash_amount == 60.0
    assert cfg.horizontal_link == 0.0
    assert cfg.spring_freq == 12.0
    assert cfg.spring_damping == 1.0
    assert cfg.dance_speed == 1.5
    assert cfg.peak_threshold == 1.0
    assert cfg.min_peak_gap_ms == 20.0
    assert cfg.image_size == 1024
    assert cfg.opacity == 6.0
    assert cfg.timing_offset_ms == 500.0
    assert 0.06 <= cfg.pos_x_rel <= 0.94
    assert 0.22 <= cfg.pos_y_rel <= 0.96
    assert cfg.source_kind == "global"


def test_make_default_pets_covers_1_to_6() -> None:
    for count in range(1, 7):
        pets = make_default_pets(count)
        assert len(pets) == count
        for p in pets:
            assert 20.0 <= p.freq_min < p.freq_max <= 20000.0


def test_app_settings_save_load_roundtrip_and_presets(tmp_path: Path) -> None:
    settings_file = tmp_path / "settings.json"
    s = AppSettings(num_pets=4, frame_rate=144, language="en", click_through=True, audio_mode="per_pet")
    s.set_num_pets(4, preserve_existing=False)
    s.pets[0].mascot_key = "floflo"
    s.pets[0].sensitivity = 2.5
    s.pets[1].source_kind = "window"
    s.pets[1].source_id = "Spotify.exe"
    preset = s.save_sprite_preset(0, {"floflo": "Floflo"})
    assert preset is not None
    assert preset.num_pets == 4

    s.save(settings_file)
    assert settings_file.exists()
    assert not settings_file.with_suffix(".json.tmp").exists()

    loaded = AppSettings.load(settings_file)
    assert loaded.num_pets == 4
    assert loaded.frame_rate == 144
    assert loaded.language == "en"
    assert loaded.click_through is True
    assert loaded.audio_mode == "per_pet"
    assert loaded.pets[0].mascot_key == "floflo"
    assert loaded.pets[0].sensitivity == 2.5
    assert loaded.pets[1].source_kind == "window"
    assert loaded.pets[1].source_id == "Spotify.exe"
    assert loaded.sprite_presets[0] is not None
    assert loaded.sprite_presets[0].num_pets == 4


def test_app_settings_load_corrupt_json_falls_back_to_defaults(tmp_path: Path) -> None:
    bad = tmp_path / "corrupt.json"
    bad.write_text("{not valid json!!!", encoding="utf-8")
    loaded = AppSettings.load(bad)
    assert loaded.num_pets == 3
    assert loaded.frame_rate in FRAME_RATE_OPTIONS


def test_app_settings_snaps_unsupported_frame_rate() -> None:
    s = AppSettings(frame_rate=75)
    s.sanitize()
    assert s.frame_rate in FRAME_RATE_OPTIONS


def test_app_settings_idle_walk_and_bureau_shockwave_roundtrip(tmp_path: Path) -> None:
    # Both behaviour toggles default to ON (legacy settings files keep the old behaviour)
    defaults = AppSettings()
    assert defaults.idle_walk_enabled is True
    assert defaults.bureau_shockwave is True

    settings_file = tmp_path / "settings.json"
    s = AppSettings(idle_walk_enabled=False, bureau_shockwave=False)
    s.save(settings_file)
    loaded = AppSettings.load(settings_file)
    assert loaded.idle_walk_enabled is False
    assert loaded.bureau_shockwave is False

    # Legacy settings.json without the new keys -> defaults to enabled, sanitize coerces to bool
    legacy = tmp_path / "legacy.json"
    legacy.write_text('{"num_pets": 2, "idle_walk_enabled": 0, "bureau_shockwave": null}', encoding="utf-8")
    loaded_legacy = AppSettings.load(legacy)
    assert loaded_legacy.idle_walk_enabled is False
    assert loaded_legacy.bureau_shockwave is False
    raw = tmp_path / "missing_keys.json"
    raw.write_text('{"num_pets": 2}', encoding="utf-8")
    loaded_missing = AppSettings.load(raw)
    assert loaded_missing.idle_walk_enabled is True
    assert loaded_missing.bureau_shockwave is True
