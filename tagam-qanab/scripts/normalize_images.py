#!/usr/bin/env python3
"""Normalize all product images to 1152x864 JPEG."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

IMAGES = Path(__file__).resolve().parents[1] / "products" / "images"
TARGET = (1152, 864)


def fit(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    src_w, src_h = img.size
    tw, th = TARGET
    scale = max(tw / src_w, th / src_h)
    new = img.resize((int(src_w * scale), int(src_h * scale)), Image.Resampling.LANCZOS)
    left = (new.width - tw) // 2
    top = (new.height - th) // 2
    return new.crop((left, top, left + tw, top + th))


def main() -> None:
    IMAGES.mkdir(parents=True, exist_ok=True)
    for path in sorted(IMAGES.iterdir()):
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            continue
        img = fit(Image.open(path))
        out = path.with_suffix(".jpg")
        img.save(out, "JPEG", quality=90, optimize=True)
        if out != path:
            path.unlink()
        print(f"normalized {out.name} {img.size}")


if __name__ == "__main__":
    main()
