"""Build demo.gif and og-image.png from assets/frames/*.png.

Capture frames first (local server on 8888), then place PNGs in assets/frames/
or run after copying browser screenshots into that folder.

Order: map, fusion, signal, vision (edit FRAME_NAMES to change).
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FRAMES_DIR = ROOT / "assets" / "frames"
OUT_GIF = ROOT / "assets" / "demo.gif"
OUT_OG = ROOT / "assets" / "og-image.png"

FRAME_NAMES = [
    "frame-map.png",
    "frame-fusion.png",
    "frame-signal.png",
    "frame-vision.png",
]

OG_SIZE = (1200, 630)
GIF_WIDTH = 1200
FRAME_MS = 2500


def load_frames() -> list[Image.Image]:
    paths = [FRAMES_DIR / name for name in FRAME_NAMES]
    missing = [p for p in paths if not p.is_file()]
    if missing:
        print("Missing frames:", ", ".join(p.name for p in missing))
        print("Put screenshots in", FRAMES_DIR)
        sys.exit(1)
    return [Image.open(p).convert("RGB") for p in paths]


def resize_width(img: Image.Image, width: int) -> Image.Image:
    w, h = img.size
    if w == width:
        return img
    nh = int(h * width / w)
    return img.resize((width, nh), Image.Resampling.LANCZOS)


def make_gif(images: list[Image.Image]) -> None:
    sized = [resize_width(im, GIF_WIDTH) for im in images]
    h_max = max(im.size[1] for im in sized)
    padded = []
    for im in sized:
        if im.size[1] == h_max:
            padded.append(im)
            continue
        canvas = Image.new("RGB", (GIF_WIDTH, h_max), (248, 250, 252))
        canvas.paste(im, (0, 0))
        padded.append(canvas)
    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    padded[0].save(
        OUT_GIF,
        save_all=True,
        append_images=padded[1:],
        duration=FRAME_MS,
        loop=0,
        optimize=True,
    )
    print("Wrote", OUT_GIF)


def make_og(map_frame: Image.Image) -> None:
    """Social preview card (LinkedIn uses static PNG, not animated GIF)."""
    src = resize_width(map_frame, OG_SIZE[0])
    canvas = Image.new("RGB", OG_SIZE, (22, 36, 62))
    draw = ImageDraw.Draw(canvas)

    bar_h = 88
    draw.rectangle((0, 0, OG_SIZE[0], bar_h), fill=(22, 36, 62))
    title = "Rail defect localisation"
    subtitle = "Peartree–Derby demo · GPS, fusion, graph, signal, vision"
    try:
        font_t = ImageFont.truetype("segoeui.ttf", 34)
        font_s = ImageFont.truetype("segoeui.ttf", 20)
    except OSError:
        font_t = ImageFont.load_default()
        font_s = ImageFont.load_default()
    draw.text((32, 18), title, fill=(255, 255, 255), font=font_t)
    draw.text((32, 52), subtitle, fill=(203, 213, 225), font=font_s)

    content_top = bar_h
    content_h = OG_SIZE[1] - bar_h
    sw, sh = src.size
    scale = min(OG_SIZE[0] / sw, content_h / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    src = src.resize((nw, nh), Image.Resampling.LANCZOS)
    x = (OG_SIZE[0] - nw) // 2
    y = content_top + (content_h - nh) // 2
    canvas.paste(src, (x, y))
    canvas.save(OUT_OG, optimize=True)
    print("Wrote", OUT_OG)


def main() -> None:
    frames = load_frames()
    make_gif(frames)
    make_og(frames[0])


if __name__ == "__main__":
    main()