#!/usr/bin/env python3
"""Create English + Arabic detail callout cards from product photos (Jalsa-style)."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

ROOT = Path(__file__).resolve().parents[1]
PRODUCTS = json.loads((ROOT / "products" / "products.json").read_text(encoding="utf-8"))
IMAGES = ROOT / "products" / "images"
TARGET = (1152, 864)


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ENB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
AR = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"


def ar(text: str) -> str:
    return get_display(arabic_reshaper.reshape(text))


def fit(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    sw, sh = img.size
    tw, th = TARGET
    scale = max(tw / sw, th / sh)
    new = img.resize((int(sw * scale), int(sh * scale)), Image.Resampling.LANCZOS)
    left = (new.width - tw) // 2
    top = (new.height - th) // 2
    return new.crop((left, top, left + tw, top + th))


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt, max_w: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    cur = words[0]
    for w in words[1:]:
        trial = f"{cur} {w}"
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def callout(
    canvas: Image.Image,
    box_xy: tuple[int, int],
    lines: list[str],
    fnt,
    anchor: tuple[int, int],
    max_width: int = 300,
    rtl: bool = False,
) -> None:
    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    # measure using a temp draw on RGB
    measure = ImageDraw.Draw(canvas)
    pad_x, pad_y = 16, 12
    line_gap = 6
    wrapped: list[str] = []
    for line in lines:
        wrapped.extend(wrap_text(measure, line, fnt, max_width - 2 * pad_x))
    text_w = max(int(measure.textlength(t, font=fnt)) for t in wrapped)
    line_h = fnt.size + line_gap
    box_w = min(max_width, text_w + 2 * pad_x)
    box_h = pad_y * 2 + line_h * len(wrapped) - line_gap
    x, y = box_xy
    x = max(12, min(x, TARGET[0] - box_w - 12))
    y = max(12, min(y, TARGET[1] - box_h - 12))

    ax, ay = anchor
    cx, cy = x + box_w // 2, y + box_h // 2
    od.line([(cx, cy), (ax, ay)], fill=(255, 255, 255, 230), width=2)
    od.ellipse([ax - 5, ay - 5, ax + 5, ay + 5], fill=(255, 255, 255, 240))
    od.rounded_rectangle([x, y, x + box_w, y + box_h], radius=12, fill=(255, 255, 255, 235))

    composed = Image.alpha_composite(canvas.convert("RGBA"), overlay)
    canvas.paste(composed.convert("RGB"))
    draw = ImageDraw.Draw(canvas)
    ty = y + pad_y
    for t in wrapped:
        if rtl:
            tw = int(draw.textlength(t, font=fnt))
            draw.text((x + box_w - pad_x - tw, ty), t, fill=(28, 28, 28), font=fnt)
        else:
            draw.text((x + pad_x, ty), t, fill=(28, 28, 28), font=fnt)
        ty += line_h


def make_en(p: dict, base: Image.Image) -> Image.Image:
    img = base.copy()
    f = font(EN, 17)
    fb = font(ENB, 17)
    callout(img, (36, 36), [f"Product: {p['title_en']}"], fb, (480, 340), 310)
    callout(img, (36, 150), [f"Fabric: {p['fabric']}"], f, (420, 450), 340)
    callout(img, (36, 720), [f"Dimensions: {p['dims']}"], f, (520, 700), 360)
    callout(img, (820, 40), [f"Seat height: {p['seat_height_cm']} cm"], f, (720, 390), 260)
    callout(img, (720, 700), [f"Design note: {p['design_note']}"], f, (680, 520), 360)
    return img


def make_ar(p: dict, base: Image.Image) -> Image.Image:
    img = base.copy()
    f = font(AR, 18)
    callout(
        img,
        (36, 36),
        [ar(f"اسم المنتج: {p['title_ar']}")],
        f,
        (480, 340),
        340,
        rtl=True,
    )
    callout(
        img,
        (36, 150),
        [ar(f"القماش: {p['color']}")],
        f,
        (420, 450),
        320,
        rtl=True,
    )
    callout(
        img,
        (36, 710),
        [ar(f"الأبعاد: {p['dims_ar']}")],
        f,
        (520, 700),
        380,
        rtl=True,
    )
    callout(
        img,
        (820, 40),
        [ar(f"ارتفاع المقعد: {p['seat_height_cm']} سم")],
        f,
        (720, 390),
        280,
        rtl=True,
    )
    callout(
        img,
        (680, 690),
        [ar("ملاحظة التصميم: طقم قناب عصري فاخر ثلاثي المقاعد بمقاس ٢٫٢٠ متر")],
        f,
        (680, 520),
        380,
        rtl=True,
    )
    return img


def main() -> None:
    import sys

    only = None
    if len(sys.argv) > 1:
        only = {int(x) for x in sys.argv[1].split(",")}
    IMAGES.mkdir(parents=True, exist_ok=True)
    for p in PRODUCTS:
        if only and p["num"] not in only:
            continue
        src = IMAGES / f"{p['num']:02d}-{p['slug']}-angle.jpg"
        if not src.exists():
            src = IMAGES / f"{p['num']:02d}-{p['slug']}-front.jpg"
        base = fit(Image.open(src))
        en = make_en(p, base)
        ar_img = make_ar(p, base)
        en_path = IMAGES / f"{p['num']:02d}-{p['slug']}-detail-en.jpg"
        ar_path = IMAGES / f"{p['num']:02d}-{p['slug']}-detail-ar.jpg"
        en.save(en_path, "JPEG", quality=90, optimize=True)
        ar_img.save(ar_path, "JPEG", quality=90, optimize=True)
        print(f"detail cards {p['num']:02d} {p['slug']}")


if __name__ == "__main__":
    main()
