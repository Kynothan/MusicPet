"""Generate PyInstaller Windows VSVersionInfo file from src/version.py."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.version import APP_NAME, APP_PUBLISHER, APP_VERSION, parse_version  # noqa: E402


def build_version_info(out_path: Path) -> Path:
    v = parse_version(APP_VERSION)
    v4 = (v + (0, 0, 0, 0))[:4]
    ver_str = f"{v4[0]}.{v4[1]}.{v4[2]}.{v4[3]}"

    content = f"""# UTF-8
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={v4},
    prodvers={v4},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
        StringTable(
          '040904B0',
          [
            StringStruct('CompanyName', '{APP_PUBLISHER}'),
            StringStruct('FileDescription', '{APP_NAME} - 2D Music-Reactive Desktop Companions'),
            StringStruct('FileVersion', '{ver_str}'),
            StringStruct('InternalName', '{APP_NAME}'),
            StringStruct('OriginalFilename', '{APP_NAME}.exe'),
            StringStruct('ProductName', '{APP_NAME}'),
            StringStruct('ProductVersion', '{APP_VERSION}')
          ]
        )
      ]
    ),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(content, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    out = ROOT / "build" / "version_info.txt"
    build_version_info(out)
    print(f"Generated version info: {out} (v{APP_VERSION})")
