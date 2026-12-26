"""Bilder von Nico und Otto (Stimmung x Armstellung x Mund x Blinzeln) -> assets/team/s/<wer>_<stimmung>_<arm>_<mund>.png. Nur neu bauen, wenn sich die Figuren aendern: python3 tools/team/sprites.py"""
import base64, functools, http.server, os, threading, cv2, numpy as np
from playwright.sync_api import sync_playwright as P
H = os.path.dirname(os.path.abspath(__file__)); Z = os.path.join(H, "../../assets/team/s/"); S = .48
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=H)); threading.Thread(target=srv.serve_forever, daemon=True).start()
# Blick geht nach oben zum Spiel; l = linker, r = rechter Arm im Bild (zwei Stellungen wechseln sich ab)
R = [0, 0, -.1]; r0 = [0, 0, .1]
M = {"idle": (dict(e=1, br=.5, py=-.65, m=.6), [(R, r0)]),
     "rat": (dict(e=1.15, br=1, ba=-.1, py=-.7, m=1), [([-2.6, 0, -.3], r0), ([-2.75, 0, -.12], r0)]),
     "jubel": (dict(e=1.1, br=1.1, ba=-.2, py=-.6, m=1.1), [([-2.8, 0, -.35], [-2.8, 0, .35]), ([-2.5, 0, -.5], [-2.5, 0, .5])]),
     "schock": (dict(e=1.3, br=1.2, ba=.6, py=-.6, m=-.7, pu=.5), [([-1.9, 0, .3], [-1.9, 0, -.3])]),
     "traurig": (dict(e=.85, br=.5, ba=.8, py=.1, m=-1, pu=.9), [([0, 0, 0], [0, 0, 0])]),
     "stolz": (dict(e=.7, br=.4, ba=-.1, py=-.3, m=1.15, b1=.9), [(R, [-2.6, 0, .25]), (R, [-2.45, 0, .1])]),
     "skeptisch": (dict(e=.75, br=.1, ba=.35, py=-.25, m=-.25, b1=1.3), [(R, r0)])}
with P() as p:
    b = p.chromium.launch(args=["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]); g = b.new_page(viewport={"width": 1080, "height": 1920}); g.on("pageerror", lambda e: print("ERR", e))
    g.goto(f"http://127.0.0.1:{srv.server_port}/scene.html"); g.wait_for_function("window.ready", timeout=60000)
    for who, k in (("nico", 1), ("otto", -1)):
        for n, (f, A) in M.items():
            for ai, (al, ar) in enumerate(A):
                if k < 0: al, ar = ([ar[0], 0, -ar[2]], [al[0], 0, -al[2]])
                for mi, o in enumerate((0, .4, .8, "z")):
                    q = dict(f, px=.35 * k if f["py"] < 0 else 0, o=0 if o == "z" else o)
                    if o == "z": q["e"] = .08
                    i = cv2.imdecode(np.frombuffer(base64.b64decode(g.evaluate("([w,o])=>pose(w,o)", [who, dict(ry=.32 * k, hy=.12 * k, hx=-.08 if f["py"] < -.4 else 0, hz=-.05 * k if n == "skeptisch" else 0, al=al, ar=ar, f=q)]).split(",")[1]), np.uint8), -1).astype(np.float32)
                    a = i[..., 3:] / 255; i[..., :3] *= a; i = cv2.resize(i, None, fx=S, fy=S, interpolation=cv2.INTER_AREA); a = np.clip(i[..., 3:], 1, 255) / 255; i[..., :3] /= a; cv2.imwrite(f"{Z}{who}_{n}_{ai}_{mi}.png", np.clip(i, 0, 255).astype(np.uint8))
    b.close()
