#!/usr/bin/env python3
import sys
from pathlib import Path
from PIL import Image

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
im = Image.open(src).convert('RGB').resize((1152, 864), Image.Resampling.LANCZOS)
dst.parent.mkdir(parents=True, exist_ok=True)
im.save(dst, 'JPEG', quality=90, optimize=True)
print(dst)
