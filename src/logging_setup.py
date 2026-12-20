"""Structured rotating file & debug console logging for MusicPet.

In frozen `.exe` mode (`console=False`), uncaught errors and Win32/COM/WASAPI warnings
are persisted to `%LOCALAPPDATA%\\MusicPet\\logs\\musicpet.log` (2 MB × 3 backups) so
field issues can be diagnosed cleanly without a console window.
"""

from __future__ import annotations

import logging
import os
import sys
import threading
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from .paths import is_frozen
from .version import APP_NAME

ROOT_LOGGER_NAME = "musicpet"
DEFAULT_MAX_BYTES = 2 * 1024 * 1024  # 2 MB per log file
DEFAULT_BACKUP_COUNT = 3
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_CONFIGURED = False


def get_log_dir() -> Path:
    """Return the writable directory for MusicPet rotating log files."""
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
    else:
        base = Path(os.environ.get("XDG_STATE_HOME") or (Path.home() / ".local" / "state"))
    return base / APP_NAME / "logs"


def get_log_file_path() -> Path:
    """Return the default rotating log file path."""
    return get_log_dir() / "musicpet.log"


def is_debug_enabled(argv: Optional[list[str]] = None) -> bool:
    """Return True when `--debug` is passed or `MUSICPET_DEBUG` is truthy."""
    args = argv if argv is not None else sys.argv
    if "--debug" in args:
        return True
    env_val = os.environ.get("MUSICPET_DEBUG", "").strip().lower()
    return env_val in ("1", "true", "yes", "on")


def get_logger(name: str = "") -> logging.Logger:
    """Return a child logger under the `musicpet` namespace."""
    if not name or name == ROOT_LOGGER_NAME:
        return logging.getLogger(ROOT_LOGGER_NAME)
    if name.startswith(f"{ROOT_LOGGER_NAME}."):
        return logging.getLogger(name)
    return logging.getLogger(f"{ROOT_LOGGER_NAME}.{name}")


def _install_exception_hooks(logger: logging.Logger) -> None:
    prev_sys_hook = sys.excepthook

    def _sys_excepthook(exc_type, exc_value, exc_tb) -> None:
        if issubclass(exc_type, KeyboardInterrupt):
            prev_sys_hook(exc_type, exc_value, exc_tb)
            return
        logger.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_tb))
        prev_sys_hook(exc_type, exc_value, exc_tb)

    sys.excepthook = _sys_excepthook

    prev_thread_hook = threading.excepthook

    def _thread_excepthook(args: threading.ExceptHookArgs) -> None:
        if args.exc_type is not None and issubclass(args.exc_type, SystemExit):
            return
        tname = args.thread.name if args.thread is not None else "unknown"
        if args.exc_type is not None and args.exc_value is not None:
            logger.error(
                "Uncaught exception in thread %s",
                tname,
                exc_info=(args.exc_type, args.exc_value, args.exc_traceback),
            )
        prev_thread_hook(args)

    threading.excepthook = _thread_excepthook


def configure_logging(
    debug: Optional[bool] = None,
    log_file: Optional[Path] = None,
    install_hooks: bool = True,
) -> logging.Logger:
    """Configure rotating file logging (and stderr in dev/debug mode). Idempotent."""
    global _CONFIGURED
    debug_on = is_debug_enabled() if debug is None else bool(debug)
    logger = logging.getLogger(ROOT_LOGGER_NAME)
    logger.setLevel(logging.DEBUG if debug_on else logging.INFO)
    logger.propagate = False

    # Close & clear existing handlers when reconfiguring explicitly (e.g. tests)
    for h in list(logger.handlers):
        logger.removeHandler(h)
        try:
            h.close()
        except OSError:
            pass

    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    target_file = log_file if log_file is not None else get_log_file_path()
    try:
        target_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(
            target_file,
            maxBytes=DEFAULT_MAX_BYTES,
            backupCount=DEFAULT_BACKUP_COUNT,
            encoding="utf-8",
        )
        file_handler.setLevel(logging.DEBUG if debug_on else logging.INFO)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except OSError:
        # Never fail app startup if the log directory is read-only or unavailable
        pass

    if debug_on or not is_frozen():
        stream_handler = logging.StreamHandler(sys.stderr)
        stream_handler.setLevel(logging.DEBUG if debug_on else logging.WARNING)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    if install_hooks and not _CONFIGURED:
        _install_exception_hooks(logger)

    _CONFIGURED = True
    return logger
