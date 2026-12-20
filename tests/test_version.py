"""Unit tests for semantic version parsing and comparison helpers."""

from __future__ import annotations

import pytest

from src.version import APP_MUTEX_NAME, APP_NAME, APP_USER_MODEL_ID, APP_VERSION, is_newer_version, parse_version


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("1.0.13", (1, 0, 13)),
        ("v1.2.3", (1, 2, 3)),
        ("V2.10.0-beta.1", (2, 10, 0)),
        ("1.2+build42", (1, 2, 0)),
        ("1.2.3.4", (1, 2, 3, 4)),
        ("", (0, 0, 0)),
        ("invalid", (0, 0, 0)),
    ],
)
def test_parse_version(raw: str, expected: tuple[int, ...]) -> None:
    assert parse_version(raw) == expected


@pytest.mark.parametrize(
    ("latest", "current", "expected"),
    [
        ("1.0.14", "1.0.13", True),
        ("v1.1.0", "1.0.13", True),
        ("2.0.0", "1.99.99", True),
        ("1.0.13", "1.0.13", False),
        ("1.0.12", "1.0.13", False),
        ("1.0.13.1", "1.0.13", True),
        ("1.0.13", "1.0.13.1", False),
    ],
)
def test_is_newer_version(latest: str, current: str, expected: bool) -> None:
    assert is_newer_version(latest, current) is expected


def test_app_metadata_invariants() -> None:
    assert APP_NAME == "MusicPet"
    assert APP_USER_MODEL_ID == "Kynothan.MusicPet"
    assert APP_MUTEX_NAME == "MusicPet_SingleInstance_Mutex"
    assert len(parse_version(APP_VERSION)) >= 3
