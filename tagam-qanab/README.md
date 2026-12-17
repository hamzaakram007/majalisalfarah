# Tagam Qanab – طقم قناب

Modern high-quality **3-seater** sofa sets for Majalis Alfarah Shopify store.

- Collection handle: `tagam-qanab`
- Standard size: **2.20 meter**
- Pattern matches **Jalsa Qanab**: 15 products × 5 images (front / angle / side / English details / Arabic details)

## Layout

```
tagam-qanab/
  products/
    products.json          # catalog definitions
    images/                # 01-..-15-*-{front,angle,side,detail-en,detail-ar}.jpg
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
