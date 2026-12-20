"""Pure-Python Windows 10/11 WASAPI Process Loopback capture (OBS-grade per-window PCM audio).

Uses Windows ActivateAudioInterfaceAsync with AUDIOCLIENT_ACTIVATION_TYPE_PROCESS_LOOPBACK
(VAD\\Process_Loopback) to capture an isolated real-time 48 kHz float32 PCM stream for any
target window/application process tree — with zero C++ helper binary and zero virtual cables.
"""

from __future__ import annotations

import ctypes
import os
import sys
import threading
import time
from ctypes import wintypes
from dataclasses import dataclass
from typing import Any, ClassVar, Dict, List, Optional, Set, Tuple

import numpy as np

from .i18n import t
from .logging_setup import get_logger

IS_WIN32 = sys.platform == "win32"
logger = get_logger("process_loopback")

psutil: Any = None
try:
    import psutil as _psutil

    psutil = _psutil
except ImportError:
    pass

comtypes: Any = None
try:
    import comtypes as _comtypes
    from comtypes import COMMETHOD, GUID, HRESULT, IUnknown

    comtypes = _comtypes
except ImportError:
    pass

AudioUtilities: Any = None
try:
    from pycaw.pycaw import AudioUtilities as _AudioUtilities

    AudioUtilities = _AudioUtilities
except ImportError:
    pass


@dataclass
class WindowAudioTarget:
    """Represents a selectable Windows application window for per-pet WASAPI Process Loopback."""

    pid: int  # Root PID of same exe so PROCESS_LOOPBACK captures the entire app tree
    exe_name: str  # e.g. "Spotify.exe", "Discord.exe", "chrome.exe"
    window_title: str  # Human-readable window title
    has_audio_session: bool = False

    @property
    def display_name(self) -> str:
        app = self.exe_name[:-4] if self.exe_name.lower().endswith(".exe") else self.exe_name
        # Strip non-BMP emojis / CJK middle dots that render as boxes in standard Segoe UI
        clean_chars = [ch for ch in self.window_title if 32 <= ord(ch) <= 0x24FF and ch != "\u30fb"]
        title = " ".join("".join(clean_chars).split()).strip(" -|")
        if title and title.lower() != app.lower():
            label = title if app.lower() in title.lower() else f"{app} — {title}"
        else:
            label = app
        tag = t("prefix_window_audio") if self.has_audio_session else t("prefix_window")
        return f"{tag} {label}"


def _find_same_exe_root_pid(pid: int) -> Tuple[int, str]:
    """Walk up parent processes while they share the exact same executable name.

    Crucial for Electron / Chromium apps (Discord, Spotify, Chrome, Edge) so
    PROCESS_LOOPBACK_MODE_INCLUDE_TARGET_PROCESS_TREE captures child audio subprocesses!
    """
    if psutil is None:
        return pid, f"pid-{pid}"
    try:
        proc = psutil.Process(pid)
        exe = proc.name()
        exe_low = exe.lower()
        cur = proc
        for _ in range(8):
            parent = cur.parent()
            if parent is None:
                break
            try:
                if parent.name().lower() == exe_low:
                    cur = parent
                else:
                    break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                break
        return cur.pid, exe
    except Exception:
        return pid, f"pid-{pid}"


def _active_audio_root_pids() -> Dict[int, str]:
    """Return {root_pid: exe_name} for processes currently registered in Windows Audio Session Manager."""
    found: Dict[int, str] = {}
    if not IS_WIN32 or AudioUtilities is None:
        return found
    try:
        my_pid = os.getpid()
        for session in AudioUtilities.GetAllSessions():
            proc = getattr(session, "Process", None)
            if proc is None:
                continue
            try:
                pid = int(proc.pid)
                if pid == my_pid:
                    continue
                root_pid, exe = _find_same_exe_root_pid(pid)
                if root_pid != my_pid:
                    found[root_pid] = exe
            except Exception:
                continue
    except Exception:
        logger.debug("Failed to enumerate active audio session PIDs", exc_info=True)
    return found


def list_audio_windows() -> List[WindowAudioTarget]:
    """List selectable desktop windows/apps, prioritizing those with active Windows audio sessions."""
    if not IS_WIN32:
        return []

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    user32.EnumWindows.argtypes = [EnumWindowsProc, wintypes.LPARAM]
    user32.EnumWindows.restype = wintypes.BOOL
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetWindowLongW.restype = wintypes.LONG

    WS_EX_TOOLWINDOW = 0x00000080
    GWL_EXSTYLE = -20
    my_pid = os.getpid()
    ignored_exes: Set[str] = {
        "explorer.exe",
        "textinputhost.exe",
        "applicationframehost.exe",
        "shellexperiencehost.exe",
        "systemsettings.exe",
        "lockapp.exe",
        "searchhost.exe",
        "nvidia overlay.exe",
    }

    audio_roots = _active_audio_root_pids()
    by_root_pid: Dict[int, WindowAudioTarget] = {}

    def _cb(hwnd: int, _lparam: int) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        ex = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        if ex & WS_EX_TOOLWINDOW:
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        if not title or title.startswith("MusicPet"):
            return True

        pid_dw = wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid_dw))
        pid = int(pid_dw.value)
        if pid == 0 or pid == my_pid:
            return True

        root_pid, exe = _find_same_exe_root_pid(pid)
        if root_pid == my_pid or exe.lower() in ignored_exes:
            return True

        has_audio = root_pid in audio_roots
        existing = by_root_pid.get(root_pid)
        # Keep the longest/most descriptive window title for the same application tree
        if existing is None or len(title) > len(existing.window_title):
            by_root_pid[root_pid] = WindowAudioTarget(
                pid=root_pid,
                exe_name=exe,
                window_title=title,
                has_audio_session=has_audio,
            )
        return True

    cb_ref = EnumWindowsProc(_cb)
    user32.EnumWindows(cb_ref, 0)

    # Also include active audio sessions that might currently be minimized to tray (e.g. Spotify/Discord in tray!)
    for root_pid, exe in audio_roots.items():
        if root_pid not in by_root_pid and exe.lower() not in ignored_exes and exe.lower() != "python.exe":
            by_root_pid[root_pid] = WindowAudioTarget(
                pid=root_pid,
                exe_name=exe,
                window_title=exe[:-4] if exe.lower().endswith(".exe") else exe,
                has_audio_session=True,
            )

    targets = list(by_root_pid.values())
    targets.sort(key=lambda t: (not t.has_audio_session, t.exe_name.lower(), t.window_title.lower()))
    return targets


# ---- Native Win32 COM definitions for WASAPI Process Loopback ----

if IS_WIN32 and comtypes is not None:
    IID_IAudioClient = GUID("{1CB9AD4C-DBFA-4c32-B178-C2F568A703B2}")
    IID_IAudioCaptureClient = GUID("{C8ADBD64-E71E-48a0-A4DE-185C395CD317}")
    IID_IActivateAudioInterfaceAsyncOperation = GUID("{72A22D78-CDE4-431D-B8CC-843A71199B6D}")
    IID_IActivateAudioInterfaceCompletionHandler = GUID("{41D949AB-9862-444A-80F6-C261334DA5EB}")
    IID_IAgileObject = GUID("{94EA2B94-E9CC-49E0-C0FF-EE64CA8F5B90}")

    AUDCLNT_SHAREMODE_SHARED = 0
    AUDCLNT_STREAMFLAGS_LOOPBACK = 0x00020000
    AUDCLNT_STREAMFLAGS_AUTOCONVERTPCM = 0x80000000
    AUDCLNT_STREAMFLAGS_SRC_DEFAULT_QUALITY = 0x08000000
    AUDCLNT_BUFFERFLAGS_SILENT = 0x00000002
    AUDIOCLIENT_ACTIVATION_TYPE_PROCESS_LOOPBACK = 1
    PROCESS_LOOPBACK_MODE_INCLUDE_TARGET_PROCESS_TREE = 0
    VT_BLOB = 65
    VIRTUAL_AUDIO_DEVICE_PROCESS_LOOPBACK = "VAD\\Process_Loopback"

    class _WAVEFORMATEX(ctypes.Structure):
        _pack_ = 1
        _fields_ = [
            ("wFormatTag", wintypes.WORD),
            ("nChannels", wintypes.WORD),
            ("nSamplesPerSec", wintypes.DWORD),
            ("nAvgBytesPerSec", wintypes.DWORD),
            ("nBlockAlign", wintypes.WORD),
            ("wBitsPerSample", wintypes.WORD),
            ("cbSize", wintypes.WORD),
        ]

    class _IAudioClient(IUnknown):
        _iid_ = IID_IAudioClient
        _methods_ = [
            COMMETHOD(
                [],
                HRESULT,
                "Initialize",
                (["in"], wintypes.DWORD, "ShareMode"),
                (["in"], wintypes.DWORD, "StreamFlags"),
                (["in"], ctypes.c_longlong, "hnsBufferDuration"),
                (["in"], ctypes.c_longlong, "hnsPeriodicity"),
                (["in"], ctypes.POINTER(_WAVEFORMATEX), "pFormat"),
                (["in"], ctypes.POINTER(GUID), "AudioSessionGuid"),
            ),
            COMMETHOD([], HRESULT, "GetBufferSize", (["out"], ctypes.POINTER(wintypes.UINT), "pNumBufferFrames")),
            COMMETHOD([], HRESULT, "GetStreamLatency", (["out"], ctypes.POINTER(ctypes.c_longlong), "phnsLatency")),
            COMMETHOD([], HRESULT, "GetCurrentPadding", (["out"], ctypes.POINTER(wintypes.UINT), "pNumPaddingFrames")),
            COMMETHOD(
                [],
                HRESULT,
                "IsFormatSupported",
                (["in"], wintypes.DWORD, "ShareMode"),
                (["in"], ctypes.POINTER(_WAVEFORMATEX), "pFormat"),
                (["out"], ctypes.POINTER(ctypes.POINTER(_WAVEFORMATEX)), "ppClosestMatch"),
            ),
            COMMETHOD(
                [], HRESULT, "GetMixFormat", (["out"], ctypes.POINTER(ctypes.POINTER(_WAVEFORMATEX)), "ppDeviceFormat")
            ),
            COMMETHOD(
                [],
                HRESULT,
                "GetDevicePeriod",
                (["out"], ctypes.POINTER(ctypes.c_longlong), "phnsDefaultDevicePeriod"),
                (["out"], ctypes.POINTER(ctypes.c_longlong), "phnsMinimumDevicePeriod"),
            ),
            COMMETHOD([], HRESULT, "Start"),
            COMMETHOD([], HRESULT, "Stop"),
            COMMETHOD([], HRESULT, "Reset"),
            COMMETHOD([], HRESULT, "SetEventHandle", (["in"], wintypes.HANDLE, "eventHandle")),
            COMMETHOD(
                [],
                HRESULT,
                "GetService",
                (["in"], ctypes.POINTER(GUID), "riid"),
                (["out"], ctypes.POINTER(ctypes.POINTER(IUnknown)), "ppv"),
            ),
        ]

    class _IAudioCaptureClient(IUnknown):
        _iid_ = IID_IAudioCaptureClient
        _methods_ = [
            COMMETHOD(
                [],
                HRESULT,
                "GetBuffer",
                (["out"], ctypes.POINTER(ctypes.POINTER(ctypes.c_ubyte)), "ppData"),
                (["out"], ctypes.POINTER(wintypes.UINT), "pNumFramesToRead"),
                (["out"], ctypes.POINTER(wintypes.DWORD), "pdwFlags"),
                (["out"], ctypes.POINTER(ctypes.c_ulonglong), "pu64DevicePosition"),
                (["out"], ctypes.POINTER(ctypes.c_ulonglong), "pu64QPCPosition"),
            ),
            COMMETHOD([], HRESULT, "ReleaseBuffer", (["in"], wintypes.UINT, "NumFramesRead")),
            COMMETHOD(
                [], HRESULT, "GetNextPacketSize", (["out"], ctypes.POINTER(wintypes.UINT), "pNumFramesInNextPacket")
            ),
        ]

    class _IActivateAudioInterfaceAsyncOperation(IUnknown):
        _iid_ = IID_IActivateAudioInterfaceAsyncOperation
        _methods_ = [
            COMMETHOD(
                [],
                HRESULT,
                "GetActivateResult",
                (["out"], ctypes.POINTER(HRESULT), "activateResult"),
                (["out"], ctypes.POINTER(ctypes.POINTER(IUnknown)), "activatedInterface"),
            ),
        ]

    class _IAgileObject(IUnknown):
        _iid_ = IID_IAgileObject
        _methods_: ClassVar[List[Any]] = []

    class _IActivateAudioInterfaceCompletionHandler(IUnknown):
        _iid_ = IID_IActivateAudioInterfaceCompletionHandler
        _methods_ = [
            COMMETHOD(
                [],
                HRESULT,
                "ActivateCompleted",
                (["in"], ctypes.POINTER(_IActivateAudioInterfaceAsyncOperation), "activateOperation"),
            ),
        ]

    class _CompletionHandler(comtypes.COMObject):
        _com_interfaces_ = [_IActivateAudioInterfaceCompletionHandler, _IAgileObject]

        def __init__(self) -> None:
            super().__init__()
            self.done = threading.Event()
            self.activate_hr: int = -1
            self.client_unk = None

        def ActivateCompleted(self, this, op):
            try:
                hr, unk = op.GetActivateResult()
                self.activate_hr = int(hr)
                self.client_unk = unk
            except Exception:
                self.activate_hr = -1
            finally:
                self.done.set()
            return 0

    class _AUDIOCLIENT_PROCESS_LOOPBACK_PARAMS(ctypes.Structure):
        _fields_ = [("TargetProcessId", wintypes.DWORD), ("ProcessLoopbackMode", wintypes.DWORD)]

    class _AUDIOCLIENT_ACTIVATION_PARAMS(ctypes.Structure):
        _fields_ = [
            ("ActivationType", wintypes.DWORD),
            ("ProcessLoopbackParams", _AUDIOCLIENT_PROCESS_LOOPBACK_PARAMS),
        ]

    class _BLOB(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.ULONG), ("pBlobData", ctypes.c_void_p)]

    class _PROPVARIANT(ctypes.Structure):
        _fields_ = [
            ("vt", wintypes.WORD),
            ("wReserved1", wintypes.WORD),
            ("wReserved2", wintypes.WORD),
            ("wReserved3", wintypes.WORD),
            ("blob", _BLOB),
        ]

    _mmdevapi = ctypes.OleDLL("mmdevapi")
    _mmdevapi.ActivateAudioInterfaceAsync.argtypes = [
        wintypes.LPCWSTR,
        ctypes.POINTER(GUID),
        ctypes.POINTER(_PROPVARIANT),
        ctypes.POINTER(_IActivateAudioInterfaceCompletionHandler),
        ctypes.POINTER(ctypes.POINTER(_IActivateAudioInterfaceAsyncOperation)),
    ]
    _mmdevapi.ActivateAudioInterfaceAsync.restype = HRESULT


class ProcessLoopbackCapture:
    """Captures isolated real-time 48 kHz mono float32 PCM from a single Windows application tree."""

    SAMPLE_RATE = 48000
    CHANNELS = 2

    def __init__(self, target_pid: int, fft_size: int = 2048) -> None:
        self.target_pid = int(target_pid)
        self.fft_size = int(fft_size)
        self._lock = threading.Lock()
        self._ring = np.zeros(self.fft_size, dtype=np.float32)
        self._last_packet_time: float = 0.0
        self._stop_event = threading.Event()
        self._ready_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self.started: bool = False
        self.error_message: str = ""

    def start(self, timeout: float = 2.5) -> bool:
        if not IS_WIN32 or comtypes is None:
            self.error_message = t("err_wasapi_unavailable")
            return False
        self._stop_event.clear()
        self._ready_event.clear()
        self._thread = threading.Thread(target=self._run_capture, name=f"ProcLoopback-{self.target_pid}", daemon=True)
        self._thread.start()
        self._ready_event.wait(timeout)
        return self.started

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=1.0)
        self._thread = None
        self.started = False

    def read_ring(self) -> Tuple[np.ndarray, float]:
        with self._lock:
            return self._ring.copy(), self._last_packet_time

    def _push_samples(self, mono: np.ndarray) -> None:
        n = len(mono)
        if n <= 0:
            return
        with self._lock:
            if n >= self.fft_size:
                self._ring[:] = mono[-self.fft_size :]
            else:
                self._ring[:-n] = self._ring[n:]
                self._ring[-n:] = mono
            self._last_packet_time = time.perf_counter()

    def _run_capture(self) -> None:
        ole32 = ctypes.OleDLL("ole32")
        co_inited = False
        audio_client = None
        try:
            ole32.CoInitializeEx(None, 0)  # COINIT_MULTITHREADED
            co_inited = True

            params = _AUDIOCLIENT_ACTIVATION_PARAMS(
                AUDIOCLIENT_ACTIVATION_TYPE_PROCESS_LOOPBACK,
                _AUDIOCLIENT_PROCESS_LOOPBACK_PARAMS(
                    self.target_pid,
                    PROCESS_LOOPBACK_MODE_INCLUDE_TARGET_PROCESS_TREE,
                ),
            )
            pv = _PROPVARIANT()
            pv.vt = VT_BLOB
            pv.blob.cbSize = ctypes.sizeof(params)
            pv.blob.pBlobData = ctypes.addressof(params)

            handler = _CompletionHandler()
            op_ptr = ctypes.POINTER(_IActivateAudioInterfaceAsyncOperation)()
            _mmdevapi.ActivateAudioInterfaceAsync(
                VIRTUAL_AUDIO_DEVICE_PROCESS_LOOPBACK,
                ctypes.byref(IID_IAudioClient),
                ctypes.byref(pv),
                handler.QueryInterface(_IActivateAudioInterfaceCompletionHandler),
                ctypes.byref(op_ptr),
            )

            if not handler.done.wait(2.2) or handler.activate_hr != 0 or handler.client_unk is None:
                self.error_message = t("err_loopback_unavailable", pid=self.target_pid, hr=handler.activate_hr)
                self._ready_event.set()
                return

            audio_client = handler.client_unk.QueryInterface(_IAudioClient)
            wfx = _WAVEFORMATEX()
            wfx.wFormatTag = 3  # WAVE_FORMAT_IEEE_FLOAT
            wfx.nChannels = self.CHANNELS
            wfx.nSamplesPerSec = self.SAMPLE_RATE
            wfx.wBitsPerSample = 32
            wfx.nBlockAlign = self.CHANNELS * 4
            wfx.nAvgBytesPerSec = self.SAMPLE_RATE * wfx.nBlockAlign
            wfx.cbSize = 0

            flags = (
                AUDCLNT_STREAMFLAGS_LOOPBACK
                | AUDCLNT_STREAMFLAGS_AUTOCONVERTPCM
                | AUDCLNT_STREAMFLAGS_SRC_DEFAULT_QUALITY
            )
            audio_client.Initialize(AUDCLNT_SHAREMODE_SHARED, flags, 2_000_000, 0, ctypes.byref(wfx), None)
            cap_unk = audio_client.GetService(ctypes.byref(IID_IAudioCaptureClient))
            capture_client = cap_unk.QueryInterface(_IAudioCaptureClient)
            audio_client.Start()

            self.started = True
            self._ready_event.set()

            while not self._stop_event.is_set():
                try:
                    pkt_frames = capture_client.GetNextPacketSize()
                except Exception:
                    break

                if pkt_frames == 0:
                    time.sleep(0.006)
                    continue

                while pkt_frames > 0 and not self._stop_event.is_set():
                    data_ptr, num_frames, pkt_flags, _, _ = capture_client.GetBuffer()
                    try:
                        if num_frames > 0:
                            if pkt_flags & AUDCLNT_BUFFERFLAGS_SILENT:
                                mono = np.zeros(num_frames, dtype=np.float32)
                            else:
                                raw_buf = (ctypes.c_float * (num_frames * self.CHANNELS)).from_address(
                                    ctypes.addressof(data_ptr.contents)
                                )
                                stereo = np.ctypeslib.as_array(raw_buf).reshape(num_frames, self.CHANNELS)
                                mono = stereo.mean(axis=1).astype(np.float32, copy=True)
                            self._push_samples(mono)
                    finally:
                        capture_client.ReleaseBuffer(num_frames)
                    pkt_frames = capture_client.GetNextPacketSize()

        except Exception as exc:
            self.error_message = t("err_loopback_error", pid=self.target_pid, error=exc)
            self._ready_event.set()
        finally:
            if audio_client is not None:
                try:
                    audio_client.Stop()
                except Exception:
                    logger.debug("Error stopping WASAPI process loopback client", exc_info=True)
            if co_inited:
                try:
                    ole32.CoUninitialize()
                except Exception:
                    logger.debug("Error uninitializing COM in process loopback thread", exc_info=True)
            self.started = False
