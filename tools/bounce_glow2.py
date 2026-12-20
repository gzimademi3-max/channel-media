"""The Bounce Lab – Leucht-Stil, weitere Ablaeufe: "grow" (Ball waechst bei jedem Aufprall) und "multi" (wer entkommt, kommt doppelt zurueck). n gerade = grow, ungerade = multi.
Ehrliche Physik, nur der Startwert wird ausgesucht."""
import math, random
import cv2, numpy as np
import glowkit as K
from bounce_glow import PAL
from glowkit import W, H, FPS, C
CX, CY, RG, TH = 540, 940, 470, 18; MB = 420


def hue(h, s=.75): c = cv2.cvtColor(np.uint8([[[int(h * 180) % 180, int(255 * s), 255]]]), cv2.COLOR_HSV2RGB)[0, 0]; return tuple(int(v) for v in c)


class Video:
    def __init__(self, n):
        self.n = n; self.mode = "multi" if n % 2 else "grow"; top, bot, self.c0, self.c1, self.c2 = PAL[K.farbe(n // 2, len(PAL))]; self.bg = K.background(top, bot, .5); self.h0 = random.Random(n).random(); rg = random.Random(n); self.parts = []
        (self.grow if self.mode == "grow" else self.multi)(); e = self.end; self.dur = round((e + 1.3) * FPS) / FPS  # 20.12. Nutzer: harter Schnitt max ~1.3 s nach dem Ergebnis (Retention-Analyse)
        for w in (0, .5, 1.1):
            for j in range(110): a = rg.uniform(0, math.tau); sp = rg.uniform(150, 1000); self.parts.append((e + w, rg.uniform(-200, 200), rg.uniform(-300, 200), sp * math.cos(a), sp * math.sin(a) - 200, hue(rg.random()), rg.uniform(.7, 1.4), 7))

    def grow(self):
        """20.12. (Retention): jeder Aufprall fuellt gleich viel FLAECHE dazu -> am Anfang waechst der Ball sichtbar, nicht erst ab Sekunde 8. Erster Aufprall < 0.5 s, ~10 % voll nach 4 s, voll bei ~16.6 s."""
        rnd = random.Random(self.n * 31 + 5); best = None; R = RG - TH / 2
        for q in range(600):
            inc = rnd.uniform(.007, .016) * R * R; sp = rnd.uniform(760, 1150); r = R * .17; a = rnd.uniform(0, math.tau); x, y = -.35 * R * math.cos(a + 2.2), -.35 * R * math.sin(a + 2.2); vx, vy = sp * math.cos(a), sp * math.sin(a); path = []; hits = []; t = 0.0; dt = 1 / 240; end = None
            while t < 18.2:
                if len(path) <= t * 30: path.append((x, y, r))
                t += dt; vy += 420 * dt; x += vx * dt; y += vy * dt; d = math.hypot(x, y)
                if d + r >= R:
                    nx, ny = (x / d, y / d) if d > 1e-6 else (0, 1); vn = vx * nx + vy * ny
                    if vn > 0: vx -= 2 * vn * nx; vy -= 2 * vn * ny; s = sp / math.hypot(vx, vy); a = rnd.uniform(-.12, .12); vx, vy = s * (vx * math.cos(a) - vy * math.sin(a)), s * (vx * math.sin(a) + vy * math.cos(a)); hits.append((t, x + nx * r, y + ny * r, r)); r = math.sqrt(r * r + inc)
                    r = min(r, R); k = max(0, R - r); x, y = nx * k, ny * k
                    if r >= R - .5: end = t; break
            if end is None or hits[0][0] > .5 or len(path) < 130: continue
            p4 = (path[120][2] / R) ** 2; sc = abs(end - 16.6) + 12 * max(0, .09 - p4) + 4 * max(0, p4 - .16)
            if best is None or sc < best[0]: best = (sc, path, hits, end)
            if sc < .4: break
        _, self.path, self.hits, self.end = best; self.num = len(self.hits)

    def multi(self):
        L = K.lib(); fr = 19 * 30; rnd = random.Random(self.n * 17 + 3); best = None
        for q in range(500):
            om = rnd.choice([-1, 1]) * rnd.uniform(.8, 1.3); gap = math.radians(rnd.uniform(66, 88)); a0 = rnd.uniform(0, math.tau); out = np.zeros(fr * MB * 2); cnt = np.zeros(fr, np.int32); ev = np.zeros(6 * 30000)
            m = L.multi(MB, K.D(15), K.D(RG - TH / 2), K.D(om), K.D(a0), K.D(gap), K.ctypes.c_uint(rnd.randrange(1 << 30)), fr, 8, K.D(260), K.D(16.5), K.ptr(out), cnt.ctypes.data_as(K.ctypes.POINTER(K.ctypes.c_int)), K.ptr(ev), 30000); E = ev[:6 * m].reshape(-1, 6); X = E[E[:, 1] == 1]
            if len(X) < 4 or X[0, 0] > 2.6 or not 110 < cnt[-1] < 400: continue
            sc = abs(X[0, 0] - 1.5) + np.diff(X[:6, 0]).max() * .5
            if best is None or sc < best[0]: best = (sc, om, gap, a0, out.reshape(fr, MB, 2), cnt, E)
            if sc < 1.6: break
        if best is None: raise SystemExit("kein Ablauf")
        _, self.om, self.gap, self.a0, self.X, self.cnt, self.E = best; self.end = 16.5; self.num = (int(self.cnt[int(16.5 * 30) + 1]) + 1) // 2; self.hc = [hue(self.h0 + i * .137) for i in range(MB)]

    def frame(self, t):
        f = self.bg.copy(); F = 16; g = np.zeros((H // 4, W // 4, 3), np.uint8); P = lambda x, y: (int((CX + x) * F), int((CY + y) * F)); G = lambda x, y: (int((CX + x) / 4), int((CY + y) / 4)); Wt = (255, 255, 255); won = t >= self.end; fi = min(int(t * 30), int(self.end * 30)); col = hue(self.h0 + t * .05, .6); kick = 0
        if self.mode == "grow":
            pa = self.path; fi = min(fi, len(pa) - 1); x, y, r = pa[fi] if not won else (0, 0, RG - TH / 2); hs = [h for h in self.hits if h[0] <= t]; n = len(hs); kick = math.exp(-(t - hs[-1][0]) * 10) if hs else 0
            for j in range(max(0, fi - 26), fi, 2):                                     # Spur aus farbigen Umrissen
                w = 1 - (fi - j) / 28; cv2.circle(f, P(*pa[j][:2]), int(pa[j][2] * F), K.ints(K.mix(self.bg[900, 540].astype(float), hue(self.h0 + j * .012), .75 * w)), 4, cv2.LINE_AA, 4)
            c = hue(self.h0 + fi * .012, .78)
            for q, m in ((1, .62), (.93, 1.0)): cv2.circle(f, P(x, y), int(r * q * F), K.ints(v * m for v in c), -1, cv2.LINE_AA, 4)
            cv2.circle(f, P(x - r * .3, y - r * .34), int(r * .26 * F), K.ints(K.mix(c, Wt, .55)), -1, cv2.LINE_AA, 4); cv2.circle(f, P(x, y), int(r * F), Wt, 5, cv2.LINE_AA, 4); cv2.circle(g, G(x, y), int(r / 4), K.ints(v * .35 for v in c), 10)
            for h in hs[-6:]:
                d = t - h[0]
                if d < .4: cv2.circle(g, G(h[1], h[2]), int(8 + 60 * d), K.ints(v * (1 - d / .4) for v in Wt), 3)
            pct = int(round(100 * (r / (RG - TH / 2)) ** 2)); an = np.linspace(0, math.tau, 240)
        else:
            X = self.X; fi = min(fi, len(X) - 1); n = int(self.cnt[fi]); n2 = (n + 1) // 2; a = self.a0 + self.om * t; an = np.linspace(a + self.gap, a + math.tau, 240) if not won else np.linspace(0, math.tau, 240)
            for i in range(n):
                q = X[fi, i]
                if q[0] > 1e8 or abs(q[0]) > 620: continue
                p0 = X[max(0, fi - 4), i]; c = self.hc[i]
                if p0[0] < 1e8: cv2.line(g, G(*p0), G(*q), K.ints(v * .4 for v in c), 5, cv2.LINE_AA)
                cv2.circle(f, P(*q), 15 * F, c, -1, cv2.LINE_AA, 4); cv2.circle(f, P(q[0] - 4, q[1] - 5), 5 * F, Wt, -1, cv2.LINE_AA, 4)
            le = [e[0] for e in self.E if e[1] == 1 and e[0] <= t]; kick = math.exp(-(t - le[-1]) * 10) if le else 0
        pl = lambda r: np.stack([(CX + r * np.cos(an)) * F, (CY + r * np.sin(an)) * F], 1).round().astype(np.int32)
        cv2.polylines(g, [pl(RG) // 64], False, col, 7, cv2.LINE_AA); rr = RG + 5 * kick
        for t0, x0, y0, vx, vy, c, life, sz in self.parts:
            u = (t - t0) / life
            if 0 <= u < 1: d = t - t0; q = (x0 + vx * d, y0 + vy * d + 400 * d * d); cv2.circle(f, P(*q), int(sz * (1 - .6 * u) * F), c, -1, cv2.LINE_AA, 4)
        f = cv2.add(f, cv2.resize(cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), 2.4), .6, cv2.GaussianBlur(g, (0, 0), 11), 1 + .5 * kick, 0), (W, H)))
        cv2.polylines(f, [pl(rr)], False, K.ints(K.mix(col, (0, 0, 0), .35)), TH + 6, cv2.LINE_AA, 4); cv2.polylines(f, [pl(rr)], False, K.ints(K.mix(col, Wt, .5 * kick)), TH - 2, cv2.LINE_AA, 4); cv2.polylines(f, [pl(rr + 3)], False, K.ints(K.mix(col, Wt, .75)), 4, cv2.LINE_AA, 4)
        if self.mode == "multi" and not won:
            for e in (an[0], an[-1]): cv2.circle(f, P(rr * math.cos(e), rr * math.sin(e)), 16 * F, (255, 70, 80), -1, cv2.LINE_AA, 4)
        Y = (255, 225, 80)
        if not won:
            if self.mode == "grow": K.put(f, "EVERY BOUNCE", 112, Wt, 215, 8); K.put(f, "MAKES IT BIGGER", 104, Y, 335, 8); K.put(f, f"{pct}%", 150, Wt, 1530, 8, 1, 1 + .15 * kick)
            else: K.put(f, "1 ESCAPES", 124, Wt, 210, 8); K.put(f, "2 COME BACK", 124, Y, 335, 8); K.put(f, f"{n2} BALL" + ("S" if n2 > 1 else ""), 150, Wt, 1530, 8, 1, 1 + .15 * kick)
        else:
            d = t - self.end; e = C.ease_out(min(1, d / .35)); K.put(f, "100% FULL!" if self.mode == "grow" else f"{self.num} BALLS!", 170, Wt if self.mode == "grow" else Y, 270, 9, e, .7 + .3 * e)
            if d > .5: K.put(f, f"{self.num} BOUNCES" if self.mode == "grow" else "From just 1", 110, Y if self.mode == "grow" else Wt, 1530, 8, C.clamp((d - .5) * 4))
            if d > 1: K.put(f, "Was your guess right?", 68, Wt, 1640, 6, C.clamp((d - 1) * 4))
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n); S.groove(0, self.end, 118, .6)
        if self.mode == "grow":
            for j, h in enumerate(self.hits): S.bell(h[0], K.note(min(19, j * 18 // max(1, self.num)) + [0, 2, 1, 3][j % 4]), .5, .2, .7 * h[1] / RG)
        else:
            last = -1; k = 0
            for t, a, i, x, y, v in self.E:
                if t > self.end: break
                if a == 1: k += 1; S.bell(t, K.note(5 + min(14, k // 4) + k % 3), .7, .17, .7 * x / RG); S.thump(t, .3)
                elif t - last > .045: last = t; S.bell(t, K.note(int(i) % 10), .2, .07, .7 * x / RG)
        S.thump(self.end, .7); S.fanfare(self.end + .05); S.save(path)


TG = ["Every Bounce Makes It Bigger – Does It Fill 100%? 🟡", "It Grows With Every Hit… Until It's Stuck 😮", "Guess The Bounces Until It's 100% Full 🔢", "From Tiny To 100% – Watch It Grow 🌈", "How Many Bounces Fill The Circle? 🤔", "It Can't Stop Growing 😱 Bounce By Bounce",
      "1 Small Ball vs 1 Big Circle 🟠", "The Bigger It Gets, The Faster It Goes 🔊", "Wait Until It Has No Space Left 😬", "Bounce, Grow, Repeat – To 100% 🔁", "Watch It Run Out Of Space 😮", "Guess The Number: Bounces To Fill It 🎯", "Too Big To Bounce? 🟡", "It Fills The Circle Faster Than You Think 😳", "Half Full Already? Keep Watching 👀", "One More Bounce… And Then? 😬", "Does It Fit? Ball vs Circle 🟠", "Every Wall Hit Feeds The Ball 🔊"]
TM = ["1 Escapes, 2 Come Back 😱", "Every Ball That Escapes Comes Back Twice 🌀", "It Starts With 1 Ball… How Many At The End? 🤔", "Don't Let It Escape – It Doubles 😮", "Guess How Many Balls After 16 Seconds 🔢", "1 Ball Turns Into Chaos 🌈",
      "Escape = 2 New Balls. How Many Do We Get? 👀", "Is It More Than 100 Balls At The End? 🤔", "One Little Gap, Way Too Many Balls 😱", "It Doubles Every Time One Gets Out 🔥", "From 1 Ball To Total Chaos In 16 Seconds 🌀", "Guess The Final Ball Count 🎯", "One Got Out. Now There Are Two. 😳", "Try To Count Them At The End 🔢", "The Gap Is Small – The Chaos Isn't 🌈", "Who Let The Balls Out? 😂", "How Long Until The Circle Is Full Of Balls? ⏳", "Double Trouble: Every Escape Counts 🌀"]


def make(ep, out, preview=None):
    K.merke(ep)
    n = ep["n"]; gr = n % 2 == 0
    if preview is None: K.render(Video(n), out)
    d = ("One ball inside a circle – and every bounce makes it bigger. How many bounces until it fills 100%? Guess in the comments 👇" if gr else "One ball, one gap – and every ball that escapes comes back as two. How many balls are there at the end? Guess in the comments 👇") + "\n\nComputer physics simulation made by The Bounce Lab.\n\n#shorts #satisfying #oddlysatisfying #physics #simulation #bouncelab"
    T = TG if gr else TM; return {"title": T[(n // 2 + ep.get("tshift", 0)) % len(T)] + " #shorts", "description": d, "tags": ["satisfying", "oddly satisfying", "physics simulation", "bouncing ball", "simulation"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(modus=v.mode, ende=v.end, zahl=v.num, dauer=v.dur))
