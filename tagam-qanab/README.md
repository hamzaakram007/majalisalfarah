# Tagam Qanab – طقم قناب

Modern high-quality **3-seater** sofa sets for Majalis Alfarah Shopify store.

- Collection handle: `tagam-qanab`
- Standard size: **2.20 meter**
- Pattern matches **Jalsa Qanab**: each product has 5 images (front / angle / side / English details / Arabic details)
- Catalog currently holds 22 products (`MAJ-TQN-01` … `MAJ-TQN-22`)

## Layout

```
tagam-qanab/
  products/
    products.json          # catalog definitions
    images/                # 01-..-22-*-{front,angle,side,detail-en,detail-ar}.jpg
  scripts/
    make_detail_cards.py   # EN/AR callout overlays
    deploy_to_shopify.py   # Admin API create + publish
    normalize_images.py    # resize to 1152×864 JPEG
```

## Deploy

```bash
export SHOPIFY_STORE=0uekra-zs.myshopify.com
export SHOPIFY_CLIENT_ID=...
export SHOPIFY_CLIENT_SECRET=...
# or SHOPIFY_ACCESS_TOKEN=...

python3 scripts/normalize_images.py
python3 scripts/make_detail_cards.py
python3 scripts/deploy_to_shopify.py
```

Menu item is placed directly under **Jalsa Qanab – جلسة قناب**.

## Collection title (live theme)

Storefront collection H1 uses bilingual split lines so English and Arabic never overlap:

- English: **Tagam Qanab**
- Arabic: **أطقم القناب** (clearer than طقم قناب)

Theme changes (Shopify Admin theme `majalisalfarah`):

- `blocks/collection-title.liquid` — splits `EN – AR` titles onto two isolated lines
- `templates/collection.json` — collection heading uses the `collection-title` block

Reference copy of the liquid fix: `theme/collection-title.liquid`.
