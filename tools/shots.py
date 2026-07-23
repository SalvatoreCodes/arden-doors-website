"""Scrolled viewport screenshots of the React site via CDP (100dvh-safe).

Captures each route at desktop + mobile. Preloader plays ~2.4s on the first
navigation per session, so we wait it out.
"""
import base64
import json
import os
import subprocess
import time
import urllib.request

import websocket

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9336
OUT = r"D:\arden-doors\website\tools\shots-out"
URL = "http://localhost:8140"
ROUTES = [
    ("home", "/"),
    ("cat", "/catalog"),
    ("door", "/doors/mexicano"),
    ("doorph", "/doors/daytona-fd30"),
]

os.makedirs(OUT, exist_ok=True)

proc = subprocess.Popen([
    CHROME, "--headless=new", "--disable-gpu",
    f"--remote-debugging-port={PORT}",
    "--remote-allow-origins=*",
    "--user-data-dir=" + OUT + r"\.chrome-tmp",
    "about:blank",
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

try:
    for _ in range(40):
        try:
            tabs = json.loads(urllib.request.urlopen(f"http://localhost:{PORT}/json").read())
            break
        except Exception:
            time.sleep(0.5)
    page = next(t for t in tabs if t["type"] == "page")
    ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=120)
    mid = 0

    def send(method, params=None):
        global mid
        mid += 1
        ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") == mid:
                return msg.get("result", {})

    send("Page.enable")
    send("Runtime.enable")

    for label, vw, vh in [("desk", 1440, 900), ("mob", 390, 844)]:
        send("Emulation.setDeviceMetricsOverride", {
            "width": vw, "height": vh, "deviceScaleFactor": 1,
            "mobile": label == "mob",
        })
        first = True
        for rname, path in ROUTES:
            send("Page.navigate", {"url": URL + path})
            for _ in range(60):
                r = send("Runtime.evaluate", {
                    "expression": "document.readyState === 'complete' && document.fonts.status === 'loaded'",
                    "returnByValue": True,
                })
                if r.get("result", {}).get("value"):
                    break
                time.sleep(0.5)
            time.sleep(4.2 if first else 1.8)  # preloader plays once per session
            first = False
            total = send("Runtime.evaluate", {
                "expression": "document.body.scrollHeight", "returnByValue": True,
            })["result"]["value"]
            n = min(10, (total + vh - 1) // vh)
            for i in range(n):
                send("Runtime.evaluate", {
                    "expression": f"window.scrollTo(0, {i * vh})", "returnByValue": True,
                })
                time.sleep(0.9)
                res = send("Page.captureScreenshot", {"format": "jpeg", "quality": 74})
                with open(OUT + f"\\{label}-{rname}-{i:02d}.jpg", "wb") as f:
                    f.write(base64.b64decode(res["data"]))
            print(label, rname, "total", total, "segments", n)
    ws.close()
finally:
    proc.terminate()
