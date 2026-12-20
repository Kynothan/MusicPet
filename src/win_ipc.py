"""Lightweight stdlib-only Windows single-instance IPC & AppUserModelID helpers.

Intentionally imports ONLY Python standard library modules (`ctypes`, `sys`, `time`)
so secondary launches triggered by Windows Taskbar Jump List clicks can forward their
`--action` command to the running MusicPet instance and exit in a few milliseconds
before heavy packages (`pygame`, `numpy`, `pycaw`, `PIL`) are ever imported.
"""

from __future__ import annotations

import ctypes
import sys
import time
from ctypes import wintypes
from typing import FrozenSet, List, Optional, Tuple

IS_WIN32 = sys.platform == "win32"

IPC_CLASS_NAME = "MusicPetIpcHostWnd"
IPC_WINDOW_TITLE = "MusicPetIpcHost"
IPC_COPYDATA_MAGIC = 0x4D504554  # "MPET"

VALID_IPC_ACTIONS: FrozenSet[str] = frozenset(
    {
        "show_stage",
        "open_settings",
        "toggle_bureau",
        "toggle_click_through",
        "toggle_obs",
        "toggle_demo",
        "recenter",
        "update_action",
        "quit",
    }
)

WM_COPYDATA = 0x004A
PM_REMOVE = 0x0001
SMTO_BLOCK = 0x0001
SMTO_ABORTIFHUNG = 0x0002
ERROR_ALREADY_EXISTS = 183

LRESULT = ctypes.c_ssize_t
WNDPROC = (
    ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
    if IS_WIN32
    else ctypes.CFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
)


class _COPYDATASTRUCT(ctypes.Structure):
    _fields_ = [
        ("dwData", ctypes.c_size_t),
        ("cbData", wintypes.DWORD),
        ("lpData", ctypes.c_void_p),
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


if IS_WIN32:
    _user32 = ctypes.WinDLL("user32", use_last_error=True)
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _shell32 = ctypes.WinDLL("shell32", use_last_error=True)

    _kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    _kernel32.GetModuleHandleW.restype = wintypes.HMODULE

    _kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    _kernel32.CreateMutexW.restype = wintypes.HANDLE

    _kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    _kernel32.CloseHandle.restype = wintypes.BOOL

    _shell32.SetCurrentProcessExplicitAppUserModelID.argtypes = [wintypes.LPCWSTR]
    _shell32.SetCurrentProcessExplicitAppUserModelID.restype = ctypes.c_long

    _user32.RegisterClassExW.argtypes = [ctypes.POINTER(_WNDCLASSEXW)]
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

    _user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    _user32.FindWindowW.restype = wintypes.HWND

    _user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    _user32.GetWindowThreadProcessId.restype = wintypes.DWORD

    _user32.AllowSetForegroundWindow.argtypes = [wintypes.DWORD]
    _user32.AllowSetForegroundWindow.restype = wintypes.BOOL

    _user32.SendMessageTimeoutW.argtypes = [
        wintypes.HWND,
        wintypes.UINT,
        wintypes.WPARAM,
        wintypes.LPARAM,
        wintypes.UINT,
        wintypes.UINT,
        ctypes.POINTER(ctypes.c_size_t),
    ]
    _user32.SendMessageTimeoutW.restype = LRESULT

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


def parse_cli_action(argv: List[str]) -> Optional[str]:
    """Extract and validate `--action <name>` or `--action=<name>` from CLI arguments."""
    for i, arg in enumerate(argv[1:], start=1):
        if arg == "--action" and i + 1 < len(argv):
            cand = argv[i + 1].strip().lower()
            return cand if cand in VALID_IPC_ACTIONS else None
        if arg.startswith("--action="):
            cand = arg.split("=", 1)[1].strip().lower()
            return cand if cand in VALID_IPC_ACTIONS else None
    return None


def set_process_app_user_model_id(app_id: str) -> bool:
    """Assign an explicit Windows AppUserModelID to the current process before creating windows."""
    if not IS_WIN32 or not app_id:
        return False
    try:
        hr = int(_shell32.SetCurrentProcessExplicitAppUserModelID(app_id))
        return hr >= 0
    except Exception:
        return False


def acquire_single_instance_mutex(name: str) -> Tuple[int, bool]:
    """Create/open a named Win32 mutex for single-instance & Inno Setup AppMutex detection.

    Returns `(handle, already_running)`.
    """
    if not IS_WIN32:
        return (0, False)
    try:
        handle = _kernel32.CreateMutexW(None, False, name)
        already_exists = ctypes.get_last_error() == ERROR_ALREADY_EXISTS
        return (int(handle or 0), bool(handle and already_exists))
    except Exception:
        return (0, False)


def release_single_instance_mutex(handle: int) -> None:
    if not IS_WIN32 or not handle:
        return
    try:
        _kernel32.CloseHandle(wintypes.HANDLE(handle))
    except Exception:
        pass


def send_action_to_running_instance(action: str, wait_timeout: float = 1.5) -> bool:
    """Forward a Jump List / relaunch action to an already-running MusicPet instance via WM_COPYDATA."""
    if not IS_WIN32 or action not in VALID_IPC_ACTIONS:
        return False
    try:
        deadline = time.monotonic() + max(0.0, wait_timeout)
        hwnd = None
        while True:
            hwnd = _user32.FindWindowW(IPC_CLASS_NAME, IPC_WINDOW_TITLE)
            if hwnd:
                break
            if time.monotonic() >= deadline:
                return False
            time.sleep(0.04)

        pid = wintypes.DWORD(0)
        _user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value:
            _user32.AllowSetForegroundWindow(pid.value)

        payload = action.encode("utf-8")
        buf = ctypes.create_string_buffer(payload, len(payload))
        cds = _COPYDATASTRUCT()
        cds.dwData = IPC_COPYDATA_MAGIC
        cds.cbData = len(payload)
        cds.lpData = ctypes.cast(buf, ctypes.c_void_p)

        result = ctypes.c_size_t(0)
        ok = _user32.SendMessageTimeoutW(
            hwnd,
            WM_COPYDATA,
            0,
            ctypes.addressof(cds),
            SMTO_BLOCK | SMTO_ABORTIFHUNG,
            2000,
            ctypes.byref(result),
        )
        return bool(ok)
    except Exception:
        return False


class SingleInstanceIpcServer:
    """Hidden Win32 window receiving Jump List / secondary-instance actions via WM_COPYDATA."""

    def __init__(self) -> None:
        self._hwnd: int = 0
        self._actions: List[str] = []
        self._wndproc_ref = WNDPROC(self._wndproc) if IS_WIN32 else None
        if IS_WIN32:
            self._init_win32()

    def _init_win32(self) -> None:
        hinst = _kernel32.GetModuleHandleW(None)
        wc = _WNDCLASSEXW()
        wc.cbSize = ctypes.sizeof(_WNDCLASSEXW)
        wc.lpfnWndProc = self._wndproc_ref
        wc.hInstance = hinst
        wc.lpszClassName = IPC_CLASS_NAME
        atom = _user32.RegisterClassExW(ctypes.byref(wc))
        if not atom and ctypes.get_last_error() != 1410:  # ERROR_CLASS_ALREADY_EXISTS
            return

        hwnd = _user32.CreateWindowExW(
            0,
            IPC_CLASS_NAME,
            IPC_WINDOW_TITLE,
            0,
            0,
            0,
            0,
            0,
            None,
            None,
            hinst,
            None,
        )
        if hwnd:
            self._hwnd = int(hwnd)

    def _wndproc(self, hwnd: int, msg: int, wparam: int, lparam: int) -> int:
        if msg == WM_COPYDATA and lparam:
            try:
                cds = ctypes.cast(lparam, ctypes.POINTER(_COPYDATASTRUCT)).contents
                if cds.dwData == IPC_COPYDATA_MAGIC and 0 < cds.cbData <= 512 and cds.lpData:
                    raw = ctypes.string_at(cds.lpData, cds.cbData)
                    action = raw.decode("utf-8", errors="ignore").strip().lower()
                    if action in VALID_IPC_ACTIONS:
                        self._actions.append(action)
                        return 1
            except Exception:
                pass
            return 0
        return _user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def pump_actions(self) -> List[str]:
        if IS_WIN32 and self._hwnd:
            msg = wintypes.MSG()
            for _ in range(32):
                if not _user32.PeekMessageW(ctypes.byref(msg), wintypes.HWND(self._hwnd), 0, 0, PM_REMOVE):
                    break
                _user32.TranslateMessage(ctypes.byref(msg))
                _user32.DispatchMessageW(ctypes.byref(msg))
        actions = self._actions
        self._actions = []
        return actions

    def destroy(self) -> None:
        if IS_WIN32 and self._hwnd:
            _user32.DestroyWindow(wintypes.HWND(self._hwnd))
            self._hwnd = 0
