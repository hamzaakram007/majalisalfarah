#!/usr/bin/env python3
"""Update existing Jalsa Qanab Shopify products after redesign.

Usage:
  python3 update_shopify_products.py 04 07 08 09 12 13 14 15
"""

from __future__ import annotations

import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRODUCTS_JSON = ROOT / "products" / "products.json"
IMAGES_DIR = ROOT / "products" / "images"
RESULTS = ROOT / "shopify-upload-results.json"

SHOP = os.environ.get("SHOPIFY_SHOP", "0uekra-zs.myshopify.com")
TOKEN = os.environ.get("SHOPIFY_TOKEN") or Path("/tmp/shopify_token.txt").read_text().strip()
API = f"https://{SHOP}/admin/api/2024-10"

# Import shared builders from upload script
sys.path.insert(0, str(ROOT))
from upload_to_shopify import (  # noqa: E402
    build_body,
    build_tags,
    image_rows,
    price_num,
)


def api(method: str, path: str, payload: dict | None = None, retries: int = 5):
    url = f"{API}{path}"
    data = None
    headers = {
        "X-Shopify-Access-Token": TOKEN,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                body = resp.read().decode("utf-8")
                return resp.status, json.loads(body) if body else {}
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            if e.code == 429 or e.code >= 500:
                wait = float(e.headers.get("Retry-After", 2 + attempt * 2))
                print(f"  retry {attempt+1} after {wait}s ({e.code})")
                time.sleep(wait)
                continue
            raise RuntimeError(f"{method} {path} -> {e.code}: {err_body[:800]}") from e
    raise RuntimeError(f"{method} {path} failed after retries")


def delete_all_images(product_id: int):
    status, data = api("GET", f"/products/{product_id}/images.json")
    for img in data.get("images") or []:
        api("DELETE", f"/products/{product_id}/images/{img['id']}.json")
        print(f"    deleted image {img['id']}")
        time.sleep(0.25)


def upload_image(product_id: int, path: Path, alt: str, position: int):
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    payload = {
        "image": {
            "attachment": b64,
            "filename": path.name,
            "alt": alt,
            "position": position,
        }
    }
    status, data = api("POST", f"/products/{product_id}/images.json", payload)
    img = data.get("image", {})
    print(f"    image {position}: {path.name} -> {img.get('id')}")
    return img


def update_product(p: dict, product_id: int, old_handle: str):
    title = f"{p['name']} | {p['name_ar']}"
    sku = f"MAJ-JQN-{p['id']}"
    price = price_num(p["price"])
    compare = price_num(p["compare_at"]) if p.get("compare_at") else f"{round(float(price) * 1.2, 2):.2f}"
    new_handle = f"{p['slug']}-jalsa-qanab"

    # Get variant id
    status, data = api("GET", f"/products/{product_id}.json")
    variant = data["product"]["variants"][0]
    variant_id = variant["id"]

    payload = {
        "product": {
            "id": product_id,
            "title": title,
            "body_html": build_body(p),
            "vendor": "Majalis Alfarah",
            "product_type": "Sofa",
            "tags": build_tags(p),
            "handle": new_handle,
            "variants": [
                {
                    "id": variant_id,
                    "price": price,
                    "compare_at_price": compare,
                    "sku": sku,
                    "barcode": sku,
                }
            ],
        }
    }
    status, data = api("PUT", f"/products/{product_id}.json", payload)
    product = data["product"]
    print(f"  updated product {product_id} handle={product['handle']} title={product['title'][:50]}")
    return product


def main():
    only = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    products = {p["id"]: p for p in json.loads(PRODUCTS_JSON.read_text())}
    results = {r["id"]: r for r in json.loads(RESULTS.read_text())}
    out = []

    for pid in sorted(products):
        if only and pid not in only and products[pid]["slug"] not in only:
            continue
        if pid not in results:
            print(f"skip {pid}: no shopify result")
            continue
        p = products[pid]
        shopify_id = results[pid]["product_id"]
        print(f"\n=== {pid} {p['name']} (shopify {shopify_id}) ===")
        for path, _, _ in image_rows(p):
            if not path.exists():
                raise FileNotFoundError(path)

        product = update_product(p, shopify_id, results[pid]["handle"])
        delete_all_images(shopify_id)
        for path, alt, position in image_rows(p):
            upload_image(shopify_id, path, alt, position)
            time.sleep(0.35)

        results[pid].update(
            {
                "slug": p["slug"],
                "handle": product["handle"],
                "store_url": f"https://majalisalfarah.shop/products/{product['handle']}",
                "status": "updated",
            }
        )
        out.append(results[pid])
        time.sleep(0.4)

    # Rewrite full results file preserving untouched entries
    RESULTS.write_text(json.dumps(list(results.values()), indent=2, ensure_ascii=False) + "\n")
    print(f"\nUpdated {len(out)} products; wrote {RESULTS}")


if __name__ == "__main__":
    main()
