"""Shared pytest configuration for headless MusicPet tests (Linux & Windows CI)."""

from __future__ import annotations

import os

# Allow pygame surface / font tests to run cleanly on headless Linux runners without X11/Wayland
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
