#!/usr/bin/env python3
"""Generate a simple wedding QR for Adel & Yara."""

from __future__ import annotations

import argparse
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont
from qrcode.constants import ERROR_CORRECT_M


INK = (28, 28, 28)
SOFT = (111, 107, 102)
WHITE = (255, 255, 255)


def load_font(size: int) -> ImageFont.ImageFont:
    for path in (
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument(
        "--out",
        default=str(Path(__file__).parent / "assets" / "wedding-qr.png"),
    )
    args = parser.parse_args()

    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_M, box_size=12, border=2)
    qr.add_data(args.url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color=INK, back_color=WHITE).convert("RGB")

    pad = 48
    title_h = 56
    footer_h = 48
    w = qr_img.width + pad * 2
    h = qr_img.height + pad * 2 + title_h + footer_h
    canvas = Image.new("RGB", (w, h), WHITE)
    draw = ImageDraw.Draw(canvas)

    title = "عادل و يارا"
    font = load_font(32)
    bbox = draw.textbbox((0, 0), title, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((w - tw) / 2, 28), title, font=font, fill=INK)

    canvas.paste(qr_img, (pad, pad + title_h))

    caption = "امسح لفتح الدعوة"
    cfont = load_font(20)
    bbox = draw.textbbox((0, 0), caption, font=cfont)
    cw = bbox[2] - bbox[0]
    draw.text(((w - cw) / 2, h - 36), caption, font=cfont, fill=SOFT)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, "PNG", optimize=True)
    print(f"Wrote {out} -> {args.url}")


if __name__ == "__main__":
    main()
