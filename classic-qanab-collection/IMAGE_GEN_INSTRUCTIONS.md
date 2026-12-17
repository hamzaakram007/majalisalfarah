# Image generation instructions for Classic Qanab

Root: `/agent/repos/majalisalfarah/classic-qanab-collection`
Output dir: `products/images/`
Products: `products/products.json`
Sample detail style: `products/references/sample-detail-en.jpg` and `sample-detail-ar.jpg`

For each assigned product, generate **5 images** with `GenerateImage`:
- aspect_ratio: `4:3`
- reference_image_paths: the product's `source` reference photo PLUS sample detail images when generating detail cards

Filename must match products.json exactly (tool `filename` param). After generation, ensure files exist at:
`/agent/repos/majalisalfarah/classic-qanab-collection/products/images/<filename>`
Copy/move from wherever GenerateImage saves them if needed.

## Shot prompts

### front
Professional luxury furniture catalog photo, straight-on front view of the product described. Match the reference moodboard style closely: cream/white upholstery, dark wood or black lacquer frames, modern-classic qanab aesthetic. Bright airy Saudi luxury living room, photorealistic, high-end interior photography, no text, no watermarks, no Instagram UI.

### angle
Same product as front, three-quarter ~45° angle view showing depth and frame details. Same room lighting and materials. Photorealistic catalog photo, no text, no watermarks.

### side
Same product, clean side profile view emphasizing silhouette and legs/frame. Photorealistic catalog photo, no text, no watermarks.

### detail-en
Product detail infographic card matching sample-detail-en style: lifestyle photo of the product as background with clean white callout labels in ENGLISH ONLY pointing to features. Include labels for: Product name, Fabric, Dimensions (use product dims), Seat height, and one design note. Modern furniture catalog layout, high quality, readable English text only.

### detail-ar
Same layout as detail-en but ARABIC ONLY callouts (RTL). Labels: اسم المنتج, القماش, الأبعاد, ارتفاع المقعد, ملاحظة التصميم. Use Eastern Arabic digits for numbers where appropriate. No English text on the image.

Use product fields from products.json for accurate materials/colors/dims in prompts.
