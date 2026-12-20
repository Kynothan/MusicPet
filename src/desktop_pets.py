"""Independent per-pet Win32 per-pixel alpha (UpdateLayeredWindow) desktop overlay windows.

Eliminates colorkey magenta/pink edge fringes completely by rendering premultiplied 32-bit BGRA
alpha bitmaps directly to the Windows desktop compositor (DWM), with one independent draggable,
resizable, always-on-top window per visible pet.
"""

from __future__ import annotations

import ctypes
import sys
from ctypes import wintypes
from typing import Dict, List, Optional, Tuple

import numpy as np
import pygame

from .i18n import t
from .win_overlay import snap_pet_to_monitor_edges

IS_WIN32 = sys.platform == "win32"

# Win32 constants
WS_POPUP = 0x80000000
WS_VISIBLE = 0x10000000

GWL_EXSTYLE = -20
WS_EX_TOPMOST = 0x00000008
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_LAYERED = 0x00080000

HWND_TOPMOST = wintypes.HWND(-1)
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_SHOWWINDOW = 0x0040

ULW_ALPHA = 0x00000002
AC_SRC_OVER = 0x00
AC_SRC_ALPHA = 0x01
DIB_RGB_COLORS = 0
BI_RGB = 0

PM_REMOVE = 0x0001
WM_MOUSEMOVE = 0x0200
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_RBUTTONUP = 0x0205
WM_MOUSEWHEEL = 0x020A
WM_DROPFILES = 0x0233
WM_SETCURSOR = 0x0020
MK_CONTROL = 0x0008
VK_SHIFT = 0x10
VK_CONTROL = 0x11
VK_MENU = 0x12
IDC_ARROW = 32512
IDC_SIZEALL = 32646

LRESULT = ctypes.c_ssize_t
WNDPROC = (
    ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
    if IS_WIN32
    else ctypes.CFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
)


class WNDCLASSEXW(ctypes.Structure):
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


class BITMAPINFOHEADER(ctypes.Structure):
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


class BITMAPINFO(ctypes.Structure):
    _fields_ = [
        ("bmiHeader", BITMAPINFOHEADER),
        ("bmiColors", wintypes.DWORD * 3),
    ]


class BLENDFUNCTION(ctypes.Structure):
    _fields_ = [
        ("BlendOp", ctypes.c_byte),
        ("BlendFlags", ctypes.c_byte),
        ("SourceConstantAlpha", ctypes.c_byte),
        ("AlphaFormat", ctypes.c_byte),
    ]


class SIZE(ctypes.Structure):
    _fields_ = [("cx", wintypes.LONG), ("cy", wintypes.LONG)]


if IS_WIN32:
    _user32 = ctypes.WinDLL("user32", use_last_error=True)
    _gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _shell32 = ctypes.WinDLL("shell32", use_last_error=True)

    _kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    _kernel32.GetModuleHandleW.restype = wintypes.HMODULE

    _user32.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
    _user32.RegisterClassExW.restype = wintypes.ATOM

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

    _user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    _user32.GetWindowLongW.restype = wintypes.LONG

    _user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.LONG]
    _user32.SetWindowLongW.restype = wintypes.LONG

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

    _user32.UpdateLayeredWindow.argtypes = [
        wintypes.HWND,
        wintypes.HDC,
        ctypes.POINTER(wintypes.POINT),
        ctypes.POINTER(SIZE),
        wintypes.HDC,
        ctypes.POINTER(wintypes.POINT),
        wintypes.COLORREF,
        ctypes.POINTER(BLENDFUNCTION),
        wintypes.DWORD,
    ]
    _user32.UpdateLayeredWindow.restype = wintypes.BOOL

    _user32.GetDC.argtypes = [wintypes.HWND]
    _user32.GetDC.restype = wintypes.HDC

    _user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    _user32.ReleaseDC.restype = ctypes.c_int

    _user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
    _user32.GetCursorPos.restype = wintypes.BOOL

    _user32.SetCapture.argtypes = [wintypes.HWND]
    _user32.SetCapture.restype = wintypes.HWND

    _user32.ReleaseCapture.argtypes = []
    _user32.ReleaseCapture.restype = wintypes.BOOL

    _user32.LoadCursorW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR]
    _user32.LoadCursorW.restype = wintypes.HANDLE

    _user32.SetCursor.argtypes = [wintypes.HANDLE]
    _user32.SetCursor.restype = wintypes.HANDLE

    _user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
    _user32.GetAsyncKeyState.restype = ctypes.c_short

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

    _gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
    _gdi32.CreateCompatibleDC.restype = wintypes.HDC

    _gdi32.DeleteDC.argtypes = [wintypes.HDC]
    _gdi32.DeleteDC.restype = wintypes.BOOL

    _gdi32.CreateDIBSection.argtypes = [
        wintypes.HDC,
        ctypes.POINTER(BITMAPINFO),
        wintypes.UINT,
        ctypes.POINTER(ctypes.c_void_p),
        wintypes.HANDLE,
        wintypes.DWORD,
    ]
    _gdi32.CreateDIBSection.restype = wintypes.HBITMAP

    _gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
    _gdi32.SelectObject.restype = wintypes.HGDIOBJ

    _gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
    _gdi32.DeleteObject.restype = wintypes.BOOL

    _shell32.DragAcceptFiles.argtypes = [wintypes.HWND, wintypes.BOOL]
    _shell32.DragAcceptFiles.restype = None

    _shell32.DragQueryFileW.argtypes = [wintypes.HANDLE, wintypes.UINT, wintypes.LPWSTR, wintypes.UINT]
    _shell32.DragQueryFileW.restype = wintypes.UINT

    _shell32.DragFinish.argtypes = [wintypes.HANDLE]
    _shell32.DragFinish.restype = None


def _pygame_surface_to_premultiplied_bgra(surface: pygame.Surface) -> np.ndarray:
    """Convert an RGBA pygame Surface into premultiplied BGRA bytes required by UpdateLayeredWindow."""
    w, h = surface.get_size()
    raw = pygame.image.tobytes(surface, "RGBA")
    arr = np.frombuffer(raw, dtype=np.uint8).reshape((h, w, 4))
    alpha = arr[:, :, 3].astype(np.uint16)

    bgra = np.empty((h, w, 4), dtype=np.uint8)
    # Premultiply color channels by alpha (exact integer rounding) so DWM renders zero edge halo
    bgra[:, :, 0] = ((arr[:, :, 2].astype(np.uint16) * alpha + 127) // 255).astype(np.uint8)
    bgra[:, :, 1] = ((arr[:, :, 1].astype(np.uint16) * alpha + 127) // 255).astype(np.uint8)
    bgra[:, :, 2] = ((arr[:, :, 0].astype(np.uint16) * alpha + 127) // 255).astype(np.uint8)
    bgra[:, :, 3] = arr[:, :, 3]
    return bgra


class DesktopPetWindow:
    """Single independent per-pixel alpha desktop window for one pet."""

    def __init__(self, pet_idx: int, hwnd: int, x: int, y: int, width: int, height: int, image_size: int = 152) -> None:
        self.pet_idx = pet_idx
        self.hwnd = hwnd
        self.x = int(x)
        self.y = int(y)
        self.width = int(width)
        self.height = int(height)
        self.image_size = int(image_size)

        # Cached offscreen Pygame surface + Win32 DIBSection
        self.surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self._dib_w = 0
        self._dib_h = 0
        self._mem_dc: Optional[int] = None
        self._hbitmap: Optional[int] = None
        self._old_obj: Optional[int] = None
        self._bits_ptr = ctypes.c_void_p(0)

        # Drag state
        self.dragging = False
        self.drag_moved = False
        self.drag_start_cursor = (0, 0)
        self.drag_start_pos = (0, 0)

    def ensure_size(self, width: int, height: int) -> None:
        width = max(96, int(width))
        height = max(96, int(height))
        if width != self.width or height != self.height:
            # Keep bottom-center anchored cleanly when resizing!
            old_cx = self.x + self.width // 2
            old_bottom = self.y + self.height
            self.width = width
            self.height = height
            self.x = old_cx - self.width // 2
            self.y = old_bottom - self.height
            self.surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            self._free_dib()

    def _ensure_dib(self, screen_dc: int) -> bool:
        if self._mem_dc and self._hbitmap and self._dib_w == self.width and self._dib_h == self.height:
            return True
        self._free_dib()

        mem_dc = _gdi32.CreateCompatibleDC(screen_dc)
        if not mem_dc:
            return False

        bmi = BITMAPINFO()
        bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.bmiHeader.biWidth = self.width
        bmi.bmiHeader.biHeight = -self.height  # top-down DIB matches Pygame row order
        bmi.bmiHeader.biPlanes = 1
        bmi.bmiHeader.biBitCount = 32
        bmi.bmiHeader.biCompression = BI_RGB

        bits_ptr = ctypes.c_void_p(0)
        hbmp = _gdi32.CreateDIBSection(mem_dc, ctypes.byref(bmi), DIB_RGB_COLORS, ctypes.byref(bits_ptr), None, 0)
        if not hbmp or not bits_ptr.value:
            _gdi32.DeleteDC(mem_dc)
            return False

        old_obj = _gdi32.SelectObject(mem_dc, hbmp)
        self._mem_dc = mem_dc
        self._hbitmap = hbmp
        self._old_obj = old_obj
        self._bits_ptr = bits_ptr
        self._dib_w = self.width
        self._dib_h = self.height
        return True

    def _free_dib(self) -> None:
        if self._mem_dc:
            if self._old_obj:
                _gdi32.SelectObject(self._mem_dc, self._old_obj)
                self._old_obj = None
            if self._hbitmap:
                _gdi32.DeleteObject(self._hbitmap)
                self._hbitmap = None
            _gdi32.DeleteDC(self._mem_dc)
            self._mem_dc = None
        self._bits_ptr = ctypes.c_void_p(0)
        self._dib_w = 0
        self._dib_h = 0

    def present(self) -> None:
        """Push self.surface (RGBA) to Windows desktop via UpdateLayeredWindow with true per-pixel alpha."""
        if not IS_WIN32 or not self.hwnd:
            return

        screen_dc = _user32.GetDC(None)
        if not screen_dc:
            return
        try:
            if not self._ensure_dib(screen_dc) or not self._bits_ptr.value:
                return
            bgra = _pygame_surface_to_premultiplied_bgra(self.surface)
            ctypes.memmove(self._bits_ptr.value, bgra.ctypes.data, bgra.nbytes)

            pt_dst = wintypes.POINT(self.x, self.y)
            pt_src = wintypes.POINT(0, 0)
            sz = SIZE(self.width, self.height)
            blend = BLENDFUNCTION(AC_SRC_OVER, 0, 255, AC_SRC_ALPHA)

            _user32.UpdateLayeredWindow(
                wintypes.HWND(self.hwnd),
                screen_dc,
                ctypes.byref(pt_dst),
                ctypes.byref(sz),
                self._mem_dc,
                ctypes.byref(pt_src),
                0,
                ctypes.byref(blend),
                ULW_ALPHA,
            )
        finally:
            _user32.ReleaseDC(None, screen_dc)

    def set_click_through(self, enabled: bool) -> None:
        if not IS_WIN32 or not self.hwnd:
            return
        h = wintypes.HWND(self.hwnd)
        ex = _user32.GetWindowLongW(h, GWL_EXSTYLE)
        if enabled:
            _user32.SetWindowLongW(h, GWL_EXSTYLE, ex | WS_EX_LAYERED | WS_EX_TRANSPARENT)
        else:
            _user32.SetWindowLongW(h, GWL_EXSTYLE, (ex | WS_EX_LAYERED) & ~WS_EX_TRANSPARENT)

    def destroy(self) -> None:
        self._free_dib()
        if IS_WIN32 and self.hwnd:
            _user32.DestroyWindow(wintypes.HWND(self.hwnd))
            self.hwnd = 0


class DesktopPetManager:
    """Manages one independent per-pixel alpha overlay window per visible pet in Mode Bureau."""

    CLASS_NAME = "MusicPetAlphaOverlayWnd"

    def __init__(self) -> None:
        self.windows: Dict[int, DesktopPetWindow] = {}
        self._hwnd_to_win: Dict[int, DesktopPetWindow] = {}
        self._events: List[tuple] = []
        self._class_registered = False
        self._wndproc_ref = WNDPROC(self._wndproc) if IS_WIN32 else None
        self._hinstance = _kernel32.GetModuleHandleW(None) if IS_WIN32 else 0
        self._effective_click_through: Optional[bool] = None
        self._cursor_arrow = _user32.LoadCursorW(None, ctypes.cast(IDC_ARROW, wintypes.LPCWSTR)) if IS_WIN32 else 0
        self._cursor_move = _user32.LoadCursorW(None, ctypes.cast(IDC_SIZEALL, wintypes.LPCWSTR)) if IS_WIN32 else 0

    def _is_ctrl_down(self) -> bool:
        return IS_WIN32 and bool(_user32.GetAsyncKeyState(VK_CONTROL) & 0x8000)

    def _is_shift_down(self) -> bool:
        return IS_WIN32 and bool(_user32.GetAsyncKeyState(VK_SHIFT) & 0x8000)

    def _is_alt_down(self) -> bool:
        return IS_WIN32 and bool(_user32.GetAsyncKeyState(VK_MENU) & 0x8000)

    def _register_class(self) -> bool:
        if not IS_WIN32:
            return False
        if self._class_registered:
            return True
        wc = WNDCLASSEXW()
        wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
        wc.lpfnWndProc = self._wndproc_ref
        wc.hInstance = self._hinstance
        wc.hCursor = self._cursor_arrow
        wc.lpszClassName = self.CLASS_NAME
        atom = _user32.RegisterClassExW(ctypes.byref(wc))
        # ERROR_CLASS_ALREADY_EXISTS (1410) is fine too
        if atom or ctypes.get_last_error() == 1410:
            self._class_registered = True
            return True
        return False

    def _wndproc(self, hwnd: int, msg: int, wparam: int, lparam: int) -> int:
        win = self._hwnd_to_win.get(int(hwnd))
        if win is None:
            return _user32.DefWindowProcW(hwnd, msg, wparam, lparam)

        if msg == WM_SETCURSOR:
            _user32.SetCursor(self._cursor_move if (win.dragging or self._is_ctrl_down()) else self._cursor_arrow)
            return 1

        if msg == WM_LBUTTONDOWN:
            ctrl_held = bool(wparam & MK_CONTROL) or self._is_ctrl_down()
            if ctrl_held:
                pt = wintypes.POINT()
                _user32.GetCursorPos(ctypes.byref(pt))
                win.dragging = True
                win.drag_moved = False
                win.drag_start_cursor = (int(pt.x), int(pt.y))
                win.drag_start_pos = (win.x, win.y)
                _user32.SetCapture(wintypes.HWND(hwnd))
            else:
                self._events.append(("poke", win.pet_idx))
            return 0

        if msg == WM_MOUSEMOVE and win.dragging:
            pt = wintypes.POINT()
            _user32.GetCursorPos(ctypes.byref(pt))
            dx = int(pt.x) - win.drag_start_cursor[0]
            dy = int(pt.y) - win.drag_start_cursor[1]
            if abs(dx) > 2 or abs(dy) > 2:
                win.drag_moved = True
                nx = win.drag_start_pos[0] + dx
                ny = win.drag_start_pos[1] + dy
                # Hold Shift while dragging to bypass magnetic edge/taskbar snapping
                if not self._is_shift_down():
                    nx, ny = snap_pet_to_monitor_edges(nx, ny, win.width, win.height, win.image_size)
                win.x = nx
                win.y = ny
                _user32.SetWindowPos(
                    wintypes.HWND(hwnd),
                    HWND_TOPMOST,
                    win.x,
                    win.y,
                    0,
                    0,
                    SWP_NOSIZE | SWP_NOACTIVATE | SWP_SHOWWINDOW,
                )
            return 0

        if msg == WM_LBUTTONUP and win.dragging:
            _user32.ReleaseCapture()
            win.dragging = False
            if win.drag_moved:
                self._events.append(("moved", win.pet_idx, win.x, win.y))
            else:
                self._events.append(("poke", win.pet_idx))
            return 0

        if msg == WM_RBUTTONUP:
            self._events.append(("exit_bureau", win.pet_idx))
            return 0

        if msg == WM_MOUSEWHEEL:
            ctrl_held = bool((wparam & 0xFFFF) & MK_CONTROL) or self._is_ctrl_down()
            if ctrl_held:
                delta = ctypes.c_short((wparam >> 16) & 0xFFFF).value
                step = 16 if delta > 0 else -16
                self._events.append(("resize", win.pet_idx, step))
            return 0

        if msg == WM_DROPFILES:
            hdrop = wintypes.HANDLE(wparam)
            try:
                count = _shell32.DragQueryFileW(hdrop, 0xFFFFFFFF, None, 0)
                if count > 0:
                    buf = ctypes.create_unicode_buffer(1024)
                    _shell32.DragQueryFileW(hdrop, 0, buf, 1024)
                    if buf.value:
                        self._events.append(("drop_file", win.pet_idx, buf.value))
            finally:
                _shell32.DragFinish(hdrop)
            return 0

        return _user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    @staticmethod
    def canvas_size_for_pet(image_size: int) -> Tuple[int, int]:
        # Generous transparent canvas so 360-spin jumps, shuffle slides, squash, and particles never clip
        w = int(image_size * 1.85) + 72
        h = int(image_size * 2.05) + 92
        return (max(160, min(1500, w)), max(180, min(1500, h)))

    def create_pet_window(
        self,
        pet_idx: int,
        x: int,
        y: int,
        image_size: int,
        click_through: bool,
        title: str = "",
        obs_visible: bool = True,
    ) -> Optional[DesktopPetWindow]:
        if not self._register_class():
            return None

        w, h = self.canvas_size_for_pet(image_size)
        # Note: OBS Studio's Window Capture ignores windows with WS_EX_TOOLWINDOW.
        # Omit WS_EX_TOOLWINDOW when obs_visible=True so OBS lists each pet cleanly!
        ex_style = WS_EX_LAYERED | WS_EX_TOPMOST
        if not obs_visible:
            ex_style |= WS_EX_TOOLWINDOW
        if click_through:
            ex_style |= WS_EX_TRANSPARENT

        win_title = title or t("win_title_pet", n=pet_idx + 1)
        hwnd = _user32.CreateWindowExW(
            ex_style,
            self.CLASS_NAME,
            win_title,
            WS_POPUP | WS_VISIBLE,
            int(x),
            int(y),
            w,
            h,
            None,
            None,
            self._hinstance,
            None,
        )
        if not hwnd:
            return None

        _shell32.DragAcceptFiles(wintypes.HWND(hwnd), True)
        win = DesktopPetWindow(pet_idx, int(hwnd), int(x), int(y), w, h, image_size=image_size)
        self.windows[pet_idx] = win
        self._hwnd_to_win[int(hwnd)] = win
        return win

    def set_click_through_all(self, enabled: bool) -> None:
        self._effective_click_through = enabled
        for win in self.windows.values():
            win.set_click_through(enabled)

    def sync_click_through_with_ctrl(self, click_through_setting: bool) -> None:
        """Temporarily pause Click-Through while holding Ctrl (without Alt) so Ctrl+Drag & Ctrl+Wheel work anytime."""
        if not IS_WIN32 or not self.windows:
            return
        any_dragging = any(w.dragging for w in self.windows.values())
        ctrl_only = self._is_ctrl_down() and not self._is_alt_down()
        effective = bool(click_through_setting) and (not ctrl_only) and (not any_dragging)
        if effective != self._effective_click_through:
            self.set_click_through_all(effective)

    def pump_events(self) -> List[tuple]:
        if IS_WIN32:
            msg = wintypes.MSG()
            for _ in range(64):
                if not _user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_REMOVE):
                    break
                _user32.TranslateMessage(ctypes.byref(msg))
                _user32.DispatchMessageW(ctypes.byref(msg))
        ev = self._events
        self._events = []
        return ev

    def close_all(self) -> None:
        for win in list(self.windows.values()):
            win.destroy()
        self.windows.clear()
        self._hwnd_to_win.clear()
        self._events.clear()
        self._effective_click_through = None
