# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller specification for MusicPet (Windows onedir executable for Inno Setup)."""

from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules

ROOT = Path(SPECPATH).resolve().parent
ICON_PATH = ROOT / "assets" / "musicpet.ico"
VERSION_FILE = ROOT / "build" / "version_info.txt"

hiddenimports = [
    "pyaudiowpatch",
    "psutil",
    "comtypes",
    "comtypes.stream",
    "comtypes.client",
    "pycaw",
    "pycaw.pycaw",
    "PIL._tkinter_finder",
]
try:
    hiddenimports += collect_submodules("pycaw")
except Exception:
    pass

datas = [
    (str(ROOT / "assets" / "sprites"), "assets/sprites"),
    (str(ROOT / "assets" / "i18n"), "assets/i18n"),
    (str(ICON_PATH), "assets"),
    (str(ROOT / "CHANGELOG.md"), "."),
]

excludes = [
    "tkinter",
    "_tkinter",
    "tcl",
    "tk",
    "torch",
    "torchvision",
    "transformers",
    "diffusers",
    "matplotlib",
    "scipy",
    "pandas",
    "playwright",
    "pytest",
    "unittest",
    "pydoc",
    "doctest",
    "IPython",
    "jupyter",
    "notebook",
    "PyQt5",
    "PyQt6",
    "PySide6",
]

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="MusicPet",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ICON_PATH) if ICON_PATH.exists() else None,
    version=str(VERSION_FILE) if VERSION_FILE.exists() else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="MusicPet",
)
