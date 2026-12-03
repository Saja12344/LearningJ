#!/usr/bin/env python3
"""Generate a distinctive wedding-styled QR code for Adel & Sara."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont
from qrcode.constants import ERROR_CORRECT_H
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.moduledrawers import RoundedModuleDrawer


# Invitation-matched palette
CHARCOAL = (58, 58, 58, 255)
GOLD = (180, 148, 98, 255)
GOLD_SOFT = (196, 165, 116, 255)
CREAM = (247, 245, 242, 255)
PEARL = (232, 228, 223, 255)
WHITE = (255, 255, 255, 255)


def load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf" if bold else "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def make_qr(url: str, box_size: int = 18) -> Image.Image:
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=box_size,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(radius_ratio=1),
        fill_color=CHARCOAL[:3],
        back_color=CREAM[:3],
    ).convert("RGBA")
    return img


def draw_monogram(size: int) -> Image.Image:
    """Circular monogram badge: ع & س"""
    badge = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(badge)
    pad = 2
    draw.ellipse([pad, pad, size - pad - 1, size - pad - 1], fill=CREAM, outline=GOLD, width=max(3, size // 28))
    inner = size // 10
    draw.ellipse(
        [inner, inner, size - inner - 1, size - inner - 1],
        outline=GOLD_SOFT,
        width=max(2, size // 40),
    )

    # Prefer Arabic-capable fonts when available
    arabic_fonts = [
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoNaskhArabic-Bold.otf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    font = load_font(max(18, size // 3), bold=True)
    for path in arabic_fonts:
        if Path(path).exists():
            font = ImageFont.truetype(path, size=max(18, size // 3))
            break

    text = "ع و س"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size - tw) / 2, (size - th) / 2 - size * 0.04), text, font=font, fill=CHARCOAL)
    return badge


def draw_corner_flourish(draw: ImageDraw.ImageDraw, x: int, y: int, scale: float, flip_x: bool, flip_y: bool) -> None:
    """Soft floral corner marks."""
    sx = -1 if flip_x else 1
    sy = -1 if flip_y else 1

    def p(dx: float, dy: float) -> tuple[float, float]:
        return (x + dx * scale * sx, y + dy * scale * sy)

    def box(a: tuple[float, float], b: tuple[float, float]) -> list[float]:
        return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]

    # Stem arcs — remap angles when mirrored so PIL gets a valid box
    for offset in (0, 10, 20):
        start, end = 180, 270
        if flip_x and not flip_y:
            start, end = 270, 360
        elif flip_y and not flip_x:
            start, end = 90, 180
        elif flip_x and flip_y:
            start, end = 0, 90
        draw.arc(
            box(p(8 + offset * 0.2, 8), p(70 - offset * 0.3, 70 - offset * 0.2)),
            start=start,
            end=end,
            fill=GOLD_SOFT,
            width=2,
        )

    # Petal clusters
    petals = [(18, 18), (34, 14), (14, 34), (42, 28), (28, 42)]
    for px, py in petals:
        r = 5 + (px + py) % 4
        cx, cy = p(px, py)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=2)
        draw.ellipse([cx - r / 2.5, cy - r / 2.5, cx + r / 2.5, cy + r / 2.5], fill=PEARL)


def frame_qr(qr_img: Image.Image, title: str = "عادل و سارة") -> Image.Image:
    qr_w, qr_h = qr_img.size
    margin = 110
    footer = 90
    width = qr_w + margin * 2
    height = qr_h + margin + footer + 40
    canvas = Image.new("RGBA", (width, height), CREAM)
    draw = ImageDraw.Draw(canvas)

    # Soft linen wash
    for i in range(0, height, 4):
        alpha = 8 if (i // 4) % 2 == 0 else 0
        draw.line([(0, i), (width, i)], fill=(230, 226, 220, alpha), width=1)

    # Outer double border
    inset = 28
    draw.rounded_rectangle(
        [inset, inset, width - inset, height - inset],
        radius=28,
        outline=GOLD,
        width=3,
    )
    draw.rounded_rectangle(
        [inset + 10, inset + 10, width - inset - 10, height - inset - 10],
        radius=22,
        outline=GOLD_SOFT,
        width=1,
    )

    # Corner flourishes
    flourish_scale = 1.15
    draw_corner_flourish(draw, inset + 18, inset + 18, flourish_scale, False, False)
    draw_corner_flourish(draw, width - inset - 18, inset + 18, flourish_scale, True, False)
    draw_corner_flourish(draw, inset + 18, height - inset - 18, flourish_scale, False, True)
    draw_corner_flourish(draw, width - inset - 18, height - inset - 18, flourish_scale, True, True)

    # Title
    title_font = load_font(36, bold=True)
    arabic_candidates = [
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoNaskhArabic-Bold.otf",
    ]
    for path in arabic_candidates:
        if Path(path).exists():
            title_font = ImageFont.truetype(path, size=40)
            break

    bbox = draw.textbbox((0, 0), title, font=title_font)
    tw = bbox[2] - bbox[0]
    draw.text(((width - tw) / 2, 48), title, font=title_font, fill=CHARCOAL)

    # Delicate divider under title
    cy = 98
    draw.line([(width / 2 - 70, cy), (width / 2 - 18, cy)], fill=GOLD_SOFT, width=2)
    draw.ellipse([width / 2 - 5, cy - 5, width / 2 + 5, cy + 5], outline=GOLD, width=2)
    draw.line([(width / 2 + 18, cy), (width / 2 + 70, cy)], fill=GOLD_SOFT, width=2)

    # QR placement with soft plate
    qx, qy = margin, margin + 20
    plate_pad = 18
    draw.rounded_rectangle(
        [qx - plate_pad, qy - plate_pad, qx + qr_w + plate_pad, qy + qr_h + plate_pad],
        radius=20,
        fill=WHITE,
        outline=PEARL,
        width=2,
    )
    canvas.alpha_composite(qr_img, (qx, qy))

    # Monogram center overlay
    mono_size = max(72, qr_w // 4)
    monogram = draw_monogram(mono_size)
    mx = qx + (qr_w - mono_size) // 2
    my = qy + (qr_h - mono_size) // 2
    # Soft white disk behind monogram for scan reliability
    cover = Image.new("RGBA", (mono_size + 16, mono_size + 16), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(cover)
    cdraw.ellipse([0, 0, mono_size + 15, mono_size + 15], fill=CREAM)
    canvas.alpha_composite(cover, (mx - 8, my - 8))
    canvas.alpha_composite(monogram, (mx, my))

    # Caption
    caption = "امسح لفتح بطاقة الدعوة"
    caption_font = load_font(22)
    for path in arabic_candidates:
        if Path(path).exists():
            caption_font = ImageFont.truetype(path, size=24)
            break
    bbox = draw.textbbox((0, 0), caption, font=caption_font)
    cw = bbox[2] - bbox[0]
    draw.text(((width - cw) / 2, height - 78), caption, font=caption_font, fill=CHARCOAL)

    sub = "دعوة شخصية · دائم"
    sub_font = load_font(16)
    bbox = draw.textbbox((0, 0), sub, font=sub_font)
    sw = bbox[2] - bbox[0]
    draw.text(((width - sw) / 2, height - 48), sub, font=sub_font, fill=GOLD)

    return canvas.convert("RGB")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True, help="Permanent invitation URL")
    parser.add_argument(
        "--out",
        default=str(Path(__file__).parent / "assets" / "wedding-qr.png"),
        help="Output PNG path",
    )
    args = parser.parse_args()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    qr = make_qr(args.url, box_size=16)
    framed = frame_qr(qr)
    framed.save(out, "PNG", optimize=True)
    print(f"Wrote {out} ({framed.size[0]}x{framed.size[1]}) -> {args.url}")


if __name__ == "__main__":
    main()
