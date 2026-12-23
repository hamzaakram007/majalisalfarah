# Moqada Qanab – مقعدة قناب

Modern low-profile sofa collection for [majalisalfarah.shop](https://majalisalfarah.shop/collections/moqada-qanab).

Deployed the same way as **Jalsa Qanab**: 22 products × 5 images (front, angle, side, English detail, Arabic detail).

## Contents

- `products/products.json` — catalog (EN/AR names, specs, prices, SKUs)
- `products/images/` — 110 product images (1152×864)
- `products/references/` — style reference photos
- `scripts/make_detail_cards.py` — EN/AR labeled detail overlays
- `scripts/deploy_shopify.py` — Shopify Admin API deploy

## Image set per product

| Position | File suffix | Purpose |
|----------|-------------|---------|
| 1 | `*-front.jpg` | Front product shot |
| 2 | `*-angle.jpg` | Three-quarter angle |
| 3 | `*-side.jpg` | Side profile |
| 4 | `*-detail-en.jpg` | Spec callouts in English |
| 5 | `*-detail-ar.jpg` | Spec callouts in Arabic |

All descriptions highlight: **special cotton wool in the back seat for comfort**.

## SKUs

`MAJ-MQN-01` … `MAJ-MQN-22`

## Redeploy

```bash
export SHOPIFY_SHOP=0uekra-zs.myshopify.com
export SHOPIFY_ACCESS_TOKEN=...   # from client_credentials grant
export SHOPIFY_LOCATION_ID=117056799019
export SHOPIFY_ONLINE_PUB=321440710955
python3 scripts/deploy_shopify.py
```
