"""Generate multi-resolution crisp pixel-art Windows .ico from neko_beats.png."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

ICON_SIZES = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def build_icon(repo_root: Path) -> Path:
    src_sheet = repo_root / "assets" / "sprites" / "neko_beats.png"
    out_ico = repo_root / "assets" / "musicpet.ico"

    sheet = Image.open(src_sheet).convert("RGBA")
    # Frame 0 is the 32x32 idle pose
    frame = sheet.crop((0, 0, 32, 32))
    # Crop transparent border slightly and center in a square 32x32 canvas for maximum icon visibility
    bbox = frame.getbbox()
    if bbox:
        cropped = frame.crop(bbox)
        side = max(cropped.width, cropped.height)
        padded = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        padded.paste(cropped, ((side - cropped.width) // 2, (side - cropped.height) // 2))
        frame = padded

    # Render crisp pixel-art 256x256 master + explicit nearest-neighbor sizes for Windows ICO
    master = frame.resize((256, 256), Image.Resampling.NEAREST)
    resized = [frame.resize(sz, Image.Resampling.NEAREST) for sz in ICON_SIZES]
    master.save(out_ico, format="ICO", sizes=ICON_SIZES, append_images=resized[:-1])
    return out_ico


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    ico = build_icon(root)
    print(f"Generated icon: {ico}")
