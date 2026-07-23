import os
from PIL import Image

RAW = r"D:\arden-doors\website\tools\raw-v3"
OUT = r"D:\arden-doors\website\public\img"

# (source file in raw-v3, dest filename in public/img, max_w)
FILES = [
    ("hero-melbourne-fix.png", "hero-melbourne.jpg", 1920),
    ("hero-mexicano-fix.png", "hero-mexicano.jpg", 1920),
    ("shaker-5p-fix.png", "shaker-5p.jpg", 1600),  # already placed earlier, re-affirm
    ("melbourne-fix.png", "melbourne.jpg", 1600),
    ("melbourne2-nohandle.png", "melbourne2.jpg", 1600),
    ("nero-2-panel-alt-nohandle.png", "nero-2-panel-alt.jpg", 1600),
    ("tribeca-3p-nohandle.png", "tribeca-3p.jpg", 900),
]

for src, dst, max_w in FILES:
    sp = os.path.join(RAW, src)
    if not os.path.exists(sp):
        print("MISSING", src)
        continue
    im = Image.open(sp).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    dp = os.path.join(OUT, dst)
    im.save(dp, "JPEG", quality=82, optimize=True, progressive=True)
    print(dst, os.path.getsize(dp) // 1024, "KB")
