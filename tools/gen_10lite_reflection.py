"""Regenerate all 10-Lite glass imagery with a beautiful exterior-landscape
reflection on the glass, replacing the old factory-reflection cutout and the
flat/transparent see-through glass in the room scenes.

Reads GEMINI_API_KEY from env or D:/yt-shorts-generator/.env (authorized by user).
"""
import base64
import json
import os
import sys
import time
import urllib.request
import urllib.error

DOOR_REF = r"D:\arden-doors\brochure-v3\assets\doors\10-lite.jpg"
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

GLASS_RULE = (
    "CRITICAL - the glass: every one of the 10 panes must be OPAQUE with a beautiful "
    "soft REFLECTION of an exterior landscape - warm sky, distant trees, soft daylight "
    "- as if the glass were a gentle mirror, like a window reflecting sunset outdoors. "
    "The reflection must be strong enough that you CANNOT see through the glass at all: "
    "no room contents, furniture, shelves, boxes, pallets, ladders, workshop equipment, "
    "walls or floor behind the door may be visible through any pane, only sky and "
    "landscape tones. Treat the glass as a mirror facing outward, not a window looking "
    "inward. This rule applies to the room BEHIND the door - whatever is on the other "
    "side of this door must be completely hidden by the reflection."
)

FIDELITY = (
    "Photorealistic editorial interior photograph for a premium door brand. "
    "CRITICAL: the door must appear EXACTLY as in the attached photo - identical "
    "10-pane grid layout, proportions, white primed finish. Do not redesign or "
    "simplify. Full door visible, installed in a doorframe with architrave. "
    + GLASS_RULE +
    " No people, no text, no watermarks, no logos."
)

JOBS = {
    "10-lite": (
        "4:3",
        FIDELITY + " Scene: a garden-room home office at golden hour - desk with "
        "sketchbooks, trailing plants on shelves, pale timber floor. The low warm "
        "evening sun is behind the door outside, exactly like the breakfast-nook "
        "reference style: this backlighting is what turns the glass into a mirror, "
        "so the panes glow with warm sunset color and reflect sky and treetops, "
        "identical technique to a window facing a sunset.",
    ),
    "10-lite-alt": (
        "4:3",
        FIDELITY + " Scene: a sunroom breakfast nook - round marble bistro table with "
        "coffee and croissants, bentwood chairs, terracotta floor tiles, midday light.",
    ),
    "10-lite-clean": (
        "9:16",
        "Studio product photograph of this EXACT door - identical 10-pane layout, "
        "proportions, white primed finish, unaltered. Straight-on view, full door "
        "filling the frame, on a plain seamless light-grey studio background with a "
        "soft floor shadow. " + GLASS_RULE + " No text, no watermark.",
    ),
}


def generate(name, aspect, prompt):
    b64 = base64.b64encode(open(DOOR_REF, "rb").read()).decode()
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
            out = os.path.join(OUT_DIR, name + "-refl.png")
            open(out, "wb").write(base64.b64decode(part["inlineData"]["data"]))
            return out
    raise RuntimeError("no image part: " + json.dumps(resp)[:300])


targets = sys.argv[1:] or list(JOBS)
for name in targets:
    out = os.path.join(OUT_DIR, name + "-refl.png")
    if os.path.exists(out):
        print(name, "exists, skip")
        continue
    for attempt in range(4):
        try:
            aspect, prompt = JOBS[name]
            p = generate(name, aspect, prompt)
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
