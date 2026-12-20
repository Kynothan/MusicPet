"""Application version metadata and semantic version comparison helpers."""

from __future__ import annotations

import re
from typing import Tuple

APP_NAME = "MusicPet"
APP_VERSION = "1.0.14"
GITHUB_REPO = "Kynothan/MusicPet"
APP_MUTEX_NAME = "MusicPet_SingleInstance_Mutex"
APP_USER_MODEL_ID = "Kynothan.MusicPet"
APP_PUBLISHER = "Kynothan"
APP_URL = f"https://github.com/{GITHUB_REPO}"
APP_KOFI_URL = "https://ko-fi.com/kynothan"


def parse_version(version_str: str) -> Tuple[int, ...]:
    """Parse a version string like 'v1.2.3' or '1.2.3-beta' into a comparable integer tuple."""
    if not version_str:
        return (0, 0, 0)
    cleaned = version_str.strip().lstrip("vV")
    core = cleaned.split("-", 1)[0].split("+", 1)[0]
    nums = [int(part) for part in re.findall(r"\d+", core)]
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums[:4])


def is_newer_version(latest: str, current: str = APP_VERSION) -> bool:
    """Return True if `latest` is strictly newer than `current`."""
    lat_t = parse_version(latest)
    cur_t = parse_version(current)
    max_len = max(len(lat_t), len(cur_t))
    lat_padded = lat_t + (0,) * (max_len - len(lat_t))
    cur_padded = cur_t + (0,) * (max_len - len(cur_t))
    return lat_padded > cur_padded
