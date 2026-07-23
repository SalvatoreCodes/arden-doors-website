"""Targeted edit pass: remove a residual door handle from an already-generated
scene, in place, without re-generating the whole image (much more reliable
than fighting the model's "doors need handles" composition prior)."""
import base64
import json
import os
import sys
import time
import urllib.request
import urllib.error

IN_DIR = r"D:\arden-doors\website\tools\raw-v3"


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
    "Edit this exact photograph: the door has a handle/lever/knob on it that must be removed. "
    "Erase the handle completely and seamlessly patch that spot with the same door surface "
    "material, color, panel lines and lighting as the area immediately around it, so no trace "
    "of a handle, hole, or hardware plate remains anywhere on the door. "
    "Do not change anything else in the image: keep the room, furniture, door shape, panel "
    "layout, colors, lighting and camera framing pixel-for-pixel identical. Output the full "
    "same photograph with only the handle removed."
)

PROMPT_NERO = (
    "Edit this exact photograph: on the LEFT panel of the black door, at roughly one-third of "
    "the way down from the top, there is a small dark lever door handle mounted on the panel "
    "face, near where a horizontal bar crosses the door. It is a dark, low-contrast object "
    "against the black door, easy to miss, but it IS there - look carefully for a short "
    "protruding lever shape. Remove that handle completely and seamlessly repaint that exact "
    "spot with plain flat matte black door surface, matching the surrounding panel material, "
    "color and lighting exactly, so no lever, bump, hole, or hardware silhouette remains. "
    "Do not change anything else: keep the room, furniture, door shape, panel layout, colors, "
    "lighting and camera framing pixel-for-pixel identical. Output the full same photograph "
    "with only that handle removed."
)


def generate(name, aspect):
    src = os.path.join(IN_DIR, name + "-fix.png")
    b64 = base64.b64encode(open(src, "rb").read()).decode()
    prompt = PROMPT_NERO if name == "nero-2-panel-alt" else PROMPT
    body = {
        "contents": [{"parts": [
            {"inline_data": {"mime_type": "image/png", "data": b64}},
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
            out = os.path.join(IN_DIR, name + "-nohandle.png")
            open(out, "wb").write(base64.b64decode(part["inlineData"]["data"]))
            return out
    raise RuntimeError("no image part: " + json.dumps(resp)[:300])


JOBS = {
    "melbourne2": "4:3",
    "nero-2-panel-alt": "4:3",
    "tribeca-3p": "3:4",
}

targets = sys.argv[1:] or list(JOBS)
for name in targets:
    out = os.path.join(IN_DIR, name + "-nohandle.png")
    if os.path.exists(out):
        print(name, "exists, skip")
        continue
    for attempt in range(4):
        try:
            p = generate(name, JOBS[name])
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
