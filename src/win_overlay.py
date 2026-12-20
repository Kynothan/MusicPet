"""Windows desktop overlay helpers: always-on-top, colorkey transparency, click-through, opacity, and global hotkeys."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import sys
from typing import List, Optional, Tuple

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

    _user32.IsIconic.argtypes = [wintypes.HWND]
    _user32.IsIconic.restype = wintypes.BOOL

    _user32.IsWindowVisible.argtypes = [wintypes.HWND]
    _user32.IsWindowVisible.restype = wintypes.BOOL
else:
    _user32 = None


SW_HIDE = 0
SW_SHOWNORMAL = 1
SW_SHOW = 5
SW_RESTORE = 9


class _MONITORINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("rcMonitor", wintypes.RECT),
        ("rcWork", wintypes.RECT),
        ("dwFlags", wintypes.DWORD),
    ]


_MONITORENUMPROC = ctypes.WINFUNCTYPE(
    wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM
)

if _user32 is not None:
    _user32.EnumDisplayMonitors.argtypes = [wintypes.HDC, ctypes.c_void_p, _MONITORENUMPROC, wintypes.LPARAM]
    _user32.EnumDisplayMonitors.restype = wintypes.BOOL
    _user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(_MONITORINFO)]
    _user32.GetMonitorInfoW.restype = wintypes.BOOL
    _user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    _user32.SetForegroundWindow.restype = wintypes.BOOL
    _user32.IsIconic.argtypes = [wintypes.HWND]
    _user32.IsIconic.restype = wintypes.BOOL


def get_monitors_info() -> List[Tuple[Tuple[int, int, int, int], Tuple[int, int, int, int]]]:
    """Return [(rcMonitor, rcWork), ...] as (left, top, right, bottom) tuples for all connected monitors."""
    if _user32 is None:
        return [((0, 0, 1920, 1080), (0, 0, 1920, 1040))]

    monitors: List[Tuple[Tuple[int, int, int, int], Tuple[int, int, int, int]]] = []
    primary_idx = 0

    def _cb(hmon, _hdc, _lprect, _lparam) -> bool:
        nonlocal primary_idx
        mi = _MONITORINFO()
        mi.cbSize = ctypes.sizeof(_MONITORINFO)
        if _user32.GetMonitorInfoW(hmon, ctypes.byref(mi)):
            mon = (int(mi.rcMonitor.left), int(mi.rcMonitor.top), int(mi.rcMonitor.right), int(mi.rcMonitor.bottom))
            work = (int(mi.rcWork.left), int(mi.rcWork.top), int(mi.rcWork.right), int(mi.rcWork.bottom))
            if mi.dwFlags & 1:  # MONITORINFOF_PRIMARY
                primary_idx = len(monitors)
            monitors.append((mon, work))
        return True

    try:
        cb_ref = _MONITORENUMPROC(_cb)
        _user32.EnumDisplayMonitors(None, None, cb_ref, 0)
    except Exception:
        pass

    if not monitors:
        w, h = get_screen_size()
        return [((0, 0, w, h), (0, 0, w, max(100, h - 40)))]

    # Place primary monitor first for predictable fallback clamping
    if 0 < primary_idx < len(monitors):
        monitors.insert(0, monitors.pop(primary_idx))
    return monitors


def clamp_rect_to_monitors(x: int, y: int, w: int, h: int, margin: int = 36) -> Tuple[int, int]:
    """Ensure a window or desktop pet is reachable on at least one connected monitor."""
    monitors = get_monitors_info()
    cx = x + w // 2
    cy = y + h // 2
    for mon, _work in monitors:
        ml, mt, mr, mb = mon
        # Visible if the center (or a solid portion of the rect) lies inside this monitor
        if (ml - margin) <= cx <= (mr + margin) and (mt - margin) <= cy <= (mb + margin):
            return (int(x), int(y))

    # Off-screen (e.g. secondary monitor disconnected): clamp cleanly into primary monitor work area
    _, (wl, wt, wr, wb) = monitors[0]
    nx = max(wl, min(int(x), max(wl, wr - w)))
    ny = max(wt, min(int(y), max(wt, wb - h)))
    return (int(nx), int(ny))


def snap_pet_to_monitor_edges(
    x: int,
    y: int,
    w: int,
    h: int,
    image_size: int,
    ground_pad: int = 26,
    threshold: int = 16,
) -> Tuple[int, int]:
    """Magnetically snap a dragged desktop pet's visual body to monitor work-area edges & taskbar."""
    monitors = get_monitors_info()
    cx = x + w // 2
    feet_y = y + h - ground_pad

    # Pick the monitor containing the pet's center (fallback: primary)
    chosen_work = monitors[0][1]
    for mon, work in monitors:
        ml, mt, mr, mb = mon
        if ml <= cx <= mr and mt <= (y + h // 2) <= mb:
            chosen_work = work
            break

    wl, wt, wr, wb = chosen_work
    half_body = max(28, int(image_size * 0.58))
    body_h = max(44, int(image_size * 1.25))

    nx, ny = int(x), int(y)

    # Bottom edge (taskbar top): snap pet's feet cleanly onto work_bottom
    if abs(feet_y - wb) <= threshold:
        ny = wb - (h - ground_pad)
    # Top edge: snap pet's head to work_top
    elif abs((feet_y - body_h) - wt) <= threshold:
        ny = wt - (h - ground_pad - body_h)

    # Left & Right edges: snap visual sprite bounds to monitor edges
    vis_left = cx - half_body
    vis_right = cx + half_body
    if abs(vis_left - wl) <= threshold:
        nx = wl + half_body - w // 2
    elif abs(vis_right - wr) <= threshold:
        nx = wr - half_body - w // 2

    return (int(nx), int(ny))


def bring_stage_to_front() -> None:
    """Show, restore if minimized, and bring the main Pygame Stage window to the front."""
    if _user32 is None:
        return
    try:
        hwnd = _get_hwnd()
        if not hwnd:
            return
        h = wintypes.HWND(hwnd)
        if _user32.IsIconic(h):
            _user32.ShowWindow(h, SW_RESTORE)
        else:
            _user32.ShowWindow(h, SW_SHOW)
        _user32.SetForegroundWindow(h)
    except Exception:
        pass


def set_stage_window_visible(visible: bool) -> None:
    """Hide or show the main Pygame Stage window cleanly when switching to/from Bureau overlays."""
    if _user32 is None:
        return
    try:
        hwnd = _get_hwnd()
        if hwnd:
            h = wintypes.HWND(hwnd)
            if visible and _user32.IsIconic(h):
                # A minimized window stays iconic with SW_SHOW alone — restore it to get it back on screen
                _user32.ShowWindow(h, SW_RESTORE)
            else:
                _user32.ShowWindow(h, SW_SHOW if visible else SW_HIDE)
    except Exception:
        pass


def is_stage_window_shown() -> bool:
    """Return True when the Stage window exists, is visible and not minimized."""
    if _user32 is None:
        return False
    try:
        hwnd = _get_hwnd()
        if not hwnd:
            return False
        h = wintypes.HWND(hwnd)
        return bool(_user32.IsWindowVisible(h)) and not bool(_user32.IsIconic(h))
    except Exception:
        return False


def force_show_stage_window() -> None:
    """Force the Stage window back on screen (fallback when a plain show did not bring it back)."""
    if _user32 is None:
        return
    try:
        hwnd = _get_hwnd()
        if not hwnd:
            return
        h = wintypes.HWND(hwnd)
        _user32.ShowWindow(h, SW_SHOWNORMAL)
        _user32.ShowWindow(h, SW_RESTORE)
        _user32.SetForegroundWindow(h)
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


ERROR_ALREADY_EXISTS = 183
OFN_FILEMUSTEXIST = 0x00001000
OFN_PATHMUSTEXIST = 0x00000800
OFN_NOCHANGEDIR = 0x00000008


class _OPENFILENAMEW(ctypes.Structure):
    _fields_ = [
        ("lStructSize", wintypes.DWORD),
        ("hwndOwner", wintypes.HWND),
        ("hInstance", wintypes.HINSTANCE),
        ("lpstrFilter", wintypes.LPCWSTR),
        ("lpstrCustomFilter", wintypes.LPWSTR),
        ("nMaxCustFilter", wintypes.DWORD),
        ("nFilterIndex", wintypes.DWORD),
        ("lpstrFile", wintypes.LPWSTR),
        ("nMaxFile", wintypes.DWORD),
        ("lpstrFileTitle", wintypes.LPWSTR),
        ("nMaxFileTitle", wintypes.DWORD),
        ("lpstrInitialDir", wintypes.LPCWSTR),
        ("lpstrTitle", wintypes.LPCWSTR),
        ("Flags", wintypes.DWORD),
        ("nFileOffset", wintypes.WORD),
        ("nFileExtension", wintypes.WORD),
        ("lpstrDefExt", wintypes.LPCWSTR),
        ("lCustData", wintypes.LPARAM),
        ("lpfnHook", ctypes.c_void_p),
        ("lpTemplateName", wintypes.LPCWSTR),
        ("pvReserved", ctypes.c_void_p),
        ("dwReserved", wintypes.DWORD),
        ("FlagsEx", wintypes.DWORD),
    ]


def acquire_single_instance_mutex(name: str) -> Tuple[int, bool]:
    """Create/open a named Win32 mutex for single-instance & Inno Setup AppMutex detection.

    Returns `(handle, already_running)`.
    """
    if sys.platform != "win32":
        return (0, False)
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
        kernel32.CreateMutexW.restype = wintypes.HANDLE
        handle = kernel32.CreateMutexW(None, False, name)
        already_exists = ctypes.get_last_error() == ERROR_ALREADY_EXISTS
        return (int(handle or 0), bool(handle and already_exists))
    except Exception:
        return (0, False)


def release_single_instance_mutex(handle: int) -> None:
    if sys.platform != "win32" or not handle:
        return
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
        kernel32.CloseHandle(wintypes.HANDLE(handle))
    except Exception:
        pass


def open_image_file_dialog_win32(
    title: str,
    filter_images: str,
    filter_all: str,
) -> Optional[str]:
    """Open native Windows file picker via comdlg32.GetOpenFileNameW (no Tcl/Tk needed)."""
    if sys.platform != "win32":
        return None
    try:
        comdlg32 = ctypes.WinDLL("comdlg32", use_last_error=True)
        comdlg32.GetOpenFileNameW.argtypes = [ctypes.POINTER(_OPENFILENAMEW)]
        comdlg32.GetOpenFileNameW.restype = wintypes.BOOL

        buf = ctypes.create_unicode_buffer(4096)
        flt = f"{filter_images}\0*.png;*.gif;*.webp;*.jpg;*.jpeg;*.bmp\0{filter_all}\0*.*\0\0"
        flt_buf = ctypes.create_unicode_buffer(flt)

        ofn = _OPENFILENAMEW()
        ofn.lStructSize = ctypes.sizeof(_OPENFILENAMEW)
        try:
            hwnd = _get_hwnd()
            ofn.hwndOwner = wintypes.HWND(hwnd) if hwnd else None
        except Exception:
            ofn.hwndOwner = None
        ofn.lpstrFilter = ctypes.cast(flt_buf, wintypes.LPCWSTR)
        ofn.nFilterIndex = 1
        ofn.lpstrFile = ctypes.cast(buf, wintypes.LPWSTR)
        ofn.nMaxFile = len(buf)
        ofn.lpstrTitle = title
        ofn.Flags = OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST | OFN_NOCHANGEDIR

        if comdlg32.GetOpenFileNameW(ctypes.byref(ofn)):
            return buf.value or None
        return None
    except Exception:
        return None
