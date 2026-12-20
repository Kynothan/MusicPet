"""Unit tests for build/check_changelog.py validation rules."""

from __future__ import annotations

from build.check_changelog import _requires_changelog, check_release, check_structure


def test_check_structure_valid_and_invalid() -> None:
    good = """# Changelog

## [Unreleased]

### Added
- Something new

## [1.0.13] - 2026-12-20

### Added
- Jump list support

[1.0.13]: https://github.com/Kynothan/MusicPet/releases/tag/v1.0.13
"""
    assert check_structure(good, "1.0.13") == []
    assert check_release(good, "v1.0.13", "1.0.13") == []

    # Missing version section fails
    errs = check_release(good, "1.0.14", "1.0.14")
    assert any("1.0.14" in e for e in errs)

    # Mismatched release version vs APP_VERSION fails
    errs2 = check_release(good, "1.0.14", "1.0.13")
    assert any("does not match" in e for e in errs2)

    # Empty section fails
    empty_sec = """# Changelog
## [Unreleased]
## [1.0.13] - 2026-12-20
[1.0.13]: https://example.com
"""
    errs3 = check_structure(empty_sec, "1.0.13")
    assert any("no bullet" in e for e in errs3)


def test_requires_changelog_rules() -> None:
    req, _ = _requires_changelog(["src/audio_engine.py"], ["refactor: clean fft"])
    assert req is True

    req, _ = _requires_changelog(["README.md"], ["feat(ui): add cool mode"])
    assert req is True

    req, _ = _requires_changelog(["README.md", ".github/workflows/ci.yml"], ["docs: update readme"])
    assert req is False
