"""Unit tests for i18n JSON parity (keys, placeholders, non-empty values) and translator behavior."""

from __future__ import annotations

import json
import re
from pathlib import Path

from src.i18n import get_language, set_language, t

I18N_DIR = Path(__file__).resolve().parent.parent / "assets" / "i18n"
PLACEHOLDER_RE = re.compile(r"\{([a-zA-Z_][a-zA-Z0-9_]*)(?:[^}]*)\}")


def _load(lang: str) -> dict[str, str]:
    return json.loads((I18N_DIR / f"{lang}.json").read_text(encoding="utf-8"))


def test_fr_en_key_and_placeholder_parity() -> None:
    fr = _load("fr")
    en = _load("en")

    assert set(fr.keys()) == set(en.keys()), f"Missing in EN: {set(fr) - set(en)} | Missing in FR: {set(en) - set(fr)}"

    placeholder_mismatches = []
    empty_values = []
    for key in sorted(fr):
        if not isinstance(fr[key], str) or not fr[key].strip():
            empty_values.append(f"fr:{key}")
        if not isinstance(en[key], str) or not en[key].strip():
            empty_values.append(f"en:{key}")
        p_fr = set(PLACEHOLDER_RE.findall(fr[key]))
        p_en = set(PLACEHOLDER_RE.findall(en[key]))
        if p_fr != p_en:
            placeholder_mismatches.append((key, p_fr, p_en))

    assert not empty_values, f"Empty translation entries: {empty_values}"
    assert not placeholder_mismatches, f"Placeholder mismatches: {placeholder_mismatches}"


def test_set_language_and_translation_formatting() -> None:
    prev = get_language()
    try:
        set_language("fr")
        assert get_language() == "fr"
        assert t("btn_settings") == "Réglages"

        set_language("en")
        assert get_language() == "en"
        assert t("btn_settings") == "Settings"
        assert "1.0.99" in t("tray_update_avail", ver="1.0.99")

        # Unknown language falls back to default ("fr")
        set_language("zz")
        assert get_language() == "fr"

        # Unknown key returns the key itself
        assert t("__nonexistent_key_test__") == "__nonexistent_key_test__"
    finally:
        set_language(prev)
