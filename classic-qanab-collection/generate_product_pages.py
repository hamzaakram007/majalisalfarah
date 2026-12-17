#!/usr/bin/env python3
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
products = json.loads((ROOT / "products/products.json").read_text())
tpl = """<!DOCTYPE html>
<html lang=\"en\">
<head>
<meta charset=\"utf-8\" />
<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
<title>{name} | Classic Qanab</title>
<link rel=\"stylesheet\" href=\"../styles.css\" />
</head>
<body>
<div class=\"site\">
<header class=\"topbar\">
  <a class=\"brand\" href=\"../index.html\"><span class=\"brand-mark\">Majalis Al Farah</span><span class=\"brand-sub\">Classic Qanab</span></a>
  <a class=\"nav-link\" href=\"../all-angles.html\">All photos</a>
</header>
<section class=\"section\">
  <div class=\"section-head\"><h2>{name}</h2><p>{name_ar} · {tagline}</p></div>
  <div class=\"angles\" style=\"display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))\">
    <figure><img src=\"{front}\" alt=\"front\"/><figcaption>Front</figcaption></figure>
    <figure><img src=\"{angle}\" alt=\"angle\"/><figcaption>Angle</figcaption></figure>
    <figure><img src=\"{side}\" alt=\"side\"/><figcaption>Side</figcaption></figure>
    <figure><img src=\"{detail_en}\" alt=\"detail en\"/><figcaption>Details EN</figcaption></figure>
    <figure><img src=\"{detail_ar}\" alt=\"detail ar\"/><figcaption>Details AR</figcaption></figure>
  </div>
  <ul>
    <li>Colour: {color}</li>
    <li>Fabric: {fabric}</li>
    <li>Dimensions: {dims}</li>
    <li>Seat height: {seat_h}</li>
    <li>Price: {price}</li>
  </ul>
</section>
</div>
</body>
</html>
"""
out = ROOT / "products"
for p in products:
    html = tpl.format(
        name=p["name"], name_ar=p["name_ar"], tagline=p["tagline"],
        front=p["images"]["front"], angle=p["images"]["angle"], side=p["images"]["side"],
        detail_en=p["images"]["detail_en"], detail_ar=p["images"]["detail_ar"],
        color=p["color"], fabric=p["fabric"], dims=p["dims"], seat_h=p["seat_h"], price=p["price"],
    )
    (out / f"{p['slug']}.html").write_text(html)
print(f"Wrote {len(products)} product pages")
