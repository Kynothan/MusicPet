"""Validate that CHANGELOG.md is well-formed and kept up to date in CI / Releases.

Usage:
  # Structure + current APP_VERSION section check
  python build/check_changelog.py

  # PR / Push diff check (requires CHANGELOG.md update when app code or feat/fix commits change)
  python build/check_changelog.py --base <base_sha> --head <head_sha>

  # Release tag check (requires non-empty `## [X.Y.Z]` section matching APP_VERSION)
  python build/check_changelog.py --release-version 1.0.14
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import sys
from typing import List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG_PATH = ROOT / "CHANGELOG.md"
ZERO_SHA = "0" * 40

# Paths considered user-facing / runtime code that require a CHANGELOG.md entry
CODE_PATH_PREFIXES: Tuple[str, ...] = ("src/", "assets/")
CODE_EXACT_PATHS = {"main.py", "requirements.txt"}
CHANGELOG_COMMIT_TYPES = re.compile(r"^(feat|fix|perf)(\([^)]+\))?(!)?:|^[a-z]+(\([^)]+\))?!:", re.IGNORECASE)


def _read_app_version() -> str:
    sys.path.insert(0, str(ROOT))
    from src.version import APP_VERSION  # noqa: PLC0415

    return str(APP_VERSION).strip()


def _extract_section(text: str, heading: str) -> Optional[str]:
    """Return the body of `## [<heading>]...` up to the next `## [` heading or link section."""
    pattern = re.compile(rf"^## \[{re.escape(heading)}\][^\r\n]*$", re.MULTILINE)
    m = pattern.search(text)
    if not m:
        return None
    rest = text[m.end() :]
    next_sec = re.search(r"^(## \[|\[[^\]]+\]:\s+https?://)", rest, re.MULTILINE)
    return rest[: next_sec.start()] if next_sec else rest


def _has_bullet(section_body: str) -> bool:
    return bool(re.search(r"^\s*-\s+\S+", section_body, re.MULTILINE))


def _git(*args: str) -> str:
    res = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return res.stdout


def _resolve_range(base: Optional[str], head: str) -> Optional[Tuple[str, str]]:
    if not base or base == ZERO_SHA:
        # Fallback to parent commit when base SHA is empty / all-zeros (new branch push)
        try:
            parent = _git("rev-parse", f"{head}~1").strip()
            return (parent, head)
        except subprocess.CalledProcessError:
            return None
    try:
        _git("cat-file", "-e", f"{base}^{{commit}}")
        return (base, head)
    except subprocess.CalledProcessError:
        return None


def _requires_changelog(changed_files: List[str], commit_subjects: List[str]) -> Tuple[bool, str]:
    for path in changed_files:
        if path in CODE_EXACT_PATHS or any(path.startswith(p) for p in CODE_PATH_PREFIXES):
            return (True, f"code/asset file modified ({path})")
    for subj in commit_subjects:
        if CHANGELOG_COMMIT_TYPES.search(subj.strip()):
            return (True, f"feature/fix commit detected ({subj.strip()})")
    return (False, "")


def check_structure(text: str, app_version: str) -> List[str]:
    errors: List[str] = []
    if _extract_section(text, "Unreleased") is None:
        errors.append("CHANGELOG.md is missing the `## [Unreleased]` section.")
    ver_body = _extract_section(text, app_version)
    if ver_body is None:
        errors.append(f"CHANGELOG.md is missing a section for current APP_VERSION `## [{app_version}]`.")
    elif not _has_bullet(ver_body):
        errors.append(f"CHANGELOG.md section `## [{app_version}]` has no bullet entries.")
    return errors


def check_release(text: str, release_version: str, app_version: str) -> List[str]:
    ver = release_version.strip().lstrip("vV")
    errors = check_structure(text, app_version)
    if ver != app_version:
        errors.append(f"Release version ({ver}) does not match src/version.py APP_VERSION ({app_version}).")
    sec = _extract_section(text, ver)
    if sec is None:
        errors.append(f"CHANGELOG.md is missing release section `## [{ver}] - YYYY-MM-DD`.")
    elif not _has_bullet(sec):
        errors.append(f"CHANGELOG.md section `## [{ver}]` must contain at least one `- ...` entry.")
    if f"[{ver}]:" not in text:
        errors.append(f"CHANGELOG.md is missing bottom comparison link `[{ver}]: ...`.")
    return errors


def check_diff(text: str, base: Optional[str], head: str) -> List[str]:
    errors: List[str] = []
    rev_range = _resolve_range(base, head)
    if rev_range is None:
        return errors

    base_ref, head_ref = rev_range
    changed_files = [
        line.strip()
        for line in _git("diff", "--name-only", base_ref, head_ref).splitlines()
        if line.strip()
    ]
    commit_subjects = [
        line.strip()
        for line in _git("log", "--format=%s", f"{base_ref}..{head_ref}").splitlines()
        if line.strip()
    ]

    required, reason = _requires_changelog(changed_files, commit_subjects)
    if not required:
        print(f"Changelog diff check skipped (no feature/fix/runtime code changes in {base_ref[:7]}..{head_ref[:7]}).")
        return errors

    if "CHANGELOG.md" not in changed_files:
        errors.append(
            f"CHANGELOG.md must be updated ({reason}). Add an entry under `## [Unreleased]` (or the release section)."
        )
        return errors

    diff_text = _git("diff", "-U0", base_ref, head_ref, "--", "CHANGELOG.md")
    added_bullets = [
        line
        for line in diff_text.splitlines()
        if line.startswith("+") and not line.startswith("+++") and re.match(r"^\+\s*-\s+\S+", line)
    ]
    if not added_bullets:
        # Allow release commits that move existing [Unreleased] entries into `## [X.Y.Z]`
        added_release_heading = any(
            re.match(r"^\+## \[\d+\.\d+\.\d+\]", line) for line in diff_text.splitlines()
        )
        if not added_release_heading:
            errors.append(
                "CHANGELOG.md was touched, but no new `- ...` bullet entry (or version section heading) was added."
            )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify CHANGELOG.md is valid and up to date.")
    parser.add_argument("--base", default=None, help="Base git commit SHA for diff check.")
    parser.add_argument("--head", default="HEAD", help="Head git commit SHA for diff check.")
    parser.add_argument("--release-version", default=None, help="Require finalized section for this release version.")
    args = parser.parse_args()

    if not CHANGELOG_PATH.exists():
        print("ERROR: CHANGELOG.md not found at repository root.", file=sys.stderr)
        return 1

    text = CHANGELOG_PATH.read_text(encoding="utf-8")
    app_version = _read_app_version()

    if args.release_version:
        errors = check_release(text, args.release_version, app_version)
    else:
        errors = check_structure(text, app_version)
        if args.base is not None:
            errors.extend(check_diff(text, args.base, args.head))

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    label = f"release v{args.release_version.lstrip('vV')}" if args.release_version else f"v{app_version}"
    print(f"CHANGELOG.md check OK ({label}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
