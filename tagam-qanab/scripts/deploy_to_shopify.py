#!/usr/bin/env python3
"""Deploy Tagam Qanab products to Shopify Admin API — same pattern as Jalsa Qanab."""

from __future__ import annotations

import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRODUCTS_JSON = ROOT / "products" / "products.json"
IMAGES_DIR = ROOT / "products" / "images"

STORE = os.environ.get("SHOPIFY_STORE", "0uekra-zs.myshopify.com")
CLIENT_ID = os.environ.get("SHOPIFY_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("SHOPIFY_CLIENT_SECRET", "")
API_VERSION = "2024-10"
ONLINE_STORE_PUB = "gid://shopify/Publication/321440710955"
POS_PUB = "gid://shopify/Publication/321440743723"
MENU_ID = "gid://shopify/Menu/322156265771"


def http_json(method: str, url: str, token: str | None = None, payload: dict | None = None) -> dict:
    data = None
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        headers["X-Shopify-Access-Token"] = token
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {url} -> {e.code}: {err}") from e


def get_token() -> str:
    if os.environ.get("SHOPIFY_ACCESS_TOKEN"):
        return os.environ["SHOPIFY_ACCESS_TOKEN"]
    resp = http_json(
        "POST",
        f"https://{STORE}/admin/oauth/access_token",
        payload={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type": "client_credentials",
        },
    )
    token = resp.get("access_token")
    if not token:
        raise RuntimeError(f"No access token: {resp}")
    return token


def gql(token: str, query: str, variables: dict | None = None) -> dict:
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    data = http_json(
        "POST",
        f"https://{STORE}/admin/api/{API_VERSION}/graphql.json",
        token=token,
        payload=payload,
    )
    if data.get("errors"):
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data


def rest(token: str, method: str, path: str, payload: dict | None = None) -> dict:
    return http_json(method, f"https://{STORE}/admin/api/{API_VERSION}{path}", token, payload)


def staged_upload(token: str, path: Path) -> str:
    """Upload a local image via staged uploads; return resource URL for productCreateMedia."""
    mime = mimetypes.guess_type(str(path))[0] or "image/jpeg"
    size = path.stat().st_size
    q = """
    mutation stagedUploadsCreate($input: [StagedUploadInput!]!) {
      stagedUploadsCreate(input: $input) {
        stagedTargets {
          url
          resourceUrl
          parameters { name value }
        }
        userErrors { field message }
      }
    }
    """
    data = gql(
        token,
        q,
        {
            "input": [
                {
                    "filename": path.name,
                    "mimeType": mime,
                    "httpMethod": "POST",
                    "resource": "PRODUCT_IMAGE",
                    "fileSize": str(size),
                }
            ]
        },
    )
    payload = data["data"]["stagedUploadsCreate"]
    if payload["userErrors"]:
        raise RuntimeError(payload["userErrors"])
    target = payload["stagedTargets"][0]
    boundary = "----TagamBoundary7MA4YWxkTrZu0gW"
    parts = []
    for p in target["parameters"]:
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{p['name']}\"\r\n\r\n{p['value']}\r\n"
        )
    file_bytes = path.read_bytes()
    parts.append(
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
        f"Content-Type: {mime}\r\n\r\n"
    )
    body = b"".join(x.encode("utf-8") if isinstance(x, str) else x for x in parts)
    body += file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(
        target["url"],
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        if resp.status not in (200, 201, 204):
            raise RuntimeError(f"Upload failed {resp.status}: {resp.read()[:500]}")
    return target["resourceUrl"]


def build_body(p: dict) -> str:
    title = p["title_en"]
    title_ar = p["title_ar"]
    price_fmt = f"SAR {float(p['price']):,.0f}"
    return f"""<p><span>Bring refined living-room luxury into your home with </span><strong><span>{title}</span></strong><span>, a modern tagam qanab sofa designed around {p['design_note'].rstrip('.')}. Upholstered in {p['fabric']} in a {p['color']} finish, with {p['form']}. Styled with {p['accents']}, it delivers contemporary showroom presence made for Saudi homes, majlis halls, and villa living rooms.</span></p>
<p><span>Crafted for everyday comfort and lasting elegance, {title} pairs high-quality modern seating with carefully considered proportions. Standard size {p['dims']}; seat height {p['seat_height_cm']} cm. A natural centrepiece for modern, warm, and hospitality-minded interiors.</span></p>
<p dir="rtl"><strong>{title_ar}</strong> — طقم قناب فاخر بروح عصرية، مصمم حول {p['design_note']}. منجد بـ {p['fabric']} بلون {p['color']}، وبشكل {p['form']}. مزود بـ {p['accents']}، ليمنحك حضوراً فاخراً يناسب المنازل السعودية العصرية، المجالس، وغرف معيشة الفلل.</p>
<h2><span>Key Features | المميزات الرئيسية</span></h2>
<ul>
<li><p><strong><span>Colour | اللون:</span></strong><span> {p['color']}.</span></p></li>
<li><p><strong><span>Fabric | القماش:</span></strong><span> {p['fabric']}.</span></p></li>
<li><p><strong><span>Form | الشكل:</span></strong><span> {p['form']}.</span></p></li>
<li><p><strong><span>Accents | الإكسسوارات:</span></strong><span> {p['accents']}.</span></p></li>
<li><p><strong><span>Dimensions | المقاسات:</span></strong><span> {p['dims']}. {p['dims_ar']}.</span></p></li>
<li><p><strong><span>Seat Height | ارتفاع المقعد:</span></strong><span> {p['seat_height_cm']} cm. {p['seat_height_cm']} سم.</span></p></li>
<li><p><strong><span>Tagam Qanab Style | أسلوب الطقم القناب:</span></strong><span> Modern high-quality 3-seater sofa, standard 2.20 meter. طقم قناب عصري فاخر ثلاثي المقاعد بمقاس قياسي ٢٫٢٠ متر.</span></p></li>
<li><p><strong><span>Price | السعر:</span></strong><span> {price_fmt}.</span></p></li>
</ul>
<h2><span>Perfect For | مثالية لـ</span></h2>
<ul>
<li><p><span>Luxury Living Rooms | غرف المعيشة الفاخرة</span></p></li>
<li><p><span>Majlis &amp; Family Spaces | المجالس والمساحات العائلية</span></p></li>
<li><p><span>Villas &amp; Apartments | الفلل والشقق</span></p></li>
<li><p><span>Contemporary &amp; Minimal Interiors | الديكورات العصرية والبسيطة</span></p></li>
<li><p><span>Warm Lifestyle Homes | المنازل الدافئة والعصرية</span></p></li>
</ul>
<h2><span>Make a Statement in Modern Living | أضف لمسة مميزة لمساحتك</span></h2><p><strong><span>English:</span></strong><span> Elevate your living space with {title} — tagam qanab comfort, luxury fabric, and a silhouette that feels collected and current.</span></p><p dir="rtl"><strong>العربية:</strong> ارتقِ بجمال غرفة معيشتك مع {title_ar} — راحة الطقم القناب، قماش فاخر، وتصميم يمنح مساحتك حضوراً عصرياً متكاملاً.</p>"""


def tags_for(p: dict) -> list[str]:
    return [
        "Comfort Forward 2026",
        "Tagam Qanab 2026",
        "tagam qanab",
        "طقم قناب",
        "Majalis Al Farah",
        "qanab",
        "قنب",
        "sofa",
        "sofas",
        "أرائك",
        "أريكة",
        "كنب",
        p["slug"],
        p["color"],
        "3 seater",
        "2.20 meter",
    ]


ANGLE_META = [
    ("front", "front view"),
    ("angle", "angle view"),
    ("side", "side view"),
    ("detail-en", "English details"),
    ("detail-ar", "Arabic details"),
]


def ensure_collection(token: str) -> tuple[str, int]:
    """Create Tagam Qanab collection if missing. Returns (gid, rest_id)."""
    existing = rest(token, "GET", "/custom_collections.json?handle=tagam-qanab")
    cols = existing.get("custom_collections") or []
    if cols:
        c = cols[0]
        return f"gid://shopify/Collection/{c['id']}", c["id"]

    body = {
        "custom_collection": {
            "title": "Tagam Qanab – طقم قناب",
            "handle": "tagam-qanab",
            "body_html": (
                "<p>High-quality modern tagam qanab sofas — contemporary 3-seater living-room sets "
                "in soft bouclé, textured weaves, and refined neutrals. Standard size "
                "<strong>2.20 meter</strong>. Luxury comfort for Saudi homes and villa interiors.</p>"
                "<p dir=\"rtl\">أطقم قناب عصرية فاخرة — كنب ثلاثي المقاعد بتصاميم حديثة وأقمشة بوكليه "
                "ونسيج فاخر بألوان محايدة. المقاس القياسي <strong>٢٫٢٠ متر</strong>. راحة فاخرة "
                "للمنازل السعودية وغرف معيشة الفلل.</p>"
            ),
            "sort_order": "manual",
            "published": True,
        }
    }
    created = rest(token, "POST", "/custom_collections.json", body)["custom_collection"]
    print(f"Created collection {created['id']} handle={created['handle']}")
    return f"gid://shopify/Collection/{created['id']}", created["id"]


def publish_resource(token: str, resource_gid: str) -> None:
    q = """
    mutation publish($id: ID!, $input: [PublicationInput!]!) {
      publishablePublish(id: $id, input: $input) {
        userErrors { field message }
      }
    }
    """
    data = gql(
        token,
        q,
        {
            "id": resource_gid,
            "input": [{"publicationId": ONLINE_STORE_PUB}, {"publicationId": POS_PUB}],
        },
    )
    errs = data["data"]["publishablePublish"]["userErrors"]
    if errs:
        print("publish warnings:", errs)


def create_product(token: str, p: dict, collection_gid: str, collection_rest_id: int) -> str:
    handle = f"{p['slug']}-tagam-qanab"
    title = f"{p['title_en']} | {p['title_ar']}"
    image_files = []
    for angle, _ in ANGLE_META:
        path = IMAGES_DIR / f"{p['num']:02d}-{p['slug']}-{angle}.jpg"
        if not path.exists():
            # also accept .png then convert expectation
            alt = IMAGES_DIR / f"{p['num']:02d}-{p['slug']}-{angle}.png"
            if alt.exists():
                path = alt
            else:
                raise FileNotFoundError(path)
        image_files.append(path)

    # Prefer GraphQL productCreate + media
    media_inputs = []
    for path, (angle, label) in zip(image_files, ANGLE_META):
        print(f"  uploading {path.name} ...")
        resource_url = staged_upload(token, path)
        media_inputs.append(
            {
                "originalSource": resource_url,
                "alt": f"{p['title_en']} — {label}",
                "mediaContentType": "IMAGE",
            }
        )
        time.sleep(0.3)

    q = """
    mutation productCreate($product: ProductCreateInput!, $media: [CreateMediaInput!]) {
      productCreate(product: $product, media: $media) {
        product {
          id
          handle
          variants(first: 1) { edges { node { id } } }
        }
        userErrors { field message }
      }
    }
    """
    product_input = {
        "title": title,
        "handle": handle,
        "descriptionHtml": build_body(p),
        "vendor": "Majalis Alfarah",
        "productType": "Sofa",
        "tags": tags_for(p),
        "status": "ACTIVE",
        "collectionsToJoin": [collection_gid],
    }
    data = gql(token, q, {"product": product_input, "media": media_inputs})
    payload = data["data"]["productCreate"]
    if payload["userErrors"]:
        raise RuntimeError(payload["userErrors"])
    product = payload["product"]
    variant_id = product["variants"]["edges"][0]["node"]["id"]

    # Set price via productVariantsBulkUpdate
    qv = """
    mutation variantsBulkUpdate($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
      productVariantsBulkUpdate(productId: $productId, variants: $variants) {
        productVariants { id sku price }
        userErrors { field message }
      }
    }
    """
    vdata = gql(
        token,
        qv,
        {
            "productId": product["id"],
            "variants": [
                {
                    "id": variant_id,
                    "price": p["price"],
                    "compareAtPrice": p["compare"],
                    "inventoryItem": {"sku": p["sku"]},
                }
            ],
        },
    )
    verrs = vdata["data"]["productVariantsBulkUpdate"]["userErrors"]
    if verrs:
        print("variant warnings:", verrs)

    publish_resource(token, product["id"])

    # Ensure collect exists (collectionsToJoin should handle it)
    print(f"Created {title} -> {product['id']}")
    return product["id"]


def update_menu(token: str, collection_gid: str) -> None:
    """Insert Tagam Qanab menu item immediately below Jalsa Qanab."""
    q = """
    query {
      menu(id: "%s") {
        id handle title
        items { title type resourceId url items { title type resourceId url } }
      }
    }
    """ % MENU_ID
    menu = gql(token, q)["data"]["menu"]
    items = menu["items"]

    # Already present?
    for it in items:
        if it.get("resourceId") == collection_gid or "tagam" in (it.get("title") or "").lower():
            print("Menu already has Tagam Qanab")
            return

    new_items = []
    inserted = False
    for it in items:
        new_items.append(it)
        title = (it.get("title") or "").lower()
        rid = it.get("resourceId") or ""
        if (not inserted) and ("jalsa" in title or rid.endswith("/540491383083")):
            new_items.append(
                {
                    "title": "Tagam Qanab – طقم قناب",
                    "type": "COLLECTION",
                    "resourceId": collection_gid,
                    "items": [],
                }
            )
            inserted = True

    if not inserted:
        # fallback: after Classic / before Sofas
        rebuilt = []
        for it in new_items:
            rebuilt.append(it)
            if "jalsa" in (it.get("title") or "").lower():
                rebuilt.append(
                    {
                        "title": "Tagam Qanab – طقم قناب",
                        "type": "COLLECTION",
                        "resourceId": collection_gid,
                        "items": [],
                    }
                )
                inserted = True
                break
        new_items = rebuilt if inserted else new_items + [
            {
                "title": "Tagam Qanab – طقم قناب",
                "type": "COLLECTION",
                "resourceId": collection_gid,
                "items": [],
            }
        ]

    # Normalize for MenuItemUpdateInput — drop url on typed items
    def norm(it: dict) -> dict:
        out = {
            "title": it["title"],
            "type": it["type"],
            "items": [norm(x) for x in (it.get("items") or [])],
        }
        if it.get("resourceId"):
            out["resourceId"] = it["resourceId"]
        if it["type"] == "HTTP" and it.get("url"):
            out["url"] = it["url"]
        return out

    items_input = [norm(it) for it in new_items]
    mu = """
    mutation menuUpdate($id: ID!, $title: String!, $handle: String!, $items: [MenuItemUpdateInput!]!) {
      menuUpdate(id: $id, title: $title, handle: $handle, items: $items) {
        menu { id }
        userErrors { field message }
      }
    }
    """
    data = gql(
        token,
        mu,
        {
            "id": MENU_ID,
            "title": menu["title"],
            "handle": menu["handle"],
            "items": items_input,
        },
    )
    errs = data["data"]["menuUpdate"]["userErrors"]
    if errs:
        raise RuntimeError(errs)
    print("Menu updated: Tagam Qanab placed below Jalsa Qanab")


def main() -> int:
    products = json.loads(PRODUCTS_JSON.read_text(encoding="utf-8"))
    only = None
    if len(sys.argv) > 1:
        only = {int(x) for x in sys.argv[1].split(",")}

    token = get_token()
    print("Authenticated")
    coll_gid, coll_rest = ensure_collection(token)
    publish_resource(token, coll_gid)
    update_menu(token, coll_gid)

    # Skip products that already exist
    existing_handles = set()
    since_id = 0
    while True:
        path = f"/products.json?limit=250&fields=id,handle&since_id={since_id}"
        batch = rest(token, "GET", path).get("products") or []
        if not batch:
            break
        for pr in batch:
            existing_handles.add(pr["handle"])
            since_id = max(since_id, pr["id"])
        if len(batch) < 250:
            break

    for p in products:
        if only and p["num"] not in only:
            continue
        handle = f"{p['slug']}-tagam-qanab"
        if handle in existing_handles:
            print(f"Skip existing {handle}")
            continue
        print(f"\n=== Product {p['num']}: {p['title_en']} ===")
        create_product(token, p, coll_gid, coll_rest)
        time.sleep(0.5)

    print("\nDone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
