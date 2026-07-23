"""Regenerate the Shaker 5 Panel main room scene: the previous generation had
an impossible phantom second door handle peeking out from behind the right
edge of the door. This regen locks the door to its real dimensions
(1 3/8" x 30" x 80", i.e. a narrow, tall leaf) and explicitly forbids any
duplicate hardware or second door/leaf.

Reads GEMINI_API_KEY from env or D:/yt-shorts-generator/.env (authorized by user).
"""
import base64
import json
import os
import sys
import time
import urllib.request
import urllib.error

DOOR_REF = r"D:\arden-doors\brochure-v3\assets\doors\shaker-5p.jpg"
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

PROMPT = (
    "Photorealistic editorial interior photograph for a premium door brand, "
    "in the style of high-end interiors magazines. "
    "CRITICAL: the door from the attached photo must appear EXACTLY as shown - identical "
    "5-panel flat layout, proportions, white primed finish. Do not redesign or simplify. "
    "CRITICAL - real-world scale: this is a standard interior door, 1 3/8 inch thick, "
    "30 inches wide and 80 inches tall - a NARROW, TALL leaf (width is well under half the "
    "height). Do not draw it wider or shorter than that real ratio. "
    "CRITICAL - hardware: the door has EXACTLY ONE lever handle, on the leading edge at "
    "standard door-handle height, and nothing else. Do NOT show a second handle, a second "
    "door, a second leaf, or any duplicate hardware anywhere in the frame, including any "
    "sliver visible behind or beside the door - the wall beside the door must be a plain "
    "flat wall with no second door or hardware of any kind. "
    "The full door must be visible in frame, installed in a single doorframe with architrave, "
    "swinging normally, geometrically consistent with the room. "
    "Scene: a wide sunlit farmhouse-style kitchen and hallway vista, big kitchen island with "
    "linen-shaded pendants, open shelving, the white shaker door standing at the end of the "
    "space, morning light raking across oak floorboards. "
    "Soft natural light, muted warm palette that complements cream, deep navy and olive green. "
    "No people, no text, no watermarks, no logos."
)


def generate():
    b64 = base64.b64encode(open(DOOR_REF, "rb").read()).decode()
    body = {
        "contents": [{"parts": [
            {"inline_data": {"mime_type": "image/jpeg", "data": b64}},
            {"text": PROMPT},
        ]}],
        "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "4:3"}},
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                  headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    resp = json.loads(urllib.request.urlopen(req, timeout=180).read())
    for part in resp["candidates"][0]["content"]["parts"]:
        if "inlineData" in part:
            out = os.path.join(OUT_DIR, "shaker-5p-fix.png")
            open(out, "wb").write(base64.b64decode(part["inlineData"]["data"]))
            return out
    raise RuntimeError("no image part: " + json.dumps(resp)[:300])


for attempt in range(4):
    try:
        p = generate()
        print("shaker-5p OK", os.path.getsize(p) // 1024, "KB")
        break
    except urllib.error.HTTPError as e:
        detail = e.read()[:200].decode(errors="replace")
        print("HTTP", e.code, "attempt", attempt + 1, detail)
        if e.code in (429, 500, 503):
            time.sleep(15 * (attempt + 1))
        else:
            break
    except Exception as e:
        print("ERR", str(e)[:200])
        time.sleep(5)
