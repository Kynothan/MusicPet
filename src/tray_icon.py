"""Native Windows System Tray icon & context menu (pure ctypes, zero extra dependencies)."""

from __future__ import annotations

import ctypes
import sys
from ctypes import wintypes
from typing import Callable, Dict, List, Optional

import numpy as np
import pygame

from .i18n import t
from .version import APP_VERSION

IS_WIN32 = sys.platform == "win32"

WM_NULL = 0x0000
WM_USER = 0x0400
WM_TRAYICON = WM_USER + 42
WM_LBUTTONUP = 0x0202
WM_LBUTTONDBLCLK = 0x0203
WM_RBUTTONUP = 0x0205
WM_CONTEXTMENU = 0x007B

PM_REMOVE = 0x0001

NIM_ADD = 0x00000000
NIM_MODIFY = 0x00000001
NIM_DELETE = 0x00000002

NIF_MESSAGE = 0x00000001
NIF_ICON = 0x00000002
NIF_TIP = 0x00000004

MF_STRING = 0x00000000
MF_SEPARATOR = 0x00000800
MF_CHECKED = 0x00000008
MF_UNCHECKED = 0x00000000

TPM_LEFTALIGN = 0x0000
TPM_BOTTOMALIGN = 0x0020
TPM_RIGHTBUTTON = 0x0002
TPM_RETURNCMD = 0x0100
TPM_NONOTIFY = 0x0080

DIB_RGB_COLORS = 0
BI_RGB = 0
IDI_APPLICATION = 32512

CMD_SHOW_STAGE = 1001
CMD_TOGGLE_BUREAU = 1002
CMD_TOGGLE_CLICK_THROUGH = 1003
CMD_TOGGLE_DEMO = 1004
CMD_RECENTER = 1005
CMD_QUIT = 1006
CMD_UPDATE = 1007
CMD_OPEN_SETTINGS = 1008
CMD_TOGGLE_OBS = 1009

LRESULT = ctypes.c_ssize_t
WNDPROC = (
    ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
    if IS_WIN32
    else ctypes.CFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
)


class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


class _WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("style", wintypes.UINT),
        ("lpfnWndProc", WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HICON),
        ("hCursor", wintypes.HANDLE),
        ("hbrBackground", wintypes.HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
        ("hIconSm", wintypes.HICON),
    ]


class _NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("hWnd", wintypes.HWND),
        ("uID", wintypes.UINT),
        ("uFlags", wintypes.UINT),
        ("uCallbackMessage", wintypes.UINT),
        ("hIcon", wintypes.HICON),
        ("szTip", wintypes.WCHAR * 128),
        ("dwState", wintypes.DWORD),
        ("dwStateMask", wintypes.DWORD),
        ("szInfo", wintypes.WCHAR * 256),
        ("uVersion", wintypes.UINT),
        ("szInfoTitle", wintypes.WCHAR * 64),
        ("dwInfoFlags", wintypes.DWORD),
        ("guidItem", _GUID),
        ("hBalloonIcon", wintypes.HICON),
    ]


class _BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class _BITMAPINFO(ctypes.Structure):
    _fields_ = [
        ("bmiHeader", _BITMAPINFOHEADER),
        ("bmiColors", wintypes.DWORD * 3),
    ]


class _ICONINFO(ctypes.Structure):
    _fields_ = [
        ("fIcon", wintypes.BOOL),
        ("xHotspot", wintypes.DWORD),
        ("yHotspot", wintypes.DWORD),
        ("hbmMask", wintypes.HBITMAP),
        ("hbmColor", wintypes.HBITMAP),
    ]


if IS_WIN32:
    _user32 = ctypes.WinDLL("user32", use_last_error=True)
    _gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _shell32 = ctypes.WinDLL("shell32", use_last_error=True)

    _kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    _kernel32.GetModuleHandleW.restype = wintypes.HMODULE

    _user32.RegisterClassExW.argtypes = [ctypes.POINTER(_WNDCLASSEXW)]
    _user32.RegisterClassExW.restype = wintypes.ATOM

    _user32.RegisterWindowMessageW.argtypes = [wintypes.LPCWSTR]
    _user32.RegisterWindowMessageW.restype = wintypes.UINT

    _user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    _user32.DefWindowProcW.restype = LRESULT

    _user32.CreateWindowExW.argtypes = [
        wintypes.DWORD,
        wintypes.LPCWSTR,
        wintypes.LPCWSTR,
        wintypes.DWORD,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.HWND,
        wintypes.HMENU,
        wintypes.HINSTANCE,
        wintypes.LPVOID,
    ]
    _user32.CreateWindowExW.restype = wintypes.HWND

    _user32.DestroyWindow.argtypes = [wintypes.HWND]
    _user32.DestroyWindow.restype = wintypes.BOOL

    _user32.PeekMessageW.argtypes = [
        ctypes.POINTER(wintypes.MSG),
        wintypes.HWND,
        wintypes.UINT,
        wintypes.UINT,
        wintypes.UINT,
    ]
    _user32.PeekMessageW.restype = wintypes.BOOL

    _user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
    _user32.TranslateMessage.restype = wintypes.BOOL

    _user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
    _user32.DispatchMessageW.restype = LRESULT

    _user32.CreatePopupMenu.argtypes = []
    _user32.CreatePopupMenu.restype = wintypes.HMENU

    _user32.AppendMenuW.argtypes = [wintypes.HMENU, wintypes.UINT, ctypes.c_size_t, wintypes.LPCWSTR]
    _user32.AppendMenuW.restype = wintypes.BOOL

    _user32.TrackPopupMenu.argtypes = [
        wintypes.HMENU,
        wintypes.UINT,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.HWND,
        ctypes.c_void_p,
    ]
    _user32.TrackPopupMenu.restype = wintypes.BOOL

    _user32.DestroyMenu.argtypes = [wintypes.HMENU]
    _user32.DestroyMenu.restype = wintypes.BOOL

    _user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    _user32.SetForegroundWindow.restype = wintypes.BOOL

    _user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    _user32.PostMessageW.restype = wintypes.BOOL

    _user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
    _user32.GetCursorPos.restype = wintypes.BOOL

    _user32.LoadIconW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR]
    _user32.LoadIconW.restype = wintypes.HICON

    _user32.CreateIconIndirect.argtypes = [ctypes.POINTER(_ICONINFO)]
    _user32.CreateIconIndirect.restype = wintypes.HICON

    _user32.DestroyIcon.argtypes = [wintypes.HICON]
    _user32.DestroyIcon.restype = wintypes.BOOL

    _user32.GetDC.argtypes = [wintypes.HWND]
    _user32.GetDC.restype = wintypes.HDC

    _user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    _user32.ReleaseDC.restype = ctypes.c_int

    _gdi32.CreateDIBSection.argtypes = [
        wintypes.HDC,
        ctypes.POINTER(_BITMAPINFO),
        wintypes.UINT,
        ctypes.POINTER(ctypes.c_void_p),
        wintypes.HANDLE,
        wintypes.DWORD,
    ]
    _gdi32.CreateDIBSection.restype = wintypes.HBITMAP

    _gdi32.CreateBitmap.argtypes = [ctypes.c_int, ctypes.c_int, wintypes.UINT, wintypes.UINT, ctypes.c_void_p]
    _gdi32.CreateBitmap.restype = wintypes.HBITMAP

    _gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
    _gdi32.DeleteObject.restype = wintypes.BOOL

    _shell32.Shell_NotifyIconW.argtypes = [wintypes.DWORD, ctypes.POINTER(_NOTIFYICONDATAW)]
    _shell32.Shell_NotifyIconW.restype = wintypes.BOOL


def _surface_to_hicon(surface: Optional[pygame.Surface], size: int = 32) -> int:
    """Convert a Pygame RGBA surface into a native Win32 HICON."""
    if not IS_WIN32:
        return 0
    if surface is None:
        return int(_user32.LoadIconW(None, ctypes.cast(IDI_APPLICATION, wintypes.LPCWSTR)) or 0)

    try:
        scaled = pygame.transform.scale(surface, (size, size))
        raw = pygame.image.tobytes(scaled, "RGBA")
        arr = np.frombuffer(raw, dtype=np.uint8).reshape((size, size, 4))
        bgra = np.empty((size, size, 4), dtype=np.uint8)
        bgra[:, :, 0] = arr[:, :, 2]
        bgra[:, :, 1] = arr[:, :, 1]
        bgra[:, :, 2] = arr[:, :, 0]
        bgra[:, :, 3] = arr[:, :, 3]

        screen_dc = _user32.GetDC(None)
        if not screen_dc:
            return int(_user32.LoadIconW(None, ctypes.cast(IDI_APPLICATION, wintypes.LPCWSTR)) or 0)
        try:
            bmi = _BITMAPINFO()
            bmi.bmiHeader.biSize = ctypes.sizeof(_BITMAPINFOHEADER)
            bmi.bmiHeader.biWidth = size
            bmi.bmiHeader.biHeight = -size  # top-down
            bmi.bmiHeader.biPlanes = 1
            bmi.bmiHeader.biBitCount = 32
            bmi.bmiHeader.biCompression = BI_RGB

            bits_ptr = ctypes.c_void_p(0)
            hbm_color = _gdi32.CreateDIBSection(
                screen_dc, ctypes.byref(bmi), DIB_RGB_COLORS, ctypes.byref(bits_ptr), None, 0
            )
            if not hbm_color or not bits_ptr.value:
                return int(_user32.LoadIconW(None, ctypes.cast(IDI_APPLICATION, wintypes.LPCWSTR)) or 0)

            ctypes.memmove(bits_ptr.value, bgra.ctypes.data, bgra.nbytes)
            hbm_mask = _gdi32.CreateBitmap(size, size, 1, 1, None)
            try:
                ii = _ICONINFO()
                ii.fIcon = True
                ii.xHotspot = 0
                ii.yHotspot = 0
                ii.hbmMask = hbm_mask
                ii.hbmColor = hbm_color
                hicon = _user32.CreateIconIndirect(ctypes.byref(ii))
                return int(hicon or 0)
            finally:
                _gdi32.DeleteObject(hbm_color)
                if hbm_mask:
                    _gdi32.DeleteObject(hbm_mask)
        finally:
            _user32.ReleaseDC(None, screen_dc)
    except Exception:
        return int(_user32.LoadIconW(None, ctypes.cast(IDI_APPLICATION, wintypes.LPCWSTR)) or 0)


class SystemTrayIcon:
    """Manages a Windows taskbar notification icon with a localized right-click menu."""

    CLASS_NAME = "MusicPetTrayHostWnd"

    def __init__(
        self,
        icon_surface: Optional[pygame.Surface],
        state_provider: Callable[[], Dict[str, bool]],
    ) -> None:
        self._state_provider = state_provider
        self._hwnd: int = 0
        self._hicon: int = 0
        self._owns_icon: bool = False
        self._added: bool = False
        self._events: List[str] = []
        self._wndproc_ref = WNDPROC(self._wndproc) if IS_WIN32 else None
        self._taskbar_created_msg: int = int(_user32.RegisterWindowMessageW("TaskbarCreated")) if IS_WIN32 else 0

        if IS_WIN32:
            self._init_win32(icon_surface)

    def _init_win32(self, icon_surface: Optional[pygame.Surface]) -> None:
        hinst = _kernel32.GetModuleHandleW(None)
        wc = _WNDCLASSEXW()
        wc.cbSize = ctypes.sizeof(_WNDCLASSEXW)
        wc.lpfnWndProc = self._wndproc_ref
        wc.hInstance = hinst
        wc.lpszClassName = self.CLASS_NAME
        atom = _user32.RegisterClassExW(ctypes.byref(wc))
        if not atom and ctypes.get_last_error() != 1410:
            return

        hwnd = _user32.CreateWindowExW(0, self.CLASS_NAME, "MusicPetTray", 0, 0, 0, 0, 0, None, None, hinst, None)
        if not hwnd:
            return
        self._hwnd = int(hwnd)

        self._hicon = _surface_to_hicon(icon_surface)
        self._owns_icon = icon_surface is not None and self._hicon != 0
        self._add_icon()

    def _make_nid(self) -> _NOTIFYICONDATAW:
        nid = _NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(_NOTIFYICONDATAW)
        nid.hWnd = wintypes.HWND(self._hwnd)
        nid.uID = 1
        nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        nid.uCallbackMessage = WM_TRAYICON
        nid.hIcon = wintypes.HICON(self._hicon)
        nid.szTip = t("tray_tooltip")[:127]
        return nid

    def _add_icon(self) -> None:
        if not IS_WIN32 or not self._hwnd:
            return
        nid = self._make_nid()
        self._added = bool(_shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(nid)))

    def update_tooltip(self) -> None:
        if not IS_WIN32 or not self._hwnd or not self._added:
            return
        nid = self._make_nid()
        _shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(nid))

    def _show_context_menu(self) -> None:
        if not IS_WIN32 or not self._hwnd:
            return
        st = self._state_provider()
        in_bureau = bool(st.get("transparent_mode", False))
        click_through = bool(st.get("click_through", False))
        obs_mode = bool(st.get("obs_mode", False))
        demo_mode = bool(st.get("demo_mode", False))
        update_ver = str(st.get("update_version") or "")

        hmenu = _user32.CreatePopupMenu()
        if not hmenu:
            return
        try:
            _user32.AppendMenuW(hmenu, MF_STRING, CMD_SHOW_STAGE, t("tray_show_stage"))
            _user32.AppendMenuW(hmenu, MF_STRING, CMD_OPEN_SETTINGS, t("tray_settings"))
            _user32.AppendMenuW(
                hmenu,
                MF_STRING | (MF_CHECKED if in_bureau else MF_UNCHECKED),
                CMD_TOGGLE_BUREAU,
                t("tray_toggle_bureau"),
            )
            _user32.AppendMenuW(
                hmenu,
                MF_STRING | (MF_CHECKED if click_through else MF_UNCHECKED),
                CMD_TOGGLE_CLICK_THROUGH,
                t("tray_click_through"),
            )
            _user32.AppendMenuW(
                hmenu,
                MF_STRING | (MF_CHECKED if obs_mode else MF_UNCHECKED),
                CMD_TOGGLE_OBS,
                t("tray_obs"),
            )
            _user32.AppendMenuW(
                hmenu,
                MF_STRING | (MF_CHECKED if demo_mode else MF_UNCHECKED),
                CMD_TOGGLE_DEMO,
                t("tray_demo"),
            )
            _user32.AppendMenuW(hmenu, MF_STRING, CMD_RECENTER, t("tray_recenter"))
            _user32.AppendMenuW(hmenu, MF_SEPARATOR, 0, None)
            upd_label = (
                t("tray_update_avail", ver=update_ver) if update_ver else t("tray_check_updates", ver=APP_VERSION)
            )
            _user32.AppendMenuW(hmenu, MF_STRING, CMD_UPDATE, upd_label)
            _user32.AppendMenuW(hmenu, MF_SEPARATOR, 0, None)
            _user32.AppendMenuW(hmenu, MF_STRING, CMD_QUIT, t("tray_quit"))

            pt = wintypes.POINT()
            _user32.GetCursorPos(ctypes.byref(pt))
            _user32.SetForegroundWindow(wintypes.HWND(self._hwnd))
            cmd = int(
                _user32.TrackPopupMenu(
                    hmenu,
                    TPM_LEFTALIGN | TPM_BOTTOMALIGN | TPM_RIGHTBUTTON | TPM_RETURNCMD | TPM_NONOTIFY,
                    int(pt.x),
                    int(pt.y),
                    0,
                    wintypes.HWND(self._hwnd),
                    None,
                )
            )
            _user32.PostMessageW(wintypes.HWND(self._hwnd), WM_NULL, 0, 0)

            cmd_map = {
                CMD_SHOW_STAGE: "show_stage",
                CMD_OPEN_SETTINGS: "open_settings",
                CMD_TOGGLE_BUREAU: "toggle_bureau",
                CMD_TOGGLE_CLICK_THROUGH: "toggle_click_through",
                CMD_TOGGLE_OBS: "toggle_obs",
                CMD_TOGGLE_DEMO: "toggle_demo",
                CMD_RECENTER: "recenter",
                CMD_UPDATE: "update_action",
                CMD_QUIT: "quit",
            }
            if cmd in cmd_map:
                self._events.append(cmd_map[cmd])
        finally:
            _user32.DestroyMenu(hmenu)

    def _wndproc(self, hwnd: int, msg: int, wparam: int, lparam: int) -> int:
        if self._taskbar_created_msg and msg == self._taskbar_created_msg:
            self._add_icon()
            return 0
        if msg == WM_TRAYICON:
            ev = lparam & 0xFFFF
            if ev in (WM_LBUTTONUP, WM_LBUTTONDBLCLK):
                self._events.append("show_stage")
                return 0
            if ev in (WM_RBUTTONUP, WM_CONTEXTMENU):
                self._show_context_menu()
                return 0
        return _user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def pump_events(self) -> List[str]:
        if IS_WIN32 and self._hwnd:
            msg = wintypes.MSG()
            for _ in range(32):
                if not _user32.PeekMessageW(ctypes.byref(msg), wintypes.HWND(self._hwnd), 0, 0, PM_REMOVE):
                    break
                _user32.TranslateMessage(ctypes.byref(msg))
                _user32.DispatchMessageW(ctypes.byref(msg))
        ev = self._events
        self._events = []
        return ev

    def destroy(self) -> None:
        if not IS_WIN32:
            return
        if self._hwnd and self._added:
            nid = _NOTIFYICONDATAW()
            nid.cbSize = ctypes.sizeof(_NOTIFYICONDATAW)
            nid.hWnd = wintypes.HWND(self._hwnd)
            nid.uID = 1
            _shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(nid))
            self._added = False
        if self._hwnd:
            _user32.DestroyWindow(wintypes.HWND(self._hwnd))
            self._hwnd = 0
        if self._owns_icon and self._hicon:
            _user32.DestroyIcon(wintypes.HICON(self._hicon))
            self._hicon = 0
            self._owns_icon = False
