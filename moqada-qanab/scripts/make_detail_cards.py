#!/usr/bin/env python3
"""Create EN/AR product detail overlay images matching Jalsa Qanab style."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "products" / "images"
CATALOG = ROOT / "products" / "products.json"

W, H = 1152, 864

FONT_EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_EN_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_AR = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
FONT_AR_REG = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf"


def ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        trial = f"{current} {word}"
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def draw_label_bilingual(
    base: Image.Image,
    lines: list[str],
    anchor: tuple[int, int],
    pointer: tuple[int, int],
    title_font: ImageFont.ImageFont,
    body_font: ImageFont.ImageFont,
    rtl: bool,
) -> None:
    draw = ImageDraw.Draw(base)
    pad_x, pad_y = 14, 10
    line_gap = 3
    fonts = [title_font] + [body_font] * (len(lines) - 1)
    widths = [draw.textlength(line, font=f) for line, f in zip(lines, fonts)]
    heights = [f.size for f in fonts]
    box_w = int(max(widths) + pad_x * 2)
    box_h = int(sum(heights) + line_gap * (len(lines) - 1) + pad_y * 2)

    x, y = anchor
    x = max(10, min(x, W - box_w - 10))
    y = max(10, min(y, H - box_h - 10))

    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    odraw.rounded_rectangle(
        [x, y, x + box_w, y + box_h],
        radius=14,
        fill=(255, 255, 255, 235),
        outline=(225, 225, 225, 255),
        width=2,
    )

    box_cx = x + box_w // 2
    box_cy = y + box_h // 2
    px, py = pointer
    if abs(px - box_cx) > abs(py - box_cy):
        start = (x + box_w if px > box_cx else x, box_cy)
    else:
        start = (box_cx, y + box_h if py > box_cy else y)
    odraw.line([start, (px, py)], fill=(255, 255, 255, 230), width=3)
    r = 5
    odraw.ellipse([px - r, py - r, px + r, py + r], fill=(255, 255, 255, 245))
    base.alpha_composite(overlay)

    draw = ImageDraw.Draw(base)
    ty = y + pad_y
    for line, font in zip(lines, fonts):
        tw = draw.textlength(line, font=font)
        tx = x + box_w - pad_x - tw if rtl else x + pad_x
        draw.text((tx, ty), line, font=font, fill=(30, 30, 30, 255))
        ty += font.size + line_gap


def make_detail(product: dict, source: Path, lang: str, out: Path) -> None:
    img = Image.open(source).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(img)

    if lang == "en":
        title_font = load_font(FONT_EN_BOLD, 17)
        body_font = load_font(FONT_EN, 14)
        specs = [
            (["Product Name", product["name_en"]], (36, 36), (430, 310)),
            (["Fabric", product["fabric"]], (740, 50), (640, 290)),
            (["Dimensions", product["dimensions"]], (36, 690), (390, 530)),
            (["Seat Height", product["seat_height"]], (820, 690), (720, 510)),
            (
                [
                    "Design Note",
                    product["design_note"],
                    "Special cotton wool in back seat for comfort",
                ],
                (340, 30),
                (540, 250),
            ),
        ]
        for lines, anchor, pointer in specs:
            wrapped = [lines[0]]
            for part in lines[1:]:
                wrapped.extend(wrap_text(draw, part, body_font, 300))
            draw_label_bilingual(img, wrapped, anchor, pointer, title_font, body_font, rtl=False)
    else:
        title_font = load_font(FONT_AR, 17)
        body_font = load_font(FONT_AR_REG, 14)
        sh = product["seat_height"].replace(" cm", "").strip()
        specs = [
            ([ar("اسم المنتج"), ar(product["name_ar"])], (700, 36), (620, 310)),
            ([ar("القماش"), ar(product["fabric_ar"])], (36, 50), (420, 290)),
            ([ar("الأبعاد"), ar(product["dimensions_ar"])], (700, 690), (650, 530)),
            ([ar("ارتفاع المقعد"), ar(f"{sh} سم")], (36, 690), (380, 510)),
            (
                [
                    ar("ملاحظة التصميم"),
                    ar(product["design_note_ar"]),
                    ar("صوف قطني خاص في مسند الظهر للراحة"),
                ],
                (320, 30),
                (540, 250),
            ),
        ]
        for lines, anchor, pointer in specs:
            draw_label_bilingual(img, lines, anchor, pointer, title_font, body_font, rtl=True)

    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, "JPEG", quality=90, optimize=True)
    print(f"wrote {out}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", type=int, nargs="*", help="Product ids to process")
    args = parser.parse_args()

    catalog = json.loads(CATALOG.read_text())
    for product in catalog["products"]:
        if args.only and product["id"] not in args.only:
            continue
        pid = product["id"]
        slug = product["slug"]
        angle = IMAGES / f"{pid:02d}-{slug}-angle.jpg"
        front = IMAGES / f"{pid:02d}-{slug}-front.jpg"
        source = angle if angle.exists() else front
        if not source.exists():
            print(f"skip {pid}: missing source image")
            continue
        make_detail(product, source, "en", IMAGES / f"{pid:02d}-{slug}-detail-en.jpg")
        make_detail(product, source, "ar", IMAGES / f"{pid:02d}-{slug}-detail-ar.jpg")


if __name__ == "__main__":
    main()
