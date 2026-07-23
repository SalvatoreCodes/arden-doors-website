"""Regenerate 6 images flagged as inaccurate to their real product reference:
- hero-melbourne, hero-mexicano: homepage hero loop stills
- melbourne, melbourne2: Melbourne door room scenes
- nero-2-panel-alt: looked pasted-in, no shadow integration
- tribeca-3p: bottom ~12% of frame was a blank white truncation bug

Rule going forward: match the reference cutout's rib/panel geometry closely,
and only include door hardware if the reference cutout actually shows a
handle installed.

Reads GEMINI_API_KEY from env or D:/yt-shorts-generator/.env (authorized by user).
"""
import base64
import json
import os
import sys
import time
import urllib.request
import urllib.error

DOORS_DIR = r"D:\arden-doors\brochure-v3\assets\doors"
OUT_DIR = r"D:\arden-doors\website\tools\raw-v3"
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

MELBOURNE_GEOM = (
    "CRITICAL - exact door surface match: the attached reference photo shows a ribbed "
    "white oak veneer door with MANY thin, closely-spaced vertical ribs (dozens of fine "
    "grooves, not a dozen wide ones), natural wavy oak grain, and a visible diagonal grain "
    "shift in the right portion of the door. Match this rib density and spacing precisely - "
    "do not draw wider or more widely-spaced ribs than the reference. "
    "CRITICAL - no hardware: this exact door model ships with NO handle, lever, knob, or any "
    "hardware of any kind - it is a bare veneer slab, full stop, matching the reference photo "
    "exactly. Never invent a handle even though doors conventionally have one; this specific "
    "product does not, and adding one is a factual error about a real manufactured product. "
    "Scan your own output before finishing: if you drew any handle, lever, or knob anywhere on "
    "the door, remove it. "
    "CRITICAL - real-world scale: 1 3/8 inch thick, 30 inches wide, 80 inches tall - a "
    "narrow, tall leaf."
)

MEXICANO_GEOM = (
    "CRITICAL - exact door surface match: the attached reference photo shows a FLUSH FLAT "
    "white door with 4 thin continuous U-groove score lines running top to bottom, dividing "
    "the face into 5 equal vertical bands. The surface is a single continuous flat plane - "
    "there are NO raised or recessed rectangular panels, NO shadow gaps between sections, "
    "just shallow groove lines cut into one flat slab. Do not draw it as a shaker-style "
    "raised-panel door. "
    "CRITICAL - hardware: the reference photo shows ONE silver lever handle on the leading "
    "edge at standard height. Include exactly this one handle, no more. "
    "CRITICAL - real-world scale: 1 3/8 inch thick, 30-32 inches wide, 80 inches tall."
)

NERO_GEOM = (
    "CRITICAL - exact door surface match: the attached reference photo shows a matte black "
    "door with an ASYMMETRIC layout - a narrow vertical border column on one side, a wide "
    "main column on the other, crossed by two horizontal bars stacked unevenly near the "
    "lower-middle of the door. Match this exact geometric layout, not a generic even grid. "
    "CRITICAL - no hardware: this exact door model ships with NO handle, lever, knob, or any "
    "hardware of any kind - it is a bare panelled slab, full stop, matching the reference photo "
    "exactly. Never invent a handle even though doors conventionally have one; this specific "
    "product does not, and adding one is a factual error about a real manufactured product. "
    "Scan your own output before finishing: if you drew any handle, lever, or knob anywhere on "
    "or behind the door, remove it. "
    "CRITICAL - real integration: the door must sit naturally in the room with a soft realistic "
    "contact shadow where it meets the floor, correct ambient occlusion in the doorframe reveal, "
    "and lighting that matches the room - it must NOT look like a flat cutout pasted over the "
    "photo. "
    "CRITICAL - real-world scale: 1 3/8 inch thick, 30 inches wide, 80 inches tall."
)

TRIBECA_GEOM = (
    "CRITICAL - exact door surface match: the attached reference photo shows a matte black "
    "door with THREE horizontal panels - a tall top panel, a shorter middle panel with a "
    "narrow vertical inset detail on its left side only, and a tall bottom panel. Match this "
    "exact panel layout. "
    "CRITICAL - no hardware: this exact door model ships with NO handle, lever, knob, or any "
    "hardware of any kind - it is a bare panelled slab, full stop, matching the reference photo "
    "exactly. Never invent a handle even though doors conventionally have one; this specific "
    "product does not, and adding one is a factual error about a real manufactured product. "
    "Scan your own output before finishing: if you drew any handle, lever, or knob anywhere on "
    "the door, remove it. "
    "CRITICAL - full frame: the final image MUST be a complete photograph filling the entire "
    "canvas edge to edge with real room content - floor, walls, furniture reaching all the way "
    "to every edge. Do NOT leave any blank, white, or empty margin/band at the top, bottom, or "
    "sides of the image. "
    "CRITICAL - real-world scale: 1 3/8 inch thick, 30 inches wide, 80 inches tall."
)

STYLE_SUFFIX = (
    " Photorealistic editorial interior photograph for a premium door brand, in the style of "
    "high-end interiors magazines. The full door must be visible in frame, installed in a "
    "single doorframe with architrave, geometrically consistent with the room. Soft natural "
    "light, muted warm palette that complements cream, deep navy and olive green. No people, "
    "no text, no watermarks, no logos."
)

JOBS = {
    "hero-melbourne": ("melbourne", "16:9", MELBOURNE_GEOM + STYLE_SUFFIX +
        " Scene: a serene japandi corridor at dusk, the ribbed oak door glowing warm under a "
        "concealed cove light, board-formed concrete wall opposite, a single olive branch in a "
        "stone vessel, deep atmospheric shadows, rain-washed window light."),
    "hero-mexicano": ("mexicano", "16:9", MEXICANO_GEOM + STYLE_SUFFIX +
        " Scene: dawn in a minimalist Scandinavian hallway, morning fog visible through a large "
        "window, the white grooved door centred in a limewashed wall, a low bench and ceramic "
        "vase, long soft shadows across pale oak boards, airy and still."),
    "melbourne": ("melbourne", "4:3", MELBOURNE_GEOM + STYLE_SUFFIX +
        " Scene: a wide organic-modern living room, curved boucle sofa, travertine coffee table "
        "with art books, tall dried grasses in a floor vase, the door in a plain painted wall "
        "beside a narrow timber-slat feature panel (not surrounding the door), golden hour sun "
        "streaking across the floor."),
    "melbourne2": ("melbourne", "4:3", MELBOURNE_GEOM + STYLE_SUFFIX +
        " Scene: a calm reading nook, low armchair with a linen throw, a floor lamp, a small "
        "side table with dried pampas grass, plain plaster wall, the door slightly ajar light "
        "spilling from the next room, afternoon light."),
    "nero-2-panel-alt": ("nero-2-panel", "4:3", NERO_GEOM + STYLE_SUFFIX +
        " Scene: a tranquil japandi tea room, low timber table with a cast-iron teapot, floor "
        "cushions, a single ikebana branch, paper lantern glow, the black panelled door in a "
        "dark timber wall, dusk light."),
    "tribeca-3p": ("tribeca-3p", "3:4", TRIBECA_GEOM + STYLE_SUFFIX +
        " Scene: a moody home bar and library at evening, amber lamplight, shelves of bottles "
        "and books, leather stools at a small marble counter, the black door glowing in warm "
        "light, cinematic shadows, floor and rug visible all the way to the bottom edge."),
}


def generate(name, door_ref, aspect, prompt):
    img_path = os.path.join(DOORS_DIR, door_ref + ".jpg")
    b64 = base64.b64encode(open(img_path, "rb").read()).decode()
    body = {
        "contents": [{"parts": [
            {"inline_data": {"mime_type": "image/jpeg", "data": b64}},
            {"text": prompt},
        ]}],
        "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect}},
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                  headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    resp = json.loads(urllib.request.urlopen(req, timeout=180).read())
    for part in resp["candidates"][0]["content"]["parts"]:
        if "inlineData" in part:
            out = os.path.join(OUT_DIR, name + "-fix.png")
            open(out, "wb").write(base64.b64decode(part["inlineData"]["data"]))
            return out
    raise RuntimeError("no image part: " + json.dumps(resp)[:300])


targets = sys.argv[1:] or list(JOBS)
for name in targets:
    out = os.path.join(OUT_DIR, name + "-fix.png")
    if os.path.exists(out):
        print(name, "exists, skip")
        continue
    for attempt in range(4):
        try:
            door_ref, aspect, prompt = JOBS[name]
            p = generate(name, door_ref, aspect, prompt)
            print(name, "OK", os.path.getsize(p) // 1024, "KB")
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
