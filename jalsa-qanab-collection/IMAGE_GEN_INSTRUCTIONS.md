# Image generation instructions for Jalsa Qanab

Root: `/agent/repos/majalisalfarah/jalsa-qanab-collection`
Output dir: `products/images/`
Products: `products/products.json`
Sample detail style: `products/references/sample-detail-en.jpg` and `sample-detail-ar.jpg`

For each assigned product, generate **5 images** with `GenerateImage`:
- aspect_ratio: `4:3`
- reference_image_paths: the product's `source` reference photo PLUS sample detail images when generating detail cards

Filename must match products.json exactly (tool `filename` param). After generation, ensure files exist at:
`/agent/repos/majalisalfarah/jalsa-qanab-collection/products/images/<filename>`
Copy/move from wherever GenerateImage saves them if needed.

## Style brief

Modern **jalsa qanab** = contemporary low-profile Arabic majlis seating:
- Low to the floor, deep modular blocks, soft rounded/cloud edges
- Premium textured fabrics (bouclé, chenille, heavy weave)
- Neutral luxury palettes (cream, ivory, greige, navy, charcoal, sage accents)
- Optional integrated wood trays / ottoman tables
- Bright airy Saudi luxury living rooms or clean showroom floors
- Standard size: **6 meters** total seating configuration

## Shot prompts

### front
Professional luxury furniture catalog photo, straight-on front view of the product described. Match the reference moodboard style closely: modern low-profile jalsa / majlis modular sofa, high-quality textured fabric, expansive 6-meter scale. Bright airy Saudi luxury living room or polished showroom, photorealistic, high-end interior photography, no text, no watermarks, no Instagram UI.

### angle
Same product as front, three-quarter ~45° angle view showing depth, modular blocks, and any wood trays/ottomans. Same room lighting and materials. Photorealistic catalog photo, no text, no watermarks.

### side
Same product, clean side profile view emphasizing low silhouette, seat depth, and arm thickness. Photorealistic catalog photo, no text, no watermarks.

### detail-en
Product detail infographic card matching sample-detail-en style: lifestyle photo of the product as background with clean white callout labels in ENGLISH ONLY pointing to features. Include labels for: Product name, Fabric, Dimensions (use product dims — emphasize 6 Meter), Seat height, and one design note. Modern furniture catalog layout, high quality, readable English text only.

### detail-ar
Same layout as detail-en but ARABIC ONLY callouts (RTL). Labels: اسم المنتج, القماش, الأبعاد, ارتفاع المقعد, ملاحظة التصميم. Use Eastern Arabic digits for numbers where appropriate. Mention ٦ أمتار for size. No English text on the image.

Use product fields from products.json for accurate materials/colors/dims in prompts.

## Uniqueness rule (critical)

Each product must look like a **different sofa**, not a renamed twin.
- Do NOT reuse the cream bouclé + sage pillows + fluted nesting tables + wavy mirror scene.
- Match the assigned product's colour, fabric, and form exactly.
- Change room setting, coffee table style, and accent palette so products are visually distinct at thumbnail size.
- New products 16–22 must also differ from products 01–15 (no navy deep block twin, no cream bouclé U twin, no oatmeal chocolate L twin).
- Crop Instagram UI / phone chrome out of moodboard refs; product photos must not include phone screenshots.
