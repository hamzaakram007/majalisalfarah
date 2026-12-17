# Jalsa Qanab — جلسة قناب

Modern low-profile majlis / jalsa sofa collection for Majalis Alfarah: **15 products × 5 photos = 75 images**.

Each product includes:

| Shot | Suffix | Description |
|------|--------|-------------|
| Front | `*-front.jpg` | Straight-on lifestyle product view |
| Angle | `*-angle.jpg` | Three-quarter / 45° depth view |
| Side | `*-side.jpg` | Side profile |
| Detail EN | `*-detail-en.jpg` | Feature callouts in English |
| Detail AR | `*-detail-ar.jpg` | Feature callouts in Arabic |

## Style

Contemporary **jalsa qanab**: low-to-floor modular seating, soft rounded/cloud forms, bouclé and textured weaves, cream/neutral palettes with sage, navy, charcoal, and wood-tray accents. Standard size **6 meters**.

## Browse

- [index.html](index.html) — collection landing
- [all-angles.html](all-angles.html) — every product with all 5 photos
- [products/](products/) — individual product pages

```bash
cd jalsa-qanab-collection
python3 -m http.server 8768
```

Visit http://localhost:8768

## Data & upload

- `products/products.json` — names (EN/AR), materials, dimensions, prices, image paths
- `products/references/` — client moodboard photos
- `products/images/` — catalog photography
- `upload_to_shopify.py` — creates products, attaches images, adds to Jalsa Qanab collection

```bash
export SHOPIFY_SHOP=0uekra-zs.myshopify.com
export SHOPIFY_TOKEN=...   # or use /tmp/shopify_token.txt
export SHOPIFY_COLLECTION_ID=...  # Jalsa Qanab collection id
python3 upload_to_shopify.py
```

## Products

1. Cream Bouclé Cloud U  
2. Oak Tray Living L  
3. Oatmeal Chocolate L  
4. Sage Bridge Ottoman  
5. Greige Blue Accent  
6. Dark Wood Tray L  
7. Bouclé Palette Suite  
8. Sultan Cream Luxe  
9. Dual Bridge Stool Set  
10. Navy Deep Block  
11. Heather Walnut Modular  
12. Taupe Channel Majlis  
13. Ivory Fluted Nest  
14. Charcoal Cloud Chaise  
15. Sandstone Wood Inset  
