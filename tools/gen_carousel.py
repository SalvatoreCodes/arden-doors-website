"""Second (alt) room scene per door for product-page carousels.

Distinct environments from brochure-v3 gen_rooms.py scenes.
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
OUT_DIR = r"D:\arden-doors\website\raw-alt"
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

BASE_STYLE = (
    "Photorealistic editorial interior photograph for a premium door brand website, "
    "in the style of high-end interiors magazines. "
    "CRITICAL: the door from the attached photo must appear EXACTLY as shown - identical panel layout, "
    "proportions, color, finish and texture. Do not redesign, recolor or simplify the door. The full door "
    "must be visible in frame, installed in a doorframe with architrave. "
    "This is a WIDE lifestyle scene: show a generous slice of the room and its life - furniture, light, "
    "texture, atmosphere - with the door as a natural, clearly visible part of the composition rather than "
    "a tight close-up of the door alone. "
    "Soft natural light, layered styling, muted warm palette that complements cream, deep navy and olive green. "
    "No people, no text, no watermarks, no logos."
)

# name: (aspect, scene) - all environments differ from brochure-v3 scenes
SCENES = {
    "shaker-5p":    ("4:3", "Scene: a coastal entry hall - panelled tongue-and-groove walls, a long oak bench with woven baskets beneath, straw hats on pegs, seagrass runner, the white five-panel shaker door at the end of the hall, bright seaside daylight."),
    "ovo-2p":       ("4:3", "Scene: a calm family bathroom corridor - freestanding bathtub glimpsed through the opening beside, fluted glass wall light, honed stone floor, potted fern, the white two-panel door softly lit by a frosted window."),
    "mexicano":     ("4:3", "Scene: a bright modern kitchen - pale stone worktop with a bowl of lemons in the foreground, brass tap over a ceramic sink, the white vertically-grooved door leading to a pantry, midday sun through a steel-framed window."),
    "vancouver":    ("4:3", "Scene: a quiet architect's home studio - long white desk with a single monitor and rolls of drawings, cork pinboard wall, concrete floor with a wool rug, the white horizontal-groove door on the side wall, cool north light."),
    "10-lite":      ("4:3", "Scene: a sunroom breakfast nook - round marble bistro table with coffee and croissants, bentwood chairs, terracotta floor tiles, the white glazed 10-pane door open onto the room. Through the glass panes: ONLY a soft sunlit green garden with foliage, nothing else visible through the glass."),
    "louver":       ("4:3", "Scene: a breezy coastal laundry room - stacked folded linens on open shelves, a rattan basket of towels, hanging eucalyptus, limewash walls, the white louvered door half in sunlight casting slatted shadows on terracotta tiles."),
    "versailes-3p": ("4:3", "Scene: a classical master bedroom - upholstered headboard with crisp white bedding, bedside lamps glowing softly, panelled walls painted warm ivory, a chandelier, the white three-panel raised-mould door in the panelled wall, gentle morning light."),
    "amsterdam-3p": ("4:3", "Scene: an elegant townhouse corridor - slim console table with a stone lamp and stack of books, large round mirror, chevron oak floor, the two doors (white and black versions, exactly as photographed) facing each other across the corridor, soft window light at the end."),
    "eindhoven-1p": ("4:3", "Scene: a boutique dressing corridor with a gentle arched ceiling - full-height wardrobes in warm ivory, a velvet ottoman, brass rail lighting, the two doors (white and black versions, exactly as photographed) side by side at the end wall, warm evening glow. IMPORTANT: each door face has exactly ONE single large shaped recessed panel framed by a classic picture-frame moulding running nearly the full height of the door - not two panels, not multiple panels, exactly as in the attached photo."),
    "tribeca-3p":   ("4:3", "Scene: a dramatic dark-plaster bedroom - low platform bed with charcoal linen, sculptural floor lamp, abstract canvas leaning on the wall, smoked oak floor, the black three-panel door standing bold against the deep-toned wall, dusk light through sheer curtains."),
    "nero-2-panel": ("4:3", "Scene: a bright architectural landing with warm daylight from a tall side window - pale limewashed walls, a travertine bench, olive branch in a stone vase, oak floor, the black door standing out crisply against the light wall as the centrepiece. The door must be clearly lit and fully readable, not lost in shadow. IMPORTANT: the door face is a grid of small square recessed panels exactly as in the attached photo - reproduce the exact panel grid layout, count and proportions."),
    "melbourne":    ("4:3", "Scene: a serene spa-like bathroom - ribbed oak vanity with twin stone basins, large frameless mirror, travertine walls, soft towels rolled in a niche, the ribbed oak door harmonising with the vanity, steam-soft warm light."),
    "holdenby":     ("4:3", "Scene: a countryside boot room - waxed jackets on iron hooks, leather boots lined beneath a bench, a sleeping dog basket, brick floor, the vertical-board oak door leading outside, low golden afternoon light."),
    "oak-3p":       ("4:3", "Scene: a heritage hotel corridor - deep green painted walls with picture-frame moulding, brass wall sconces, a runner carpet over dark timber floors, the dark oak three-panel door with a brass number plaque wall beside it, warm intimate light."),
    "model-1":      ("4:3", "Scene: a penthouse lounge at golden hour - low italian sofa, smoked glass coffee table, floor-to-ceiling windows with city haze beyond, the herringbone oak veneer door on a plaster feature wall, long warm shadows. IMPORTANT: the herringbone pattern is FINE and DENSE - many narrow oak strips forming many small chevron rows exactly as in the attached photo, not a few large chunky chevrons. Match the strip width and chevron density of the photo precisely."),
}


def generate(name, aspect, scene):
    img_path = os.path.join(DOORS_DIR, name + ".jpg")
    b64 = base64.b64encode(open(img_path, "rb").read()).decode()
    body = {
        "contents": [{
            "parts": [
                {"inline_data": {"mime_type": "image/jpeg", "data": b64}},
                {"text": BASE_STYLE + " " + scene},
            ]
        }],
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
            out = os.path.join(OUT_DIR, name + "-alt.png")
            open(out, "wb").write(base64.b64decode(part["inlineData"]["data"]))
            return out
    raise RuntimeError("no image part in response: " + json.dumps(resp)[:300])


targets = sys.argv[1:] or list(SCENES)
for name in targets:
    out = os.path.join(OUT_DIR, name + "-alt.png")
    if os.path.exists(out):
        print(name, "exists, skip")
        continue
    for attempt in range(4):
        try:
            aspect, scene = SCENES[name]
            p = generate(name, aspect, scene)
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
