"""v3 bloom-style site imagery: 3 hero scenes (16:9) + 8 wood macro textures (3:4).

Reads GEMINI_API_KEY from env or D:/yt-shorts-generator/.env (authorized by user).
Key never printed.
"""
import base64
import json
import os
import sys
import time
import urllib.request
import urllib.error

DOORS_DIR = r"D:\arden-doors\brochure-v3\assets\doors"
OUT_DIR = r"D:\arden-doors\website\raw-v3"
os.makedirs(OUT_DIR, exist_ok=True)


def load_key():
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    if k:
        return k
    env_path = r"D:\yt-shorts-generator\.env"
    if os.path.exists(env_path):
        for line in open(env_path, encoding="utf-8-sig"):
            line = line.strip()
            if line.startswith("GEMINI_API_KEY"):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    print("NO KEY FOUND")
    sys.exit(1)


KEY = load_key()
MODEL = "gemini-2.5-flash-image"

HERO_STYLE = (
    "Ultra-photorealistic 3D architectural visualization render for a premium door brand website hero, "
    "in the cinematic style of high-end archviz studios: volumetric atmosphere, soft haze, perfect global "
    "illumination, shallow depth cues, quiet mood. "
    "CRITICAL: the door from the attached photo must appear EXACTLY as shown - identical panel layout, "
    "proportions, color, finish and texture. Do not redesign, recolor or simplify the door. The full door "
    "must be visible, installed in a doorframe with architrave. "
    "WIDE cinematic composition, generous negative space, the lower-left area relatively calm so a large "
    "headline can overlay it. Muted palette complementing cream, deep navy and olive green. "
    "No people, no text, no watermarks, no logos."
)

HERO = {
    "hero-mexicano":  ("mexicano",  "Scene: dawn in a minimalist Scandinavian hallway - morning fog visible through a large window, the white vertically-grooved door centred in a limewashed wall, a low bench and ceramic vase, long soft shadows across pale oak boards, airy and still."),
    "hero-shaker-5p": ("shaker-5p", "Scene: a modern farmhouse great room at golden hour - double-height ceiling with exposed rafters, the white five-panel shaker door in a panelled wall, linen sofa in soft focus foreground, dust motes in warm light shafts."),
    "hero-melbourne": ("melbourne", "Scene: a serene japandi corridor at dusk - the ribbed oak door glowing warm under a concealed cove light, board-formed concrete wall opposite, a single olive branch in a stone vessel, deep atmospheric shadows, rain-washed window light."),
}

WOOD_STYLE = (
    "Ultra-photorealistic extreme macro photograph of a wood or engineered-panel surface, studio product "
    "photography for a premium door brand, raking soft light revealing grain and texture, shallow depth of "
    "field at the edges, muted warm tones. Full-bleed texture filling the entire frame. "
    "No people, no text, no watermarks, no logos, no props."
)

WOODS = {
    "wood-white-oak":     "Material: white oak veneer, open pore, pale golden straight grain with subtle flecking, matte 16-19% gloss waterbase finish.",
    "wood-walnut":        "Material: satin walnut veneer, rich chocolate brown with dark flowing cathedral grain, smooth prefinished satin sheen.",
    "wood-meranti":       "Material: meranti hardwood, warm reddish-brown, moderately coarse interlocked grain, lightly sanded raw timber.",
    "wood-falcata":       "Material: falcata timber, very pale cream-yellow lightweight wood, soft even grain with wide growth rings, raw sanded surface.",
    "wood-mindi":         "Material: mindi wood, light yellow-brown with gentle straight grain and occasional darker streaks, fine even texture, raw sanded surface.",
    "wood-pine":          "Material: finger-jointed pine, pale honey wood with visible knot-free finger-joint zigzag seams joining sections, smooth planed surface.",
    "wood-mdf":           "Material: primed MDF panel surface, perfectly smooth uniform white-primed face with the faintest eggshell texture under raking light, one crisp routed groove crossing the frame.",
    "wood-particleboard": "Material: particle board core, exposed cross-section of pressed wood chips in warm tan tones, dense speckled texture, clean sawn edge.",
}


def call(parts, aspect):
    body = {
        "contents": [{"parts": parts}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": aspect},
        },
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": KEY},
    )
    resp = json.loads(urllib.request.urlopen(req, timeout=180).read())
    for part in resp["candidates"][0]["content"]["parts"]:
        if "inlineData" in part:
            return base64.b64decode(part["inlineData"]["data"])
    raise RuntimeError("no image part: " + json.dumps(resp)[:300])


jobs = []
for name, (door, scene) in HERO.items():
    jobs.append((name, "16:9", door, HERO_STYLE + " " + scene))
for name, mat in WOODS.items():
    jobs.append((name, "3:4", None, WOOD_STYLE + " " + mat))

targets = sys.argv[1:]
for name, aspect, door, prompt in jobs:
    if targets and name not in targets:
        continue
    out = os.path.join(OUT_DIR, name + ".png")
    if os.path.exists(out):
        print(name, "exists, skip")
        continue
    parts = []
    if door:
        img = open(os.path.join(DOORS_DIR, door + ".jpg"), "rb").read()
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(img).decode()}})
    parts.append({"text": prompt})
    for attempt in range(4):
        try:
            data = call(parts, aspect)
            open(out, "wb").write(data)
            print(name, "OK", len(data) // 1024, "KB")
            break
        except urllib.error.HTTPError as e:
            detail = e.read()[:200].decode(errors="replace")
            print(name, "HTTP", e.code, "attempt", attempt + 1, detail)
            if e.code in (429, 500, 503):
                time.sleep(15 * (attempt + 1))
            else:
                break
        except Exception as e:
            print(name, "ERR", str(e)[:200])
            time.sleep(5)
    time.sleep(2)
print("done")
