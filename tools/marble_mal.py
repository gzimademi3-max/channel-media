"""Pick A Marble – «x2-Tore» (25.12.2026, Ziel 60 %): 3 Murmeln fallen durch Stifte und wandernde Tore. Wer durch ein Tor faellt, wird verdoppelt oder verdreifacht.
Unten raus, oben wieder rein. Die Farbe mit den meisten Murmeln gewinnt. Echte Physik, gesucht wird nur ein Startwert mit knappem Ende."""
import math, random
import cv2, numpy as np
import glowkit as K, rundenkit as RK
from glowkit import W, H, FPS, C
X0, X1, YT, YB = 60, 1020, 420, 1400; END = 14.5; R = 30; PR = 13; MB = 420; Wt = (255, 255, 255); Y = (255, 225, 80)
FARB = [("RED", (255, 56, 70)), ("BLUE", (52, 146, 255)), ("YELLOW", (255, 214, 40)), ("GREEN", (60, 220, 110)), ("PINK", (255, 96, 196)), ("PURPLE", (160, 92, 255)), ("ORANGE", (255, 142, 36)), ("WHITE", (236, 240, 250))]
TRIO = [(0, 1, 2), (3, 4, 6), (5, 2, 3), (1, 6, 4), (0, 3, 7), (5, 6, 1), (4, 2, 1), (0, 5, 3)]
PAL = [((30, 40, 110), (6, 8, 30)), ((96, 28, 90), (22, 6, 26)), ((10, 86, 90), (3, 18, 26)), ((110, 54, 14), (24, 10, 6)), ((60, 30, 130), (12, 6, 34)), ((20, 90, 44), (4, 20, 12))]


class Video:
    def __init__(self, n, ep=None):
        self.n = n; rg = random.Random(6400 + n); top, bot = PAL[K.farbe(n, len(PAL))]; bg = K.background(top, bot, .5); K.panel(bg, X0 - 20, YT - 60, X1 + 20, YB + 14, 36, .5); self.fb = [FARB[i] for i in TRIO[n % len(TRIO)]]
        self.pins = []; rows = 7; self.gy = (YT + 330, YT + 700)
        for i in range(rows):
            y = YT + 60 + i * (YB - YT - 90) / (rows - .4); c = 6 + i % 2
            if min(abs(y - g) for g in self.gy) < 60: continue
            for j in range(c): self.pins.append((X0 + (X1 - X0) * (j + .5) / c, y))
        self.pins = np.array(self.pins); ps = K.sphere(np.full((64, 64, 3), 225, np.uint8), PR * 2)
        for x, y in self.pins: K.blit(bg, K.shadow(PR, .5), x + 4, y + 6); K.blit(bg, ps, x, y)
        self.bg = bg; self.big = [K.sphere(self.tex(c), 420) for _, c in self.fb]; self.spr = [cv2.resize(b, (2 * R, 2 * R), interpolation=cv2.INTER_AREA) for b in self.big]; self.gates = [(self.gy[0], 2, 250, rg.uniform(.75, 1.0), rg.uniform(0, 6)), (self.gy[1], 3, 170, rg.uniform(.85, 1.15), rg.uniform(0, 6))]
        best = None
        for s in range(60):
            q = self.lauf(random.Random(n * 977 + s))
            if q is None: continue
            z = q[1][int(END * 30)]; o = np.sort(z)[::-1]; tot = z.sum(); lead = np.argmax(q[1][45:int(END * 30)], 1); sp = np.nonzero(lead != int(np.argmax(z)))[0]
            if not 40 < tot < 330 or o[0] == o[1] or z.min() < 3: continue
            e1 = q[2][0][0] if q[2] else 99; sc = (o[0] - o[1]) / tot * 6 + max(0, e1 - 1.4) + max(0, 300 - (sp[-1] if len(sp) else 0)) / 120 + abs(math.log(tot / 130)) * .5
            if best is None or sc < best[0]: best = (sc,) + q
            if sc < 1.0: break
        if best is None: raise SystemExit("kein Ablauf")
        _, self.X, self.z, self.ev, self.klick = best; self.zahl = [int(v) for v in self.z[int(END * 30)]]; self.win = int(np.argmax(self.zahl)); self.dur = round((END + 1.5) * FPS) / FPS
        self.parts = [(END + rg.uniform(0, .3), rg.uniform(0, math.tau), rg.uniform(200, 1000), [self.fb[self.win][1], Wt, Y][j % 3], rg.uniform(.7, 1.3)) for j in range(150)]

    def tex(self, c):
        t = np.zeros((420, 420, 3), np.uint8); t[:] = c
        for k in range(5): cv2.ellipse(t, (210, 210), (60 + 44 * k, 200), 28, 0, 360, K.ints(K.mix(c, Wt if k % 2 else (0, 0, 0), .32)), 16, cv2.LINE_AA)
        return t

    def gx(self, g, t): y, k, w, om, ph = g; return (X0 + X1) / 2 + ((X1 - X0) / 2 - w / 2 - 6) * math.sin(om * t + ph)

    def lauf(self, rnd):
        fr = int((END + 2) * 30); sub = 6; dt = 1 / 30 / sub; P = np.full((MB, 2), 1e6); V = np.zeros((MB, 2)); fam = np.zeros(MB, int); T = np.zeros((MB, 2), bool); xs = [X0 + (X1 - X0) * (k + .5) / 3 for k in range(3)]; rnd.shuffle(xs); n = 3; rg = np.random.default_rng(rnd.randrange(1 << 30)); ev = []; kl = []
        for i in range(3): P[i] = xs[i] + rnd.uniform(-30, 30), YT + rnd.uniform(-10, 30); V[i] = rnd.uniform(-60, 60), 180; fam[i] = i
        out = np.full((fr, MB, 3), 1e6, np.float32); z = np.zeros((fr, 3), int)
        for f in range(fr):
            out[f, :n, :2] = P[:n]; out[f, :n, 2] = fam[:n]; z[f] = np.bincount(fam[:n], minlength=3)
            for s in range(sub):
                t = (f * sub + s) * dt; p, v = P[:n], V[:n]; v[:, 1] += 1150 * dt; v *= 1 - .25 * dt; p += v * dt; m = p[:, 0] < X0 + R; v[m, 0] = np.abs(v[m, 0]) * .8; p[m, 0] = X0 + R; m = p[:, 0] > X1 - R; v[m, 0] = -np.abs(v[m, 0]) * .8; p[m, 0] = X1 - R
                d = p[:, None] - self.pins[None]; l2 = (d ** 2).sum(2); a, b = np.nonzero(l2 < (R + PR) ** 2)
                if len(a):
                    l = np.sqrt(l2[a, b]) + 1e-6; e = d[a, b] / l[:, None]; vn = (v[a] * e).sum(1); w = vn < 0; p[a] += e * (R + PR - l)[:, None]; v[a[w]] -= 1.55 * vn[w, None] * e[w]; v[a, 0] += rg.uniform(-25, 25, len(a))
                    if w.any() and len(kl) < 900: kl.append((t, float(p[a[0], 0]), float(p[a[0], 1])))
                if t < END:
                    for gi, g in enumerate(self.gates):
                        for i in np.nonzero((p[:, 1] > g[0]) & ~T[:n, gi])[0]:
                            T[i, gi] = True
                            if abs(p[i, 0] - self.gx(g, t)) < g[2] / 2:
                                ev.append((t, float(p[i, 0]), g[0], g[1], int(fam[i])))
                                for c in range(g[1] - 1):
                                    if n >= MB - 1: return None
                                    P[n] = P[i] + (rg.uniform(-8, 8), 0); V[n] = V[i] + (rg.uniform(-330, 330), rg.uniform(-140, 0)); fam[n] = fam[i]; T[n] = T[i]; n += 1
                        p, v = P[:n], V[:n]
                    m = p[:, 1] > YB + 60; k = int(m.sum())
                    if k: p[m, 1] = YT - 90; p[m, 0] = np.clip(p[m, 0], X0 + 40, X1 - 40); v[m] = np.stack([rg.uniform(-120, 120, k), np.full(k, 170.0)], 1); T[:n][m] = False
        return out, z, ev, kl

    def frame(self, t):
        f = self.bg.copy(); won = t >= END; fi = min(int(t * 30), int(END * 30)); X = self.X[fi]; z = self.z[fi]; tt = min(t, END)
        for gi, g in enumerate(self.gates):
            x = self.gx(g, tt); col = (90, 255, 150) if g[1] == 2 else (255, 120, 220); hits = [e for e in self.ev if e[2] == g[0] and e[0] <= t]; k = math.exp(-(t - hits[-1][0]) * 8) if hits else 0; a, b = int(x - g[2] / 2), int(x + g[2] / 2); y = int(g[0]); R0 = f[y - 34:y + 34, max(0, a):b]; K.tint(R0, .45, col, .55); cv2.rectangle(f, (a, y - 34), (b, y + 34), K.ints(K.mix(col, Wt, .5 + .5 * k)), 7, cv2.LINE_AA); K.put(f, f"x{g[1]}", 74, Wt, y, 6, 1, 1 + .2 * k, x)
        s = 1 + 1.3 * (1 - C.ease_io(min(1, t / .8)))
        for i in np.nonzero(X[:, 0] < 9e5)[0]:
            x, y, c = X[i]; c = int(c)
            if YT - 70 < y < YB + 30: K.blit(f, self.big[c] if s > 1.01 else self.spr[c], x, y, 1 if not won or c == self.win else max(.12, 1 - (t - END) * 4), s * 2 * R / 420 if s > 1.01 else 1)
        if not won: K.put(f, "PICK A MARBLE!", 124, Wt, 190, 8, 1, 1 + .02 * math.sin(t * 8)); K.put(f, "MOST MARBLES WINS", 92, Y, 308, 7)
        o = np.argsort(-z, kind="stable")
        for k in range(3):
            cx = 200 + 340 * k; hot = k == (self.win if won else int(o[0])) and (won or z[o[0]] > z[o[1]]); K.panel(f, cx - 150, 1430, cx + 150, 1536, 30, .4); K.blit(f, self.big[k], cx - 80, 1483, 1, .21); K.put(f, str(int(z[k])), 92, Y if hot else Wt, 1483, 6, 1, 1.08 if hot else 1, cx + 45, 170)
        if won:
            d = t - END; e = C.ease_out(min(1, d / .3)); K.blit(f, self.big[self.win], 540, 900, e, .5 + .5 * e)
            for t0, a, sp, c, life in self.parts:
                u = (t - t0) / life
                if 0 <= u < 1: q = t - t0; cv2.circle(f, (int((540 + sp * math.cos(a) * q) * 16), int((900 + sp * math.sin(a) * q - 200 * q + 400 * q * q) * 16)), int(9 * (1 - .6 * u) * 16), c, -1, cv2.LINE_AA, 4)
            K.put(f, f"{self.fb[self.win][0]} WINS!", 150, self.fb[self.win][1], 200, 9, e, maxw=960); K.put(f, f"1 BECAME {self.zahl[self.win]}", 104, Y, 326, 8, e); K.put(f, "Did you pick it?", 86, Wt, 1290, 7, C.clamp((d - .4) * 5))
        return f

    def audio(self, path):
        A = K.Sound(self.dur, self.n); A.groove(0, END, 126, .8); la = -1
        for t, x, y in self.klick:
            if t - la > .06 and t < END: A.bell(t, K.note(13 - int(11 * (y - YT) / (YB - YT))), .14, .08, .8 * (x - 540) / 540); la = t
        lg = -1
        for e in self.ev:
            if e[0] - lg > .05: [A.bell(e[0] + .05 * k, K.note(8 + 2 * k + 3 * e[4]), .35, .13) for k in range(e[3])]; lg = e[0]
        A.thump(END, .6); A.fanfare(END); A.save(path)


T = ["Every Gate Multiplies Your Marble ✖️", "1 Marble Becomes How Many? Pick A Color 🔢", "{A}, {B} Or {C}? Most Marbles Wins 🏆", "Hit The x3 Gate And Everything Changes 😮", "Pick {A}, {B} Or {C} Before It Doubles ⏱️", "3 Marbles Go In… Look What Comes Out 😱", "The Lead Can Flip At Any Gate 🔄", "x2 Or x3? Pick The Lucky Marble 🍀", "{A} vs {B} vs {C}: Who Multiplies Fastest? 🔥", "It Starts With 3 Marbles 👀", "Your Marble Needs One Good Gate 🎯", "Marbles Multiply Until It's Full 🌀"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None; n = ep["n"]; nm = [FARB[i][0].title() for i in TRIO[n % len(TRIO)]]
    if preview is None: K.render(Video(n, ep), out)
    return {"title": T[(n + ep.get("tshift", 0)) % len(T)].format(A=nm[0], B=nm[1], C=nm[2]) + " #shorts", "description": f"3 marbles, 2 moving gates. Fall through x2 or x3 and the marble multiplies. The color with the most marbles wins: {nm[0]}, {nm[1]} or {nm[2]}? Pick one in the comments 👇\n\nReal physics simulation made by Pick A Marble.\n\n#shorts #marble #satisfying #simulation #physics", "tags": ["marble", "multiply", "satisfying", "physics simulation", "pick a color"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(zahl=v.zahl, sieger=v.fb[v.win][0], dauer=v.dur))
