# Classic Qanab — قنب كلاسيك

Modern-classic sofa collection for Majalis Alfarah: **11 products × 5 photos = 55 images**.

Each product includes:

| Shot | Suffix | Description |
|------|--------|-------------|
| Front | `*-front.jpg` | Straight-on lifestyle product view |
| Angle | `*-angle.jpg` | Three-quarter / 45° depth view |
| Side | `*-side.jpg` | Side profile |
| Detail EN | `*-detail-en.jpg` | Feature callouts in English |
| Detail AR | `*-detail-ar.jpg` | Feature callouts in Arabic |

## Style

High-contrast modern-classic qanab: cream/white upholstery, dark wood or black lacquer frames, optional cane panels, gold tips, and damask accents — based on client reference moodboard.

## Browse

- [index.html](index.html) — collection landing
- [all-angles.html](all-angles.html) — every product with all 5 photos
- [products/](products/) — individual product pages

```bash
cd classic-qanab-collection
python3 -m http.server 8767
```

Visit http://localhost:8767

## Data & upload

- `products/products.json` — names (EN/AR), materials, dimensions, prices, image paths
- `products/references/` — client moodboard photos
- `products/images/` — catalog photography
- `upload_to_shopify.py` — creates products, attaches images, adds to Classic Qanab collection

```bash
export SHOPIFY_SHOP=0uekra-zs.myshopify.com
export SHOPIFY_TOKEN=...   # or use /tmp/shopify_token.txt
export SHOPIFY_COLLECTION_ID=...  # Classic Qanab collection id
python3 upload_to_shopify.py
```

## Products

1. Crescent Ember Trim  
2. Crescent Azure Frame  
3. Damask Gold Contrast  
4. Formal Damask Majlis  
5. Trapezoid Walnut Frame  
6. Gloss Wing Pair  
7. Cane Panel Classic  
8. Sage Frame Ensemble  
9. Cane Living Suite  
10. Lacquer Curve Set
11. Carlo Channel Set
