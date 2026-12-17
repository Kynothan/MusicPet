"""Windows desktop overlay helpers: always-on-top, colorkey transparency, click-through, opacity, and global hotkeys."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import sys
from typing import List, Tuple

import pygame

# Chroma key color (never used in sprite pixels)
TRANSPARENT_KEY: Tuple[int, int, int] = (255, 0, 255)

GWL_EXSTYLE = -20
WS_EX_TRANSPARENT = 0x00000020
WS_EX_LAYERED = 0x00080000
LWA_COLORKEY = 0x00000001
LWA_ALPHA = 0x00000002

HWND_TOPMOST = wintypes.HWND(-1)
HWND_NOTOPMOST = wintypes.HWND(-2)
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_SHOWWINDOW = 0x0040

VK_CONTROL = 0x11
VK_MENU = 0x12  # Alt
VK_C = 0x43
VK_T = 0x54

if sys.platform == "win32":
    _user32 = ctypes.WinDLL("user32", use_last_error=True)

    _user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    _user32.GetWindowLongW.restype = wintypes.LONG

    _user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.LONG]
    _user32.SetWindowLongW.restype = wintypes.LONG

    _user32.SetLayeredWindowAttributes.argtypes = [
        wintypes.HWND,
        wintypes.COLORREF,
        wintypes.BYTE,
        wintypes.DWORD,
    ]
    _user32.SetLayeredWindowAttributes.restype = wintypes.BOOL

    _user32.SetWindowPos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    _user32.SetWindowPos.restype = wintypes.BOOL

    _user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
    _user32.GetCursorPos.restype = wintypes.BOOL

    _user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    _user32.GetWindowRect.restype = wintypes.BOOL

    _user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
    _user32.GetAsyncKeyState.restype = ctypes.c_short

    _user32.GetSystemMetrics.argtypes = [ctypes.c_int]
    _user32.GetSystemMetrics.restype = ctypes.c_int

    _user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    _user32.ShowWindow.restype = wintypes.BOOL
else:
    _user32 = None


SW_HIDE = 0
SW_SHOW = 5


def set_stage_window_visible(visible: bool) -> None:
    """Hide or show the main Pygame Stage window cleanly when switching to/from Bureau overlays."""
    if _user32 is None:
        return
    try:
        hwnd = _get_hwnd()
        if hwnd:
            _user32.ShowWindow(wintypes.HWND(hwnd), SW_SHOW if visible else SW_HIDE)
    except Exception:
        pass


def _get_hwnd() -> int:
    info = pygame.display.get_wm_info()
    return int(info.get("window", 0))


def _rgb_to_colorref(color: Tuple[int, int, int]) -> int:
    r, g, b = color
    return r | (g << 8) | (b << 16)


def get_screen_size() -> Tuple[int, int]:
    if _user32 is None:
        return (1920, 1080)
    try:
        return (int(_user32.GetSystemMetrics(0)), int(_user32.GetSystemMetrics(1)))
    except Exception:
        return (1920, 1080)


def set_always_on_top(enabled: bool) -> bool:
    """Pin or unpin the window above all other normal Windows applications."""
    if _user32 is None:
        return False
    try:
        hwnd = _get_hwnd()
        if not hwnd:
            return False
        res = _user32.SetWindowPos(
            wintypes.HWND(hwnd),
            HWND_TOPMOST if enabled else HWND_NOTOPMOST,
            0,
            0,
            0,
            0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_SHOWWINDOW,
        )
        return bool(res)
    except Exception:
        return False


def set_click_through(enabled: bool) -> bool:
    """Enable or disable Win32 WS_EX_TRANSPARENT so clicks pass straight through the window."""
    if _user32 is None:
        return False
    try:
        hwnd = _get_hwnd()
        if not hwnd:
            return False
        h = wintypes.HWND(hwnd)
        ex_style = _user32.GetWindowLongW(h, GWL_EXSTYLE)
        if enabled:
            _user32.SetWindowLongW(h, GWL_EXSTYLE, ex_style | WS_EX_LAYERED | WS_EX_TRANSPARENT)
        else:
            _user32.SetWindowLongW(h, GWL_EXSTYLE, ex_style & ~WS_EX_TRANSPARENT)
        return True
    except Exception:
        return False


def set_transparent_overlay(
    enabled: bool,
    colorkey: Tuple[int, int, int] = TRANSPARENT_KEY,
    keep_topmost: bool = True,
    click_through: bool = False,
    opacity_pct: float = 100.0,
) -> bool:
    """Enable or disable Windows layered colorkey transparency + opacity + click-through + topmost."""
    if _user32 is None:
        return False
    try:
        hwnd = _get_hwnd()
        if not hwnd:
            return False

        h = wintypes.HWND(hwnd)
        ex_style = _user32.GetWindowLongW(h, GWL_EXSTYLE)
        if enabled:
            new_style = ex_style | WS_EX_LAYERED
            if click_through:
                new_style |= WS_EX_TRANSPARENT
            else:
                new_style &= ~WS_EX_TRANSPARENT
            _user32.SetWindowLongW(h, GWL_EXSTYLE, new_style)

            alpha_byte = max(15, min(255, int(round(255 * max(6.0, min(100.0, opacity_pct)) / 100.0))))
            flags = LWA_COLORKEY | LWA_ALPHA if alpha_byte < 255 else LWA_COLORKEY
            _user32.SetLayeredWindowAttributes(h, _rgb_to_colorref(colorkey), alpha_byte, flags)
            _user32.SetWindowPos(
                h,
                HWND_TOPMOST,
                0,
                0,
                0,
                0,
                SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW,
            )
        else:
            _user32.SetWindowLongW(h, GWL_EXSTYLE, ex_style & ~WS_EX_LAYERED & ~WS_EX_TRANSPARENT)
            _user32.SetWindowPos(
                h,
                HWND_TOPMOST if keep_topmost else HWND_NOTOPMOST,
                0,
                0,
                0,
                0,
                SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW,
            )
        return True
    except Exception:
        return False


def update_overlay_opacity(opacity_pct: float, colorkey: Tuple[int, int, int] = TRANSPARENT_KEY) -> None:
    """Live-update layered overlay opacity while in transparent Bureau mode."""
    if _user32 is None:
        return
    try:
        hwnd = _get_hwnd()
        if not hwnd:
            return
        alpha_byte = max(15, min(255, int(round(255 * max(6.0, min(100.0, opacity_pct)) / 100.0))))
        flags = LWA_COLORKEY | LWA_ALPHA if alpha_byte < 255 else LWA_COLORKEY
        _user32.SetLayeredWindowAttributes(wintypes.HWND(hwnd), _rgb_to_colorref(colorkey), alpha_byte, flags)
    except Exception:
        pass


class GlobalHotkeyPoller:
    """Polls Windows global hotkeys so user can toggle Click-Through or Bureau even when unfocused."""

    def __init__(self) -> None:
        self._prev_c = False
        self._prev_t = False

    def poll(self) -> List[str]:
        if _user32 is None:
            return []
        triggered: List[str] = []
        ctrl = bool(_user32.GetAsyncKeyState(VK_CONTROL) & 0x8000)
        alt = bool(_user32.GetAsyncKeyState(VK_MENU) & 0x8000)
        c_down = ctrl and alt and bool(_user32.GetAsyncKeyState(VK_C) & 0x8000)
        t_down = ctrl and alt and bool(_user32.GetAsyncKeyState(VK_T) & 0x8000)

        if c_down and not self._prev_c:
            triggered.append("toggle_click_through")
        if t_down and not self._prev_t:
            triggered.append("toggle_bureau")

        self._prev_c = c_down
        self._prev_t = t_down
        return triggered


def get_cursor_screen_pos() -> Tuple[int, int]:
    if _user32 is None:
        return (0, 0)
    pt = wintypes.POINT()
    _user32.GetCursorPos(ctypes.byref(pt))
    return (int(pt.x), int(pt.y))


def get_window_pos() -> Tuple[int, int]:
    if _user32 is None:
        return (100, 100)
    hwnd = _get_hwnd()
    rect = wintypes.RECT()
    _user32.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(rect))
    return (int(rect.left), int(rect.top))


def move_window(x: int, y: int) -> None:
    if _user32 is None:
        return
    hwnd = _get_hwnd()
    if hwnd:
        _user32.SetWindowPos(
            wintypes.HWND(hwnd),
            wintypes.HWND(0),
            int(x),
            int(y),
            0,
            0,
            SWP_NOSIZE | SWP_NOACTIVATE | SWP_NOZORDER,
        )
