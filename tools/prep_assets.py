"""Prepare optimized web assets for the React site."""
import os
import shutil
from PIL import Image

ROOT = r"D:\arden-doors"
OUT = os.path.join(ROOT, "website", "public", "img")
os.makedirs(OUT, exist_ok=True)


def optimize(src, dst, max_w=1600, q=80):
    im = Image.open(src).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
    print(os.path.basename(dst), os.path.getsize(dst) // 1024, "KB")


# 1. already-optimized scenes from static site
SRC_STATIC = os.path.join(ROOT, "website-static-v1", "assets", "img")
for f in os.listdir(SRC_STATIC):
    shutil.copy2(os.path.join(SRC_STATIC, f), os.path.join(OUT, f))
    print("copy", f)

# 2. brochure room scenes not present in static set
ROOMS = os.path.join(ROOT, "brochure-v3", "assets", "rooms")
for name in ["amsterdam-3p", "eindhoven-1p", "10-lite-clean"]:
    src = os.path.join(ROOMS, name + ".png")
    if os.path.exists(src):
        optimize(src, os.path.join(OUT, name + ".jpg"))

# 3. door cutouts (door only, no background) for catalog + carousels
# Flat single-image-folder layout: cutouts live alongside scenes as *-cutout.jpg
CUTS = os.path.join(ROOT, "brochure-v3", "assets", "doors")
for f in os.listdir(CUTS):
    name, ext = os.path.splitext(f)
    optimize(os.path.join(CUTS, f), os.path.join(OUT, name + "-cutout.jpg"), max_w=900, q=82)

# 4. alt carousel scenes (if generated yet)
ALT = os.path.join(ROOT, "website", "tools", "raw-alt")
if os.path.exists(ALT):
    for f in os.listdir(ALT):
        optimize(os.path.join(ALT, f), os.path.join(OUT, f.replace(".png", ".jpg")))

print("done")
