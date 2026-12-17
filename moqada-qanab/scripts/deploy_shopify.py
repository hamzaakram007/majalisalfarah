#!/usr/bin/env python3
"""Deploy Moqada Qanab products + collection to Shopify (mirrors Jalsa Qanab)."""

from __future__ import annotations

import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "products" / "products.json"
IMAGES = ROOT / "products" / "images"

SHOP = os.environ.get("SHOPIFY_SHOP", "0uekra-zs.myshopify.com")
API = f"https://{SHOP}/admin/api/2024-10"
TOKEN = os.environ.get("SHOPIFY_ACCESS_TOKEN", "").strip()
LOCATION_ID = int(os.environ.get("SHOPIFY_LOCATION_ID", "117056799019"))
ONLINE_STORE_PUB = int(os.environ.get("SHOPIFY_ONLINE_PUB", "321440710955"))
MENU_ID = os.environ.get("SHOPIFY_MENU_ID", "gid://shopify/Menu/322156265771")

COTTON_NOTE_EN = "Special cotton wool is used in the back seat for comfort."
COTTON_NOTE_AR = "يُستخدم صوف قطني خاص في مسند الظهر للراحة."


def req(method: str, path: str, payload: dict | None = None, timeout: int = 120):
    data = None
    headers = {
        "X-Shopify-Access-Token": TOKEN,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if payload is not None:
        data = json.dumps(payload).encode()
    url = path if path.startswith("http") else f"{API}{path}"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as resp:
            body = resp.read().decode()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        err = e.read().decode()
        raise RuntimeError(f"{method} {url} -> {e.code}: {err}") from e


def graphql(query: str, variables: dict | None = None):
    return req("POST", f"{API}/graphql.json", {"query": query, "variables": variables or {}})


def body_html(p: dict) -> str:
    title = p["name_en"]
    title_ar = p["name_ar"]
    return f"""<p><span>Bring refined living-room luxury into your home with </span><strong><span>{title}</span></strong><span>, a modern moqada qanab sofa designed around {p['design_note'].lower()}. Upholstered in {p['fabric']} in a {p['color'].lower()} finish, with {p['form'].lower()}. Styled with {p['accents'].lower()}, it delivers contemporary showroom presence made for Saudi homes, majlis halls, and villa living rooms. {COTTON_NOTE_EN}</span></p>
<p><span>Crafted for everyday comfort and lasting elegance, {title} pairs low-profile modular seating with carefully considered proportions. Standard size {p['dimensions']}; seat height {p['seat_height']}. A natural centrepiece for modern, warm, and hospitality-minded interiors.</span></p>
<p dir="rtl"><strong>{title_ar}</strong> — مقعدة قناب فاخرة بروح عصرية، مصممة حول {p['design_note_ar']}. منجدة بـ {p['fabric_ar']} بلون {p['color_ar']}، وبشكل {p['form']}. مزودة بـ {p['accents']}، {COTTON_NOTE_AR} ليمنحك حضوراً فاخراً يناسب المنازل السعودية العصرية، المجالس، وغرف معيشة الفلل.</p>
<h2><span>Key Features | المميزات الرئيسية</span></h2>
<ul>
<li><p><strong><span>Colour | اللون:</span></strong><span> {p['color']}. {p['color_ar']}.</span></p></li>
<li><p><strong><span>Fabric | القماش:</span></strong><span> {p['fabric']}. {p['fabric_ar']}.</span></p></li>
<li><p><strong><span>Form | الشكل:</span></strong><span> {p['form']}.</span></p></li>
<li><p><strong><span>Accents | الإكسسوارات:</span></strong><span> {p['accents']}.</span></p></li>
<li><p><strong><span>Back Comfort | راحة الظهر:</span></strong><span> {COTTON_NOTE_EN} {COTTON_NOTE_AR}</span></p></li>
<li><p><strong><span>Dimensions | المقاسات:</span></strong><span> {p['dimensions']}. {p['dimensions_ar']}.</span></p></li>
<li><p><strong><span>Seat Height | ارتفاع المقعد:</span></strong><span> {p['seat_height']}.</span></p></li>
<li><p><strong><span>Moqada Qanab Style | أسلوب المقعدة القناب:</span></strong><span> Modern low-profile moqada seating. مقعدة قناب عصرية منخفضة.</span></p></li>
<li><p><strong><span>Price | السعر:</span></strong><span> SAR {float(p['price']):,.0f}.</span></p></li>
</ul>
<h2><span>Perfect For | مثالية لـ</span></h2>
<ul>
<li><p><span>Luxury Living Rooms | غرف المعيشة الفاخرة</span></p></li>
<li><p><span>Majlis &amp; Family Spaces | المجالس والمساحات العائلية</span></p></li>
<li><p><span>Villas &amp; Apartments | الفلل والشقق</span></p></li>
<li><p><span>Contemporary &amp; Minimal Interiors | الديكورات العصرية والبسيطة</span></p></li>
<li><p><span>Warm Lifestyle Homes | المنازل الدافئة والعصرية</span></p></li>
</ul>
<h2><span>Make a Statement in Modern Living | أضف لمسة مميزة لمساحتك</span></h2><p><strong><span>English:</span></strong><span> Elevate your living space with {title} — moqada qanab comfort, luxury fabric, special cotton-wool back seating, and a silhouette that feels collected and current.</span></p><p dir="rtl"><strong>العربية:</strong> ارتقِ بجمال غرفة معيشتك مع {title_ar} — راحة المقعدة القناب، قماش فاخر، صوف قطني خاص في مسند الظهر، وتصميم يمنح مساحتك حضوراً عصرياً متكاملاً.</p>"""


def tags_for(p: dict) -> str:
    return ", ".join(
        [
            "Comfort Forward 2026",
            "moqada qanab",
            "Moqada Qanab 2026",
            "Majalis Al Farah",
            "qanab",
            "sofa",
            "sofas",
            p["slug"],
            p["color"],
            "أرائك",
            "أريكة",
            "مقعدة قناب",
            "قنب",
            "كنب",
        ]
    )


def image_paths(p: dict) -> list[tuple[Path, str]]:
    pid, slug, name = p["id"], p["slug"], p["name_en"]
    return [
        (IMAGES / f"{pid:02d}-{slug}-front.jpg", f"{name} — front view"),
        (IMAGES / f"{pid:02d}-{slug}-angle.jpg", f"{name} — angle view"),
        (IMAGES / f"{pid:02d}-{slug}-side.jpg", f"{name} — side view"),
        (IMAGES / f"{pid:02d}-{slug}-detail-en.jpg", f"{name} — English details"),
        (IMAGES / f"{pid:02d}-{slug}-detail-ar.jpg", f"{name} — Arabic details"),
    ]


def encode_image(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def find_existing_by_sku(sku: str):
    data = req("GET", f"/products.json?limit=250&fields=id,title,variants")
    for product in data.get("products", []):
        for v in product.get("variants", []):
            if v.get("sku") == sku:
                return product["id"]
    return None


def set_inventory(inventory_item_id: int, qty: int = 25) -> None:
    req(
        "POST",
        "/inventory_levels/set.json",
        {
            "location_id": LOCATION_ID,
            "inventory_item_id": inventory_item_id,
            "available": qty,
        },
    )


def publish_product(product_id: int) -> None:
    # REST publish to online store via product_listings if available; also GraphQL publishablePublish
    mutation = """
    mutation publish($id: ID!, $input: [PublicationInput!]!) {
      publishablePublish(id: $id, input: $input) {
        userErrors { field message }
      }
    }
    """
    graphql(
        mutation,
        {
            "id": f"gid://shopify/Product/{product_id}",
            "input": [{"publicationId": f"gid://shopify/Publication/{ONLINE_STORE_PUB}"}],
        },
    )


def create_or_update_product(p: dict) -> int:
    paths = image_paths(p)
    missing = [str(path) for path, _ in paths if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing images for {p['sku']}: {missing}")

    images_payload = []
    for path, alt in paths:
        images_payload.append(
            {
                "attachment": encode_image(path),
                "filename": path.name,
                "alt": alt,
            }
        )

    product_payload = {
        "product": {
            "title": f"{p['name_en']} | {p['name_ar']}",
            "body_html": body_html(p),
            "vendor": "Majalis Alfarah",
            "product_type": "Sofa",
            "handle": f"{p['slug']}-moqada-qanab",
            "tags": tags_for(p),
            "status": "active",
            "variants": [
                {
                    "price": p["price"],
                    "compare_at_price": p["compare_at_price"],
                    "sku": p["sku"],
                    "barcode": p["sku"],
                    "inventory_management": "shopify",
                    "inventory_policy": "deny",
                    "fulfillment_service": "manual",
                    "requires_shipping": True,
                    "taxable": True,
                    "weight": p["weight_kg"],
                    "weight_unit": "kg",
                }
            ],
            "images": images_payload,
        }
    }

    existing = find_existing_by_sku(p["sku"])
    if existing:
        print(f"Updating existing {p['sku']} id={existing}")
        # Replace images by creating fresh product images after update of fields
        product_payload["product"]["id"] = existing
        # Don't send images on update payload size; update fields then replace images
        fields_only = {
            "product": {
                "id": existing,
                "title": product_payload["product"]["title"],
                "body_html": product_payload["product"]["body_html"],
                "vendor": "Majalis Alfarah",
                "product_type": "Sofa",
                "tags": tags_for(p),
                "status": "active",
            }
        }
        data = req("PUT", f"/products/{existing}.json", fields_only)
        product = data["product"]
        # Delete old images
        for img in product.get("images", []):
            req("DELETE", f"/products/{existing}/images/{img['id']}.json")
            time.sleep(0.2)
        for path, alt in paths:
            req(
                "POST",
                f"/products/{existing}/images.json",
                {
                    "image": {
                        "attachment": encode_image(path),
                        "filename": path.name,
                        "alt": alt,
                    }
                },
            )
            time.sleep(0.35)
        product = req("GET", f"/products/{existing}.json")["product"]
    else:
        print(f"Creating {p['sku']} ...")
        data = req("POST", "/products.json", product_payload)
        product = data["product"]

    variant = product["variants"][0]
    # Update variant pricing/sku if needed
    req(
        "PUT",
        f"/variants/{variant['id']}.json",
        {
            "variant": {
                "id": variant["id"],
                "price": p["price"],
                "compare_at_price": p["compare_at_price"],
                "sku": p["sku"],
                "barcode": p["sku"],
                "inventory_management": "shopify",
                "weight": p["weight_kg"],
                "weight_unit": "kg",
            }
        },
    )
    set_inventory(variant["inventory_item_id"], 25)
    publish_product(product["id"])
    print(f"OK {p['sku']} product_id={product['id']} handle={product['handle']}")
    return product["id"]


def ensure_collection(title: str, handle: str, body_html_text: str, product_ids: list[int]) -> int:
    cols = req("GET", "/custom_collections.json?limit=50")["custom_collections"]
    existing = next((c for c in cols if c["handle"] == handle), None)
    collects = [{"product_id": pid} for pid in product_ids]
    payload = {
        "custom_collection": {
            "title": title,
            "handle": handle,
            "body_html": body_html_text,
            "sort_order": "manual",
            "published": True,
            "collects": collects,
        }
    }
    if existing:
        print(f"Updating collection {handle} id={existing['id']}")
        # Clear old collects
        old = req("GET", f"/collects.json?collection_id={existing['id']}&limit=250").get("collects", [])
        for c in old:
            req("DELETE", f"/collects/{c['id']}.json")
            time.sleep(0.15)
        payload["custom_collection"]["id"] = existing["id"]
        # Update without collects then add
        req(
            "PUT",
            f"/custom_collections/{existing['id']}.json",
            {
                "custom_collection": {
                    "id": existing["id"],
                    "title": title,
                    "body_html": body_html_text,
                    "sort_order": "manual",
                    "published": True,
                }
            },
        )
        for i, pid in enumerate(product_ids):
            req(
                "POST",
                "/collects.json",
                {"collect": {"collection_id": existing["id"], "product_id": pid, "position": i + 1}},
            )
            time.sleep(0.15)
        collection_id = existing["id"]
    else:
        print(f"Creating collection {handle}")
        data = req("POST", "/custom_collections.json", payload)
        collection_id = data["custom_collection"]["id"]

    # Publish collection to online store
    mutation = """
    mutation publish($id: ID!, $input: [PublicationInput!]!) {
      publishablePublish(id: $id, input: $input) {
        userErrors { field message }
      }
    }
    """
    graphql(
        mutation,
        {
            "id": f"gid://shopify/Collection/{collection_id}",
            "input": [{"publicationId": f"gid://shopify/Publication/{ONLINE_STORE_PUB}"}],
        },
    )
    return collection_id


def insert_menu_item(collection_id: int, title: str, handle: str) -> None:
    # Read current menu
    query = """
    query {
      menu(id: "%s") {
        id
        handle
        title
        items {
          title
          url
          type
          resourceId
          items { title url type resourceId }
        }
      }
    }
    """ % MENU_ID
    data = graphql(query)
    menu = data["data"]["menu"]
    items = menu["items"]

    # Skip if already present
    for item in items:
        if item.get("url") and "moqada-qanab" in item["url"]:
            print("Menu already has Moqada Qanab")
            return
        if item.get("title", "").lower().startswith("moqada"):
            print("Menu already has Moqada Qanab title")
            return

    new_item = {
        "title": title,
        "type": "COLLECTION",
        "resourceId": f"gid://shopify/Collection/{collection_id}",
        "url": f"/collections/{handle}",
        "items": [],
    }

    # Insert after Jalsa Qanab
    new_items = []
    inserted = False
    for item in items:
        new_items.append(item)
        title_l = (item.get("title") or "").lower()
        url = item.get("url") or ""
        if (not inserted) and ("jalsa" in title_l or "jalsa-qanab" in url):
            new_items.append(new_item)
            inserted = True
    if not inserted:
        # Fallback: after classic / before tagam
        rebuilt = []
        for item in items:
            rebuilt.append(item)
            if "jalsa" in (item.get("title") or "").lower():
                rebuilt.append(new_item)
                inserted = True
                break
        if inserted:
            # append remaining? already broke wrong - redo simply
            pass
        new_items = []
        for item in items:
            new_items.append(item)
            if not inserted and "jalsa" in (item.get("title") or "").lower():
                new_items.append(new_item)
                inserted = True
        if not inserted:
            new_items.append(new_item)

    # Convert to MenuItemUpdateInput shape for menuUpdate
    def to_input(item):
        # Keep existing items as custom URL items to avoid needing resource IDs for all
        entry = {
            "title": item["title"],
            "url": item.get("url") or "/",
            "type": item.get("type") or "HTTP",
        }
        if item.get("resourceId"):
            entry["resourceId"] = item["resourceId"]
            entry["type"] = item.get("type") or "COLLECTION"
        if item.get("items"):
            entry["items"] = [to_input(ch) for ch in item["items"]]
        return entry

    mutation = """
    mutation menuUpdate($id: ID!, $title: String!, $handle: String!, $items: [MenuItemUpdateInput!]!) {
      menuUpdate(id: $id, title: $title, handle: $handle, items: $items) {
        menu { id handle }
        userErrors { field message }
      }
    }
    """
    items_input = [to_input(i) for i in new_items]
    result = graphql(
        mutation,
        {
            "id": MENU_ID,
            "title": menu["title"],
            "handle": menu["handle"],
            "items": items_input,
        },
    )
    errors = result.get("data", {}).get("menuUpdate", {}).get("userErrors", [])
    if errors:
        print("Menu update errors:", errors)
        # Try simpler: add via menu item create if available
        raise RuntimeError(errors)
    print("Menu updated — Moqada Qanab placed below Jalsa Qanab")


def main() -> None:
    if not TOKEN:
        print("SHOPIFY_ACCESS_TOKEN required", file=sys.stderr)
        sys.exit(1)

    catalog = json.loads(CATALOG.read_text())
    only = [int(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else None

    product_ids: list[int] = []
    # Preserve order for already-created products when filtering
    all_ids_map = {}
    for p in catalog["products"]:
        if only and p["id"] not in only:
            # still try resolve existing for collection membership
            existing = find_existing_by_sku(p["sku"])
            if existing:
                all_ids_map[p["id"]] = existing
            continue
        pid = create_or_update_product(p)
        all_ids_map[p["id"]] = pid
        product_ids.append(pid)
        time.sleep(0.5)

    # Collection should include all 15 if they exist
    ordered_ids = []
    for p in catalog["products"]:
        if p["id"] in all_ids_map:
            ordered_ids.append(all_ids_map[p["id"]])
        else:
            existing = find_existing_by_sku(p["sku"])
            if existing:
                ordered_ids.append(existing)

    if len(ordered_ids) < 1:
        print("No products to put in collection")
        return

    col = catalog["collection"]
    collection_id = ensure_collection(col["title"], col["handle"], col["body_html"], ordered_ids)
    print(f"Collection id={collection_id}")
    insert_menu_item(collection_id, col["title"], col["handle"])
    print("Deploy complete")


if __name__ == "__main__":
    main()
