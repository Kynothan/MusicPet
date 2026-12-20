"""Frozen-safe resource and user data path resolution for MusicPet.

In development mode (`python main.py`), resources and `settings.json` live in the repo root.
In frozen `.exe` mode (PyInstaller), read-only assets come from `sys._MEIPASS`, while user
settings persist in `%APPDATA%\\MusicPet\\settings.json` so they survive updates cleanly.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from .version import APP_NAME


def is_frozen() -> bool:
    """Return True when running inside a PyInstaller frozen executable."""
    return bool(getattr(sys, "frozen", False))


def get_resource_dir() -> Path:
    """Return the root directory containing read-only bundled assets."""
    if is_frozen():
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass)
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def get_assets_dir() -> Path:
    """Return the path to the bundled `assets/` directory."""
    return get_resource_dir() / "assets"


def get_changelog_path() -> Path:
    """Return the path to the bundled `CHANGELOG.md` (repo root in dev, `_MEIPASS` when frozen)."""
    return get_resource_dir() / "CHANGELOG.md"


def get_user_data_dir() -> Path:
    """Return the writable directory for persistent user configuration."""
    if is_frozen():
        if sys.platform == "win32":
            base = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
        else:
            base = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
        data_dir = base / APP_NAME
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir
    return Path(__file__).resolve().parent.parent


def get_settings_path() -> Path:
    """Return the persistent path for `settings.json`."""
    return get_user_data_dir() / "settings.json"
