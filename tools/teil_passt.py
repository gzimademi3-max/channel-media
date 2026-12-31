"""Brain Weather – «Welches Teil passt, A oder B?» (Test 27.12.2026, Ja des Nutzers 12:10): ein grosses Bild mit Loch, zwei Teile, 3 schnelle Runden, rund 14 s.
Grund: Studio: Merken (6 bis 12 Bilder) 26,7 und 27,2 % angesehen. Das falsche Teil ist das richtige gespiegelt, am Rand des Lochs eindeutig zu erkennen. Bilder: eigene Motive aus pixelcut_glow."""
import functools, math, random
import cv2, numpy as np
import glowkit as K, pixelcut_glow as G, rundenkit as RK
from glowkit import W, H, FPS, C
Wt = (255, 255, 255); Y = (255, 225, 80); P = 800; Q = 250; PX, PY = (W - P) // 2, 330; TY = 1345; TX = (290, 790); RATE = 3.1; AUF = 1.15; GR = (110, 255, 160)
MOTIV = [[(23, 118, 88), (12, 84, 80), (17, 100, 88)], [(10, 130, 118), (21, 62, 100), (22, 108, 104)], [(9, 138, 112), (6, 125, 118), (13, 64, 82)], [(18, 72, 108), (28, 66, 108), (26, 140, 106)], [(24, 66, 104), (8, 130, 78), (14, 66, 122)], [(2, 138, 104), (19, 64, 98), (25, 130, 78)],
         [(27, 122, 82), (30, 140, 126), (16, 64, 144)], [(31, 58, 128), (4, 60, 108), (29, 78, 112)], [(7, 122, 86), (3, 126, 70), (15, 68, 140)], [(0, 76, 102), (5, 122, 114), (11, 150, 140)],
         [(42, 50, 94), (33, 146, 98), (41, 116, 100)], [(38, 134, 126), (39, 84, 130), (37, 148, 84)], [(32, 90, 110), (36, 54, 82), (34, 142, 130)], [(43, 50, 102), (35, 104, 110), (40, 66, 72)]]   # 47 bis 50: neue Motive (Antigravity 003, Ja von Gzim 30.12.2026)
WAHL = {44: 2, 45: 4, 46: 5, 47: 6, 48: 7, 49: 8, 50: 9, 51: 10, 52: 11, 53: 12, 54: 13}                    # (Nummer in pixelcut_glow, Mitte des Lochs im 200er-Raster), je Folge 3
PAL = [((40, 70, 170), (8, 12, 46))]


def kunst(k):
    """Motiv k: 0 bis 31 aus pixelcut, ab 32 aus motive_neu (Antigravity 004). PX.SCENES bleibt bei 32, sonst verschiebt sich Pixel Cut"""
    if k < 32: return G.Video(k).art.astype(np.uint8)
    import motive_neu as M; from PIL import Image, ImageDraw
    im = Image.new("RGB", (512 * G.Q, 512 * G.Q)); M.SCENES_NEW[k - 32][1](G.Smooth(ImageDraw.Draw(im)), random.Random(k)); a = cv2.resize(np.asarray(im), (P, P), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:P, 0:P].astype(np.float32) / P; return np.clip(a * (1.06 - .22 * np.clip(np.hypot(xx - .38, yy - .32) - .35, 0, 1))[..., None], 0, 255).astype(np.uint8)


def anordnung(oben):
    """Startbild-Test 31.12.2026: Teile unter dem Bild (wie bisher) oder darueber"""
    global PY, TY
    PY, TY = (668, 478) if oben else (330, 1345)


@functools.lru_cache(1)
def form():
    """Puzzleteil: abgerundetes Quadrat, Nase oben und rechts, Kerbe unten"""
    s = Q + 120; a = np.zeros((s * 4, s * 4), np.uint8); f = lambda v: int(v * 4); m = 60; r = 26; cv2.rectangle(a, (f(m), f(m)), (f(m + Q), f(m + Q)), 255, -1)
    for x, y in ((m + Q / 2, m - 22), (m + Q + 22, m + Q / 2)): cv2.circle(a, (f(x), f(y)), f(38), 255, -1)
    cv2.circle(a, (f(m + Q / 2), f(m + Q - 22)), f(38), 0, -1); cv2.rectangle(a, (f(m + Q / 2 - 24), f(m + Q - 12)), (f(m + Q / 2 + 24), f(m + Q + 2)), 0, -1); return cv2.resize(a, (s, s), interpolation=cv2.INTER_AREA)


class Video:
    def __init__(self, n, ep=None):
        RATE, AUF = (2.8, .85) if n >= 42 else (3.1, 1.15); self.rate = RATE      # ab 42 schnellerer Takt (Test 28.12.2026 abends, Antigravity 001)
        self.n = n; rg = random.Random(8800 + n); self.bg = K.background(*PAL[n % len(PAL)], .5); M = form(); s = M.shape[0]; h = s // 2; al = M[..., None] / 255; rand = cv2.dilate(M, np.ones((13, 13), np.uint8)); t = 0.0; self.R = []; seite = [0, 1, rg.randrange(2)]; rg.shuffle(seite)
        for i, (k, x, y) in enumerate(MOTIV[WAHL.get(n, n % 6)]):
            a = cv2.resize(kunst(k), (P, P), interpolation=cv2.INTER_AREA); cx, cy = int(x * P / 200), int(y * P / 200); gut = cv2.copyMakeBorder(a, h, h, h, h, cv2.BORDER_REFLECT)[cy:cy + s, cx:cx + s]; bad = gut[:, ::-1]; loch = a.copy(); y0, x0 = cy - h, cx - h; assert y0 >= 0 and x0 >= 0 and y0 + s <= P and x0 + s <= P
            q = loch[y0:y0 + s, x0:x0 + s].astype(np.float32); rl = (rand / 255)[..., None]; q = q * (1 - rl) + 255 * rl; q = q * (1 - al) + np.array((22, 26, 44)) * al; loch[y0:y0 + s, x0:x0 + s] = q.astype(np.uint8)
            T = [np.dstack([(z * al + 255 * (1 - al)).astype(np.uint8), rand]) for z in (gut, bad)]; self.R.append(dict(i=i, voll=a, loch=loch, T=T if seite[i] == 0 else T[::-1], gut=seite[i], x=PX + cx, y=PY + cy, start=t, tr=t + RATE, end=t + RATE + AUF)); t += RATE + AUF
        self.R[-1]["end"] += .5; self.end = self.R[-1]["tr"]; self.dur = round((self.R[-1]["end"]) * FPS) / FPS; self.cf = RK.Confetti(n, [r["tr"] + .3 for r in self.R], Y); self.rahmen = np.zeros((P + 24, P + 24, 4), np.uint8); self.rahmen[..., :3] = 255; cv2.rectangle(self.rahmen, (6, 6), (P + 18, P + 18), (255, 255, 255, 255), -1)

    def frame(self, t):
        r = next((r for r in self.R if t < r["end"]), self.R[-1]); i = r["i"]; u = t - r["start"]; f = self.bg.copy(); auf = t >= r["tr"]; e = C.ease_io(min(1, max(0, t - r["tr"]) / .28)); fertig = auf and t - r["tr"] >= .28
        K.blit(f, self.rahmen, W / 2, PY + P / 2); f[PY:PY + P, PX:PX + P] = r["voll"] if fertig else r["loch"]
        if i and u < .15: f[PY:PY + P, PX:PX + P] = cv2.addWeighted(f[PY:PY + P, PX:PX + P], u / .15, np.full((P, P, 3), 255, np.uint8), 1 - u / .15, 0)
        for k in (0, 1):
            w = .5 + .5 * math.sin(t * 6 + k * math.pi); x, y, sc, a = TX[k] + 40, TY + 5 * w, .92 + .03 * w, 1
            if auf and k == r["gut"]: x, y, sc = x + (r["x"] - x) * e, y + (r["y"] - y) * e, sc + (1 - sc) * e
            elif auf: a = 1 - .8 * e
            if not (fertig and k == r["gut"]): K.blit(f, r["T"][k], x, y, a, sc)
            c = GR if auf and k == r["gut"] else Wt; cv2.circle(f, (TX[k] - 145, TY), 58, (0, 0, 0), -1, cv2.LINE_AA); cv2.circle(f, (TX[k] - 145, TY), 58, c, 7, cv2.LINE_AA); K.put(f, "AB"[k], 92, c if not auf or k == r["gut"] else (120, 120, 130), TY + 2, 0, 1, 1, TX[k] - 145)
        if fertig: d = t - r["tr"] - .28; K.tint(f[PY:PY + P, PX:PX + P], 1 - max(0, .22 - d) * 2.2, Wt, max(0, .22 - d) * 2.2) if d < .22 else None; self.cf.draw(f, t, cx=r["x"], cy=r["y"])
        if not auf: K.put(f, "WHICH PIECE FITS?", 122, Wt, 165, 8, 1, 1 + .02 * math.sin(t * 8), maxw=990); p = 1 - u / self.rate; cv2.line(f, (170, 268), (910, 268), (0, 0, 0), 34, cv2.LINE_AA); cv2.line(f, (170, 268), (170 + int(740 * p), 268), Y if p > .33 else (255, 80, 90), 22, cv2.LINE_AA)
        else: q = C.ease_out(min(1, (t - r["tr"]) / .25)); K.put(f, f"{'AB'[r['gut']]} FITS!", 160, GR, 195, 9, q, .7 + .3 * q)
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n); S.groove(0, self.end, 124, .8)
        for i, r in enumerate(self.R):
            for k in range(3): S.bell(r["tr"] - .9 + .3 * k, K.note(9), .2, .06)
            for k in range(3): S.bell(r["tr"] + .26 + .07 * k, K.note(8 + 2 * k + 2 * i), .4, .16)
            S.thump(r["tr"] + .26, .4)
        S.fanfare(self.end + .3); S.save(path)


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None
    if preview is None: K.render(Video(ep["n"], ep), out)
    return {"title": ["Which Piece Fits: A Or B? 🧩", "A Or B? Find The Missing Piece 🧩", "Only 1 Piece Is Right: A Or B? 👀", "3 Puzzles, 2 Pieces: A Or B? 🧩"][(ep["n"] + ep.get("tshift", 0) - 39) % 4] + " #shorts", "description": "One picture, one gap, two pieces. Only one of them fits. A or B? 3 quick rounds – how many did you get right? 👇\n\n#shorts #puzzle #brainteaser #whichpiecefits #quiz", "tags": ["puzzle", "which piece fits", "brain teaser", "visual puzzle", "quiz"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(dauer=v.dur, loesung=["AB"[r["gut"]] for r in v.R]))
