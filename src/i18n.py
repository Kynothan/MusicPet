"""Lightweight JSON-based internationalization (one text file per language).

Registers:
  assets/i18n/fr.json  (French)
  assets/i18n/en.json  (English)

Usage:
  from .i18n import t, set_language
  label = t("btn_settings")
  msg = t("notif_pet_resize", n=2, name="Basses", size=180)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Tuple

from .paths import get_assets_dir

SUPPORTED_LANGUAGES: Tuple[str, ...] = ("fr", "en")
DEFAULT_LANGUAGE = "fr"

_I18N_DIR = get_assets_dir() / "i18n"
_CACHE: Dict[str, Dict[str, str]] = {}
_CURRENT: str = DEFAULT_LANGUAGE


def _load_table(lang: str) -> Dict[str, str]:
    if lang in _CACHE:
        return _CACHE[lang]
    path = _I18N_DIR / f"{lang}.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        table = {str(k): str(v) for k, v in data.items()} if isinstance(data, dict) else {}
    except Exception:
        table = {}
    _CACHE[lang] = table
    return table


def get_language() -> str:
    return _CURRENT


def set_language(lang: str) -> None:
    global _CURRENT
    _CURRENT = lang if lang in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE
    _load_table(_CURRENT)


def t(key: str, **kwargs: Any) -> str:
    """Translate key in the active language (falls back to French, then the key)."""
    table = _load_table(_CURRENT)
    text = table.get(key)
    if text is None:
        text = _load_table(DEFAULT_LANGUAGE).get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text
