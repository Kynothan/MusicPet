"""Windows Taskbar / Start Menu Jump List integration (`ICustomDestinationList`).

Populates the native right-click menu on the Windows taskbar tile & Start tile
with localized MusicPet options (Show Stage, Settings, Desktop Mode, Click-Through,
OBS Mode, Demo Mode, Recenter, Updates, Quit) and crisp themed icons.

Pure Python (`comtypes` + `ctypes` + `Pillow`, all already in requirements.txt).
All COM commits run on a single serialized background thread so the Pygame render
loop never stutters when toggling modes.
"""

from __future__ import annotations

import ctypes
import os
import sys
import threading
from ctypes import wintypes
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .i18n import get_language, t
from .logging_setup import get_logger
from .paths import get_assets_dir, is_frozen
from .version import APP_NAME, APP_USER_MODEL_ID, APP_VERSION

IS_WIN32 = sys.platform == "win32"
logger = get_logger("jump_list")

SW_SHOWMINNOACTIVE = 7
VT_BOOL = 11
VT_LPWSTR = 31
VARIANT_TRUE = -1

_ICON_CACHE_VERSION = "v1"

if IS_WIN32:
    import comtypes
    from comtypes import COMMETHOD, GUID, HRESULT, IUnknown

    CLSID_DestinationList = GUID("{77f10cf0-3db5-4966-b520-b7c54fd35ed6}")
    CLSID_EnumerableObjectCollection = GUID("{2d3468c1-36a7-43b6-ac24-d3f02fd9607a}")
    CLSID_ShellLink = GUID("{00021401-0000-0000-C000-000000000046}")

    class _PROPERTYKEY(ctypes.Structure):
        _fields_ = [
            ("fmtid", GUID),
            ("pid", wintypes.DWORD),
        ]

    class _PROPVARIANT_UNION(ctypes.Union):
        _fields_ = [
            ("boolVal", ctypes.c_short),
            ("pwszVal", wintypes.LPCWSTR),
            ("_pad", ctypes.c_void_p * 2),
        ]

    class _PROPVARIANT(ctypes.Structure):
        _fields_ = [
            ("vt", wintypes.WORD),
            ("wReserved1", wintypes.WORD),
            ("wReserved2", wintypes.WORD),
            ("wReserved3", wintypes.WORD),
            ("data", _PROPVARIANT_UNION),
        ]

    PKEY_Title = _PROPERTYKEY(GUID("{F29F85E0-4FF9-1068-AB91-08002B27B3D9}"), 2)
    PKEY_AppUserModel_RelaunchCommand = _PROPERTYKEY(GUID("{9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3}"), 2)
    PKEY_AppUserModel_RelaunchIconResource = _PROPERTYKEY(GUID("{9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3}"), 3)
    PKEY_AppUserModel_RelaunchDisplayNameResource = _PROPERTYKEY(GUID("{9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3}"), 4)
    PKEY_AppUserModel_ID = _PROPERTYKEY(GUID("{9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3}"), 5)
    PKEY_AppUserModel_IsDestListSeparator = _PROPERTYKEY(GUID("{9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3}"), 6)

    class IObjectArray(IUnknown):
        _iid_ = GUID("{92ca9dcd-5622-4bba-a805-5e9f541bd8c9}")
        _methods_ = [
            COMMETHOD([], HRESULT, "GetCount", (["out"], ctypes.POINTER(wintypes.UINT), "pcObjects")),
            COMMETHOD(
                [],
                HRESULT,
                "GetAt",
                (["in"], wintypes.UINT, "uiIndex"),
                (["in"], ctypes.POINTER(GUID), "riid"),
                (["out"], ctypes.POINTER(ctypes.c_void_p), "ppv"),
            ),
        ]

    class IObjectCollection(IObjectArray):
        _iid_ = GUID("{5632b1a4-e38a-400a-928a-d4cd63230295}")
        _methods_ = [
            COMMETHOD([], HRESULT, "AddObject", (["in"], ctypes.POINTER(IUnknown), "punk")),
            COMMETHOD([], HRESULT, "AddFromArray", (["in"], ctypes.POINTER(IObjectArray), "poaSource")),
            COMMETHOD([], HRESULT, "RemoveObjectAt", (["in"], wintypes.UINT, "uiIndex")),
            COMMETHOD([], HRESULT, "Clear"),
        ]

    class ICustomDestinationList(IUnknown):
        _iid_ = GUID("{6332debf-87b5-4670-90c0-5e57b408a49e}")
        _methods_ = [
            COMMETHOD([], HRESULT, "SetAppID", (["in"], wintypes.LPCWSTR, "pszAppID")),
            COMMETHOD(
                [],
                HRESULT,
                "BeginList",
                (["out"], ctypes.POINTER(wintypes.UINT), "pcMinSlots"),
                (["in"], ctypes.POINTER(GUID), "riid"),
                (["out"], ctypes.POINTER(ctypes.POINTER(IObjectArray)), "ppv"),
            ),
            COMMETHOD(
                [],
                HRESULT,
                "AppendCategory",
                (["in"], wintypes.LPCWSTR, "pszCategory"),
                (["in"], ctypes.POINTER(IObjectArray), "poa"),
            ),
            COMMETHOD([], HRESULT, "AppendKnownCategory", (["in"], ctypes.c_int, "category")),
            COMMETHOD([], HRESULT, "AddUserTasks", (["in"], ctypes.POINTER(IObjectArray), "poa")),
            COMMETHOD([], HRESULT, "CommitList"),
            COMMETHOD(
                [],
                HRESULT,
                "GetRemovedDestinations",
                (["in"], ctypes.POINTER(GUID), "riid"),
                (["out"], ctypes.POINTER(ctypes.POINTER(IObjectArray)), "ppv"),
            ),
            COMMETHOD([], HRESULT, "DeleteList", (["in"], wintypes.LPCWSTR, "pszAppID")),
            COMMETHOD([], HRESULT, "AbortList"),
        ]

    class IShellLinkW(IUnknown):
        _iid_ = GUID("{000214F9-0000-0000-C000-000000000046}")
        _methods_ = [
            COMMETHOD(
                [],
                HRESULT,
                "GetPath",
                (["out"], wintypes.LPWSTR, "pszFile"),
                (["in"], ctypes.c_int, "cch"),
                (["in"], ctypes.c_void_p, "pfd"),
                (["in"], wintypes.DWORD, "fFlags"),
            ),
            COMMETHOD([], HRESULT, "GetIDList", (["out"], ctypes.POINTER(ctypes.c_void_p), "ppidl")),
            COMMETHOD([], HRESULT, "SetIDList", (["in"], ctypes.c_void_p, "pidl")),
            COMMETHOD(
                [],
                HRESULT,
                "GetDescription",
                (["out"], wintypes.LPWSTR, "pszName"),
                (["in"], ctypes.c_int, "cch"),
            ),
            COMMETHOD([], HRESULT, "SetDescription", (["in"], wintypes.LPCWSTR, "pszName")),
            COMMETHOD(
                [],
                HRESULT,
                "GetWorkingDirectory",
                (["out"], wintypes.LPWSTR, "pszDir"),
                (["in"], ctypes.c_int, "cch"),
            ),
            COMMETHOD([], HRESULT, "SetWorkingDirectory", (["in"], wintypes.LPCWSTR, "pszDir")),
            COMMETHOD(
                [],
                HRESULT,
                "GetArguments",
                (["out"], wintypes.LPWSTR, "pszArgs"),
                (["in"], ctypes.c_int, "cch"),
            ),
            COMMETHOD([], HRESULT, "SetArguments", (["in"], wintypes.LPCWSTR, "pszArgs")),
            COMMETHOD([], HRESULT, "GetHotkey", (["out"], ctypes.POINTER(wintypes.WORD), "pwHotkey")),
            COMMETHOD([], HRESULT, "SetHotkey", (["in"], wintypes.WORD, "wHotkey")),
            COMMETHOD([], HRESULT, "GetShowCmd", (["out"], ctypes.POINTER(ctypes.c_int), "piShowCmd")),
            COMMETHOD([], HRESULT, "SetShowCmd", (["in"], ctypes.c_int, "iShowCmd")),
            COMMETHOD(
                [],
                HRESULT,
                "GetIconLocation",
                (["out"], wintypes.LPWSTR, "pszIconPath"),
                (["in"], ctypes.c_int, "cch"),
                (["out"], ctypes.POINTER(ctypes.c_int), "piIcon"),
            ),
            COMMETHOD(
                [],
                HRESULT,
                "SetIconLocation",
                (["in"], wintypes.LPCWSTR, "pszIconPath"),
                (["in"], ctypes.c_int, "iIcon"),
            ),
            COMMETHOD(
                [],
                HRESULT,
                "SetRelativePath",
                (["in"], wintypes.LPCWSTR, "pszPathRel"),
                (["in"], wintypes.DWORD, "dwReserved"),
            ),
            COMMETHOD(
                [],
                HRESULT,
                "Resolve",
                (["in"], wintypes.HWND, "hwnd"),
                (["in"], wintypes.DWORD, "fFlags"),
            ),
            COMMETHOD([], HRESULT, "SetPath", (["in"], wintypes.LPCWSTR, "pszFile")),
        ]

    class IPropertyStore(IUnknown):
        _iid_ = GUID("{886d8eeb-8cf2-4446-8d02-cdba1dbdcf99}")
        _methods_ = [
            COMMETHOD([], HRESULT, "GetCount", (["out"], ctypes.POINTER(wintypes.DWORD), "cProps")),
            COMMETHOD(
                [],
                HRESULT,
                "GetAt",
                (["in"], wintypes.DWORD, "iProp"),
                (["out"], ctypes.POINTER(_PROPERTYKEY), "pkey"),
            ),
            COMMETHOD(
                [],
                HRESULT,
                "GetValue",
                (["in"], ctypes.POINTER(_PROPERTYKEY), "key"),
                (["out"], ctypes.POINTER(_PROPVARIANT), "pv"),
            ),
            COMMETHOD(
                [],
                HRESULT,
                "SetValue",
                (["in"], ctypes.POINTER(_PROPERTYKEY), "key"),
                (["in"], ctypes.POINTER(_PROPVARIANT), "propvar"),
            ),
            COMMETHOD([], HRESULT, "Commit"),
        ]

    _shell32 = ctypes.WinDLL("shell32", use_last_error=True)
    _shell32.SHGetPropertyStoreForWindow.argtypes = [
        wintypes.HWND,
        ctypes.POINTER(GUID),
        ctypes.POINTER(ctypes.POINTER(IPropertyStore)),
    ]
    _shell32.SHGetPropertyStoreForWindow.restype = HRESULT


def _get_launch_command() -> Tuple[str, str, str]:
    """Return `(executable_path, base_args, working_dir)` for relaunching MusicPet silently."""
    if is_frozen():
        exe = str(Path(sys.executable).resolve())
        return (exe, "", str(Path(exe).parent))

    py_exe = Path(sys.executable).resolve()
    pyw = py_exe.with_name("pythonw.exe")
    launcher = str(pyw if pyw.exists() else py_exe)
    main_script = str((Path(__file__).resolve().parent.parent / "main.py").resolve())
    return (launcher, f'"{main_script}"', str(Path(main_script).parent))


def _get_app_icon_location() -> Tuple[str, int]:
    """Return `(icon_path, icon_index)` pointing to MusicPet's primary icon."""
    if is_frozen():
        return (str(Path(sys.executable).resolve()), 0)
    ico = get_assets_dir() / "musicpet.ico"
    if ico.exists():
        return (str(ico.resolve()), 0)
    return (str(Path(sys.executable).resolve()), 0)


def _get_jumplist_icon_dir() -> Path:
    """Return a persistent per-user cache folder for Jump List action `.ico` files."""
    base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
    d = base / APP_NAME / "jumplist_icons"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _draw_active_dot(draw: Any, color: Tuple[int, int, int, int] = (52, 232, 134, 255)) -> None:
    """Draw a crisp active-state badge in the bottom-right corner of a 64x64 icon canvas."""
    draw.ellipse((38, 38, 62, 62), fill=(18, 22, 36, 255))
    draw.ellipse((42, 42, 58, 58), fill=color)


def _ensure_action_icons() -> Dict[str, str]:
    """Generate and cache crisp multi-DPI `.ico` files for Jump List actions via Pillow."""
    icons: Dict[str, str] = {}
    if not IS_WIN32:
        return icons
    try:
        from PIL import Image, ImageDraw
    except Exception:
        return icons

    try:
        cache_dir = _get_jumplist_icon_dir()
    except Exception:
        return icons

    def _save_icon(name: str, draw_fn) -> str:
        path = cache_dir / f"{name}_{_ICON_CACHE_VERSION}.ico"
        if path.exists():
            return str(path)
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw_fn(draw)
        # Multi-size ICO (16, 24, 32, 48) for crisp Windows 10/11 Jump List DPI scaling
        sizes = [(16, 16), (24, 24), (32, 32), (48, 48)]
        img.save(path, format="ICO", sizes=sizes)
        return str(path)

    cyan = (78, 214, 255, 255)
    pink = (244, 108, 198, 255)
    green = (58, 216, 132, 255)
    amber = (255, 196, 74, 255)
    violet = (176, 136, 255, 255)
    coral = (242, 92, 108, 255)
    dark_bg = (24, 28, 48, 235)

    def _draw_settings(d) -> None:
        d.rounded_rectangle((6, 6, 58, 58), radius=14, fill=dark_bg, outline=cyan, width=3)
        # Gear teeth
        for cx, cy in [(32, 16), (32, 48), (16, 32), (48, 32), (21, 21), (43, 21), (21, 43), (43, 43)]:
            d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=cyan)
        d.ellipse((20, 20, 44, 44), fill=cyan)
        d.ellipse((26, 26, 38, 38), fill=dark_bg)

    def _make_bureau(active: bool):
        def _fn(d) -> None:
            col = green if active else cyan
            d.rounded_rectangle((6, 10, 58, 46), radius=8, fill=dark_bg, outline=col, width=4)
            d.line((22, 54, 42, 54), fill=col, width=5)
            d.line((32, 46, 32, 54), fill=col, width=5)
            # Cute floating pet silhouette inside monitor
            d.ellipse((23, 21, 41, 37), fill=col)
            if active:
                _draw_active_dot(d, green)

        return _fn

    def _make_click_through(active: bool):
        def _fn(d) -> None:
            col = pink if active else (196, 184, 255, 255)
            d.rounded_rectangle((6, 6, 58, 58), radius=14, fill=dark_bg, outline=col, width=3)
            # Cursor arrow
            d.polygon([(20, 16), (20, 46), (29, 38), (37, 48), (42, 44), (34, 34), (45, 34)], fill=col)
            if active:
                _draw_active_dot(d, pink)

        return _fn

    def _make_obs(active: bool):
        def _fn(d) -> None:
            col = green if active else (120, 224, 164, 255)
            d.rounded_rectangle((6, 6, 58, 58), radius=14, fill=dark_bg, outline=col, width=3)
            d.ellipse((18, 18, 46, 46), outline=col, width=4)
            d.ellipse((25, 25, 39, 39), fill=col)
            if active:
                _draw_active_dot(d, green)

        return _fn

    def _make_demo(active: bool):
        def _fn(d) -> None:
            col = pink if active else amber
            d.rounded_rectangle((6, 6, 58, 58), radius=14, fill=dark_bg, outline=col, width=3)
            # Music eighth note
            d.ellipse((17, 36, 31, 48), fill=col)
            d.ellipse((35, 32, 49, 44), fill=col)
            d.line((29, 41, 29, 20), fill=col, width=4)
            d.line((47, 37, 47, 16), fill=col, width=4)
            d.line((27, 20, 49, 16), fill=col, width=5)
            if active:
                _draw_active_dot(d, pink)

        return _fn

    def _draw_recenter(d) -> None:
        d.rounded_rectangle((6, 6, 58, 58), radius=14, fill=dark_bg, outline=violet, width=3)
        d.ellipse((19, 19, 45, 45), outline=violet, width=4)
        d.ellipse((28, 28, 36, 36), fill=violet)
        d.line((32, 12, 32, 20), fill=violet, width=4)
        d.line((32, 44, 32, 52), fill=violet, width=4)
        d.line((12, 32, 20, 32), fill=violet, width=4)
        d.line((44, 32, 52, 32), fill=violet, width=4)

    def _make_update(avail: bool):
        def _fn(d) -> None:
            col = green if avail else cyan
            d.rounded_rectangle((6, 6, 58, 58), radius=14, fill=dark_bg, outline=col, width=3)
            # Downward arrow + tray
            d.line((32, 16, 32, 39), fill=col, width=5)
            d.polygon([(21, 31), (43, 31), (32, 44)], fill=col)
            d.line((18, 48, 46, 48), fill=col, width=4)
            if avail:
                _draw_active_dot(d, green)

        return _fn

    def _draw_quit(d) -> None:
        d.rounded_rectangle((6, 6, 58, 58), radius=14, fill=dark_bg, outline=coral, width=3)
        d.line((21, 21, 43, 43), fill=coral, width=6)
        d.line((43, 21, 21, 43), fill=coral, width=6)

    specs = {
        "settings": _draw_settings,
        "bureau": _make_bureau(False),
        "bureau_on": _make_bureau(True),
        "click_through": _make_click_through(False),
        "click_through_on": _make_click_through(True),
        "obs": _make_obs(False),
        "obs_on": _make_obs(True),
        "demo": _make_demo(False),
        "demo_on": _make_demo(True),
        "recenter": _draw_recenter,
        "update": _make_update(False),
        "update_avail": _make_update(True),
        "quit": _draw_quit,
    }
    for key, fn in specs.items():
        try:
            icons[key] = _save_icon(key, fn)
        except Exception:
            logger.debug("Failed to generate jump list icon %s", key, exc_info=True)
    return icons


def _set_prop_str(store: Any, key: Any, value: str) -> None:
    pv = _PROPVARIANT()
    pv.vt = VT_LPWSTR
    pv.data.pwszVal = value
    store.SetValue(ctypes.byref(key), ctypes.byref(pv))


def _set_prop_bool(store: Any, key: Any, value: bool) -> None:
    pv = _PROPVARIANT()
    pv.vt = VT_BOOL
    pv.data.boolVal = VARIANT_TRUE if value else 0
    store.SetValue(ctypes.byref(key), ctypes.byref(pv))


def apply_window_taskbar_properties(hwnd: int) -> bool:
    """Bind AUMID + clean MusicPet relaunch metadata onto a Win32 window's property store.

    Ensures both frozen `.exe` and dev `python main.py` windows group under the MusicPet
    taskbar tile with the right name, icon, and Jump List even when pinned to the taskbar.
    """
    if not IS_WIN32 or not hwnd:
        return False
    try:
        comtypes.CoInitialize()
    except Exception:
        logger.debug("COM already initialized on thread when applying taskbar properties")
    try:
        store_ptr = ctypes.POINTER(IPropertyStore)()
        hr = _shell32.SHGetPropertyStoreForWindow(
            wintypes.HWND(hwnd),
            ctypes.byref(IPropertyStore._iid_),
            ctypes.byref(store_ptr),
        )
        if hr < 0 or not store_ptr:
            return False

        exe, base_args, _ = _get_launch_command()
        relaunch_cmd = f'"{exe}" {base_args}'.strip() if base_args else f'"{exe}"'
        icon_path, icon_idx = _get_app_icon_location()

        _set_prop_str(store_ptr, PKEY_AppUserModel_ID, APP_USER_MODEL_ID)
        _set_prop_str(store_ptr, PKEY_AppUserModel_RelaunchCommand, relaunch_cmd)
        _set_prop_str(store_ptr, PKEY_AppUserModel_RelaunchDisplayNameResource, APP_NAME)
        _set_prop_str(store_ptr, PKEY_AppUserModel_RelaunchIconResource, f"{icon_path},{icon_idx}")
        return True
    except Exception:
        return False


def _create_task_link(
    title: str,
    action: str,
    description: str,
    icon_path: str,
    icon_index: int = 0,
) -> Any:
    exe, base_args, work_dir = _get_launch_command()
    args = f"{base_args} --action {action}".strip() if base_args else f"--action {action}"

    link: Any = comtypes.CoCreateInstance(CLSID_ShellLink, interface=IShellLinkW)
    link.SetPath(exe)
    link.SetArguments(args)
    link.SetWorkingDirectory(work_dir)
    link.SetDescription(description or title)
    link.SetShowCmd(SW_SHOWMINNOACTIVE)
    if icon_path:
        link.SetIconLocation(icon_path, icon_index)

    prop_store: Any = link.QueryInterface(IPropertyStore)
    _set_prop_str(prop_store, PKEY_Title, title)
    prop_store.Commit()
    return link


def _create_separator_link() -> Any:
    link: Any = comtypes.CoCreateInstance(CLSID_ShellLink, interface=IShellLinkW)
    prop_store: Any = link.QueryInterface(IPropertyStore)
    _set_prop_bool(prop_store, PKEY_AppUserModel_IsDestListSeparator, True)
    prop_store.Commit()
    return link


def _build_task_specs(
    state: Dict[str, Any],
    running: bool,
    icons: Dict[str, str],
) -> List[Optional[Tuple[str, str, str, str, int]]]:
    """Build up to 10 Jump List task entries (`None` represents a separator)."""
    in_bureau = running and bool(state.get("transparent_mode", False))
    click_through = running and bool(state.get("click_through", False))
    obs_mode = running and bool(state.get("obs_mode", False))
    demo_mode = running and bool(state.get("demo_mode", False))
    update_ver = str(state.get("update_version") or "") if running else ""

    app_icon_path, app_icon_idx = _get_app_icon_location()

    def _ico(key: str) -> Tuple[str, int]:
        p = icons.get(key)
        return (p, 0) if p else (app_icon_path, app_icon_idx)

    def _lbl(key: str, active: bool = False) -> str:
        base = t(key)
        return f"✓ {base}" if active else base

    upd_label = t("tray_update_avail", ver=update_ver) if update_ver else t("tray_check_updates", ver=APP_VERSION)

    items: List[Optional[Tuple[str, str, str, str, int]]] = [
        (t("tray_show_stage"), "show_stage", t("tray_show_stage"), app_icon_path, app_icon_idx),
        (t("tray_settings"), "open_settings", t("tray_settings"), *_ico("settings")),
        (
            _lbl("tray_toggle_bureau", in_bureau),
            "toggle_bureau",
            t("tray_toggle_bureau"),
            *_ico("bureau_on" if in_bureau else "bureau"),
        ),
        (
            _lbl("tray_click_through", click_through),
            "toggle_click_through",
            t("tray_click_through"),
            *_ico("click_through_on" if click_through else "click_through"),
        ),
        (_lbl("tray_obs", obs_mode), "toggle_obs", t("tray_obs"), *_ico("obs_on" if obs_mode else "obs")),
        (_lbl("tray_demo", demo_mode), "toggle_demo", t("tray_demo"), *_ico("demo_on" if demo_mode else "demo")),
        (t("tray_recenter"), "recenter", t("tray_recenter"), *_ico("recenter")),
        None,  # separator
        (upd_label, "update_action", upd_label, *_ico("update_avail" if update_ver else "update")),
    ]
    if running:
        items.append((t("tray_quit"), "quit", t("tray_quit"), *_ico("quit")))
    return items


def commit_jump_list(
    state: Dict[str, Any],
    running: bool = True,
    icons: Optional[Dict[str, str]] = None,
) -> bool:
    """Commit MusicPet's Jump List tasks to Windows Shell (`ICustomDestinationList`)."""
    if not IS_WIN32:
        return False
    icon_map = icons if icons is not None else _ensure_action_icons()
    cdl: Any = None
    began = False
    try:
        cdl = comtypes.CoCreateInstance(CLSID_DestinationList, interface=ICustomDestinationList)
        cdl.SetAppID(APP_USER_MODEL_ID)
        _slots, _removed = cdl.BeginList(ctypes.byref(IObjectArray._iid_))
        began = True

        collection: Any = comtypes.CoCreateInstance(CLSID_EnumerableObjectCollection, interface=IObjectCollection)
        for spec in _build_task_specs(state, running=running, icons=icon_map):
            if spec is None:
                collection.AddObject(_create_separator_link())
            else:
                title, action, desc, ico_path, ico_idx = spec
                collection.AddObject(_create_task_link(title, action, desc, ico_path, ico_idx))

        tasks_array = collection.QueryInterface(IObjectArray)
        cdl.AddUserTasks(tasks_array)
        cdl.CommitList()
        began = False
        return True
    except Exception:
        logger.warning("Failed to commit Windows Jump List", exc_info=True)
        if cdl is not None and began:
            try:
                cdl.AbortList()
            except Exception:
                logger.debug("AbortList failed during Jump List rollback", exc_info=True)
        return False


class TaskbarJumpList:
    """Async, coalescing Windows Taskbar Jump List manager for MusicPet."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._cond = threading.Condition(self._lock)
        self._pending: Optional[Tuple[Dict[str, Any], bool]] = None
        self._last_sig: Optional[Tuple[Any, ...]] = None
        self._stop = False
        self._icons: Dict[str, str] = {}
        self._thread: Optional[threading.Thread] = None

        if IS_WIN32:
            self._thread = threading.Thread(target=self._worker_loop, name="MusicPetJumpList", daemon=True)
            self._thread.start()

    @staticmethod
    def _make_signature(state: Dict[str, Any], running: bool) -> Tuple[Any, ...]:
        return (
            get_language(),
            bool(running),
            bool(state.get("transparent_mode", False)) if running else False,
            bool(state.get("click_through", False)) if running else False,
            bool(state.get("obs_mode", False)) if running else False,
            bool(state.get("demo_mode", False)) if running else False,
            str(state.get("update_version") or "") if running else "",
        )

    def refresh(self, state: Dict[str, Any], running: bool = True, force: bool = False) -> None:
        """Schedule a non-blocking Jump List refresh when visible state or language changed."""
        if not IS_WIN32 or self._thread is None:
            return
        sig = self._make_signature(state, running)
        with self._cond:
            if not force and sig == self._last_sig:
                return
            self._last_sig = sig
            self._pending = (dict(state), bool(running))
            self._cond.notify()

    def _worker_loop(self) -> None:
        try:
            comtypes.CoInitialize()
        except Exception:
            return
        try:
            self._icons = _ensure_action_icons()
            while True:
                with self._cond:
                    while self._pending is None and not self._stop:
                        self._cond.wait(timeout=0.5)
                    item = self._pending
                    self._pending = None
                    should_stop = self._stop
                if item is not None:
                    state, running = item
                    commit_jump_list(state, running=running, icons=self._icons)
                if should_stop and self._pending is None:
                    break
        finally:
            try:
                comtypes.CoUninitialize()
            except Exception:
                logger.debug("COM uninitialize warning in Jump List worker", exc_info=True)

    def destroy(self) -> None:
        """Reset Jump List to neutral offline state (no checkmarks / no Quit) and stop worker."""
        if not IS_WIN32 or self._thread is None:
            return
        with self._cond:
            self._last_sig = None
            self._pending = ({}, False)
            self._stop = True
            self._cond.notify()
        self._thread.join(timeout=1.5)
        self._thread = None
