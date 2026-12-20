"""Unit tests for rotating file logging configuration and debug flag detection."""

from __future__ import annotations

from pathlib import Path

from src.logging_setup import configure_logging, get_logger, is_debug_enabled


def test_is_debug_enabled_from_argv_and_env(monkeypatch) -> None:
    monkeypatch.delenv("MUSICPET_DEBUG", raising=False)
    assert is_debug_enabled(["main.py"]) is False
    assert is_debug_enabled(["main.py", "--debug"]) is True

    monkeypatch.setenv("MUSICPET_DEBUG", "1")
    assert is_debug_enabled(["main.py"]) is True


def test_configure_logging_writes_rotating_log_file_and_is_idempotent(tmp_path: Path) -> None:
    log_path = tmp_path / "logs" / "musicpet.log"
    root = configure_logging(debug=True, log_file=log_path, install_hooks=False)
    # Reconfiguring should replace handlers cleanly rather than duplicating them
    root2 = configure_logging(debug=True, log_file=log_path, install_hooks=False)
    assert root is root2
    assert len(root2.handlers) <= 2

    child = get_logger("test_component")
    child.debug("phase2 debug check message")
    child.warning("phase2 warning check message")
    for h in root2.handlers:
        h.flush()

    assert log_path.exists()
    content = log_path.read_text(encoding="utf-8")
    assert "phase2 debug check message" in content
    assert "phase2 warning check message" in content
    assert "musicpet.test_component" in content

    # Close handlers cleanly so Windows tmp_path cleanup succeeds
    for h in list(root2.handlers):
        root2.removeHandler(h)
        h.close()
