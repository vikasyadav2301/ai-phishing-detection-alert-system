import math
import struct
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXT_DIR = ROOT / "extension"
ICON_PATH = EXT_DIR / "icon128.png"
ZIP_PATH = ROOT / "extension-v1.0.0.zip"
EXT_FILES = [
    "manifest.json",
    "background.js",
    "content.js",
    "popup.html",
    "popup.js",
    "icon128.png",
]


def _chunk(ctype: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)


def _inside_rounded_rect(x: int, y: int, x0: int, y0: int, x1: int, y1: int, r: int) -> bool:
    if not (x0 <= x <= x1 and y0 <= y <= y1):
        return False
    dx = max(x0 + r - x, 0, x - (x1 - r))
    dy = max(y0 + r - y, 0, y - (y1 - r))
    return dx * dx + dy * dy <= r * r


def _dist_to_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy)))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def generate_icon() -> None:
    size = 128
    cx = 63.5
    raw = bytearray()

    for y in range(size):
        raw.append(0)
        for x in range(size):
            # 96x96 artwork centered with 16 px transparent padding on each side
            if not _inside_rounded_rect(x, y, 16, 16, 111, 111, 18):
                raw.extend((0, 0, 0, 0))
                continue

            color = (37, 99, 235, 255)  # Royal blue badge
            nx = abs(x - cx)
            in_shield = False
            if 34 <= y <= 60:
                in_shield = nx <= 22.0
            elif 60 < y <= 94:
                t = (y - 60) / 34.0
                in_shield = nx <= 22.0 * (1.0 - t ** 1.35)

            if in_shield:
                color = (255, 255, 255, 255)
                d1 = _dist_to_seg(x, y, 52.0, 62.0, 60.0, 71.0)
                d2 = _dist_to_seg(x, y, 60.0, 71.0, 76.0, 51.0)
                if min(d1, d2) <= 3.8:
                    color = (22, 163, 74, 255)  # Green check inside shield

            raw.extend(color)

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + _chunk(b"IEND", b"")
    ICON_PATH.write_bytes(png)
    print(f"Created icon: {ICON_PATH}")


def build_zip() -> None:
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in EXT_FILES:
            zf.write(EXT_DIR / name, arcname=name)
    print(f"Created extension package: {ZIP_PATH}")


if __name__ == "__main__":
    generate_icon()
    build_zip()