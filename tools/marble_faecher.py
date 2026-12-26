"""Pick A Marble – «Welches Fach ist zuerst voll?» (26.12.2026, Ziel 60 %, Idee 1 nach plinko): Hunderte Murmeln regnen ab Bild 1 aus einem schwingenden Rohr durch Stifte in 3 farbige Faecher.
Jede Murmel zaehlt, wer zuerst 100 hat, gewinnt. Echte Physik mit Stoessen Murmel gegen Murmel; gesucht wird nur ein Startwert mit knappem Ende."""
import math, random
import cv2, numpy as np
from scipy.spatial import cKDTree
import glowkit as K, marble_mal as MM
from glowkit import W, H, FPS, C
X0, X1, YR, YP, BT, FL = 80, 1000, 430, 540, 1010, 1410; R = 16; PR = 12; WD = 7; ZIEL = 100; AMP = (240, 330); DX = 1.0; MB = 420; VOR = 45; Wt = (255, 255, 255); Y = (255, 225, 80)
TR = [X0 + (X1 - X0) * k / 3 for k in (1, 2)]
BUNT = [(255, 214, 90), (240, 244, 252), (255, 150, 70), (150, 220, 255)]


class Video:
    def __init__(self, n, ep=None):
        self.n = n; rg = random.Random(7300 + n); top, bot = MM.PAL[K.farbe(n, len(MM.PAL))]; self.fb = [MM.FARB[i] for i in MM.TRIO[(n * 3 + 1) % len(MM.TRIO)]]; bg = K.background(top, bot, .5); K.panel(bg, X0 - 22, YR - 50, X1 + 22, FL + 16, 36, .5)
        pins = []; rows = 6
        for i in range(rows):
            for j in range(9 + i % 2): pins.append((X0 + (X1 - X0) * (j + (.5 if i % 2 == 0 else 0)) / 9, YP + 20 + i * 74))      # jede zweite Reihe schliesst am Rand ab, damit sich dort nichts staut
        self.pins = np.array(pins); ps = K.sphere(np.full((64, 64, 3), 225, np.uint8), PR * 2)
        for x, y in pins: K.blit(bg, K.shadow(PR, .5), x + 4, y + 6); K.blit(bg, ps, x, y)
        for k in range(3):
            a, b = self.kante(k); K.tint(bg[BT:FL, a:b], .45, self.fb[k][1], .30); K.put(bg, "ABC"[k], 230, K.ints(K.mix(self.fb[k][1], Wt, .25)), (BT + FL) / 2 + 10, 0, .55, 1, (a + b) / 2)
        self.bg = bg; S = lambda c: K.sphere(np.full((64, 64, 3), c, np.uint8), 2 * R + 2); self.bunt = [S(c) for c in BUNT]; self.spr = [S(c) for _, c in self.fb]; self.icon = [K.sphere(MM.Video.tex(None, c), 88) for _, c in self.fb]
        best = None; soll = random.Random(n // 3 * 31 + 7).sample(range(3), 3)[n % 3]
        for s in range(40):
            q = self.lauf(n * 1009 + s)
            if q is None: continue
            z, e = q[2], q[3]; o = np.sort(z[e])[::-1]; lead = np.argmax(z[:e], 1); sp = np.nonzero(lead != int(np.argmax(z[e])))[0]; last = (e - sp[-1]) / FPS if len(sp) else 99
            sc = (o[0] - o[1]) * .25 + max(0, o[0] - o[2] - 22) * .06 + min(last, 9) * .35 + max(0, e / FPS - 14) + max(0, 11 - e / FPS)
            sc += 3 * (int(np.argmax(z[e])) != soll)                                  # Sieger-Fach wechselt von Folge zu Folge (nur Auswahl des Startwerts)
            if best is None or sc < best[0]: best = (sc,) + q
            if sc < 1.5: break
        if best is None: raise SystemExit("kein Ablauf")
        self.sc, self.X, self.fam, self.z, e, self.rohr, self.klick = best; self.fe = e; self.end = e / FPS; self.zahl = [int(v) for v in self.z[e]]; self.win = int(np.argmax(self.zahl)); self.dur = round((self.end + 1.5) * FPS) / FPS; self.versuche = s + 1
        wx = sum(self.kante(self.win)) / 2; self.parts = [(self.end + rg.uniform(0, .25), rg.uniform(math.pi, math.tau), rg.uniform(300, 1100), [self.fb[self.win][1], Wt, Y][j % 3], rg.uniform(.7, 1.3)) for j in range(150)]; self.wx = wx

    @staticmethod
    def kante(k): return int(X0 + (X1 - X0) * k / 3) + (WD if k else 0), int(X0 + (X1 - X0) * (k + 1) / 3) - (WD if k < 2 else 0)

    def lauf(self, seed):
        rg = np.random.default_rng(seed); sub = 6; dt = 1 / FPS / sub; fr = int(16.5 * FPS); P = np.zeros((MB, 2)); V = np.zeros((MB, 2)); fach = np.full(MB, -1); n = 0; out = np.full((fr, MB, 2), 1e6, np.float32); fam = np.full((fr, MB), -1, np.int8); z = np.zeros((fr, 3), int); rohr = np.zeros(fr); kl = []; e = None; offen = 0.0
        w1, w2 = rg.uniform(1.5, 2.1), rg.uniform(.6, 1.0); p1, p2 = rg.uniform(0, 6.28, 2); am = rg.uniform(AMP[0], AMP[1]); pin = np.vstack([self.pins, [(x, BT) for x in TR]]); pr = np.r_[np.full(len(self.pins), PR), np.full(2, WD)] + R
        for f in range(-VOR, fr):
            for s in range(sub):
                t = f / FPS + s * dt; rx = 540 + am * (.75 * math.sin(w1 * t + p1) + .25 * math.sin(w2 * t + p2)); offen += dt * (20 + 9 * min(1, max(0, t) / 10))
                if offen >= 1 and n < MB: offen -= 1; P[n] = rx + rg.uniform(-10, 10), YR; V[n] = rg.uniform(-70, 70), 420; n += 1
                p, v = P[:n], V[:n]; v[:, 1] += 1500 * dt; v *= 1 - .5 * dt; v[:, 0] *= 1 - DX * dt; alt = p.copy(); p += v * dt; bou = np.zeros_like(v)
                for it in range(3):
                    if n > 1:
                        q = cKDTree(p).query_pairs(2 * R, output_type="ndarray")
                        if len(q):
                            i, j = q.T; d = p[i] - p[j]; l = np.sqrt((d ** 2).sum(1)) + 1e-6; m = d * ((2 * R - l) / l * .42)[:, None]; cnt = np.maximum(1, np.bincount(np.r_[i, j], minlength=n) * .5)
                            for a in (0, 1): p[:, a] += (np.bincount(i, m[:, a], n) - np.bincount(j, m[:, a], n)) / cnt
                    d = p[:, None] - pin[None]; l2 = (d ** 2).sum(2); a, b = np.nonzero(l2 < pr[None] ** 2)
                    if len(a):
                        l = np.sqrt(l2[a, b]) + 1e-6; nn = d[a, b] / l[:, None]; p[a] += nn * (pr[b] - l)[:, None]
                        if it == 0:
                            vn = (v[a] * nn).sum(1); h = vn < -60; bou[a[h]] -= (vn[h] * .45)[:, None] * nn[h]; bou[a[h], 0] += rg.uniform(-30, 30, h.sum())
                            for g in np.nonzero(h & (b < len(self.pins)))[0][:1]: kl.append((t, float(p[a[g], 0]), float(p[a[g], 1])))
                    p[:, 0] = np.clip(p[:, 0], X0 + R, X1 - R); un = p[:, 1] > BT
                    for x in TR: m = un & (np.abs(p[:, 0] - x) < R + WD); p[m, 0] = x + np.where(alt[m, 0] > x, 1, -1) * (R + WD)
                    p[:, 1] = np.clip(p[:, 1], YR - 4, FL - R)
                V[:n] = np.clip((p - alt) / dt, -1100, 1100) + bou; V[:n, 1] = np.maximum(V[:n, 1], -260); V[:n, 0] = np.clip(V[:n, 0], -420, 420); tief = (fach[:n] >= 0); V[:n][tief] *= .985; V[:n][tief, 0] += rg.uniform(-14, 14, int(tief.sum()))
                neu = (fach[:n] < 0) & (p[:, 1] > BT + 24); fach[:n][neu] = np.digitize(p[neu, 0], TR)
            if f >= 0:
                out[f, :n] = P[:n]; fam[f, :n] = fach[:n]; z[f] = np.bincount(fach[:n][fach[:n] >= 0], minlength=3)[:3]; rohr[f] = rx
                if e is None and z[f].max() >= ZIEL:
                    e = f; o = np.sort(z[f])
                    if o[2] == o[1] or e < 9 * FPS: return None
                if e is not None: z[f] = z[e]
                if e is not None and f > e + 2: return out, fam, z, e, rohr, kl
        return None

    def frame(self, t):
        f = self.bg.copy(); fi = min(int(round(t * FPS)), self.fe); won = t >= self.end; X = self.X[fi]; fam = self.fam[fi]; z = self.z[fi]; d = t - self.end
        if won: a, b = self.kante(self.win); K.tint(f[BT:FL, a:b], .55, self.fb[self.win][1], .45)
        for k, x in enumerate(TR): cv2.rectangle(f, (int(x) - WD, BT), (int(x) + WD, FL), (238, 240, 248), -1); cv2.circle(f, (int(x), BT), WD, (238, 240, 248), -1, cv2.LINE_AA)
        for i in np.nonzero(X[:, 0] < 9e5)[0]: K.blit(f, self.bunt[i % 4] if fam[i] < 0 else self.spr[fam[i]], X[i, 0], X[i, 1], 1 if not won or fam[i] == self.win else max(.25, 1 - d * 4))
        rx = int(self.rohr[fi]); cv2.rectangle(f, (rx - 34, YR - 62), (rx + 34, YR + 4), (60, 66, 88), -1); cv2.rectangle(f, (rx - 34, YR - 62), (rx - 16, YR + 4), (120, 128, 156), -1); cv2.rectangle(f, (rx - 42, YR - 6), (rx + 42, YR + 12), (210, 216, 232), -1)
        for k in range(3):
            a, b = self.kante(k); cx = (a + b) / 2; hot = z[k] == z.max() and (z == z[k]).sum() == 1; u = int(z[k]) > int(self.z[max(0, fi - 2)][k]) and not won; K.panel(f, int(cx) - 146, 1432, int(cx) + 146, 1532, 28, .4); K.blit(f, self.icon[k], cx - 88, 1482); K.put(f, str(int(z[k])), 92, Y if hot else Wt, 1482, 6, 1, 1.06 if u else 1, cx + 40, 180)
        if not won: K.put(f, "WHICH BIN FILLS FIRST?", 116, Wt, 180, 8, 1, 1 + .015 * math.sin(t * 8), maxw=990); K.put(f, "FIRST TO 100 WINS", 92, Y, 296, 7)
        else:
            e = C.ease_out(min(1, d / .25))
            for t0, a, sp, c, life in self.parts:
                u = (t - t0) / life
                if 0 <= u < 1: q = t - t0; cv2.circle(f, (int((self.wx + sp * math.cos(a) * q) * 16), int((BT + 60 + sp * math.sin(a) * q + 500 * q * q) * 16)), int(9 * (1 - .6 * u) * 16), c, -1, cv2.LINE_AA, 4)
            K.put(f, f"{self.fb[self.win][0]} WINS!", 150, self.fb[self.win][1], 190, 9, e, maxw=960); K.put(f, "Did you pick it?", 92, Wt, 312, 7, e)
        return f

    def audio(self, path):
        A = K.Sound(self.dur, self.n); A.groove(0, self.end, 128, .8); la = -1
        for t, x, y in self.klick:
            if 0 <= t < self.end and t - la > .045: A.bell(t, K.note(14 - int(11 * (y - YP) / (BT - YP))), .12, .06, .8 * (x - 540) / 540); la = t
        for s in (25, 50, 75, 90):
            i = int(np.argmax(self.z[:self.fe + 1].max(1) >= s)); [A.bell(i / FPS + .06 * k, K.note(8 + 2 * k), .4, .15) for k in range(3)]
        A.thump(self.end, .6); A.fanfare(self.end); A.save(path)


T = ["Which Bin Fills Up First? {A}, {B} Or {C} 🎯", "3 Bins, 1 Winner – Pick One ⏱️", "First Bin To 100 Marbles Wins 🏁", "It's Raining Marbles – Pick A Bin 🌧️", "{A} vs {B} vs {C}: Race To 100 Marbles 🔥", "Can You Call The Fullest Bin? 👀", "The Pipe Swings, The Lead Flips 🔄", "Pick {A}, {B} Or {C} Before It's Full 🪣", "Hundreds Of Marbles, Only 1 Bin Wins 🏆", "Watch The Numbers: Who Gets To 100? 🔢"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None; n = ep["n"]; nm = [MM.FARB[i][0].title() for i in MM.TRIO[(n * 3 + 1) % len(MM.TRIO)]]
    if preview is None: K.render(Video(n, ep), out)
    return {"title": T[(n + ep.get("tshift", 0)) % len(T)].format(A=nm[0], B=nm[1], C=nm[2]) + " #shorts", "description": f"Hundreds of marbles fall through the pegs. The first bin with 100 marbles wins: {nm[0]}, {nm[1]} or {nm[2]}? Pick one in the comments 👇\n\nReal physics simulation made by Pick A Marble.\n\n#shorts #marble #satisfying #simulation #physics", "tags": ["marble", "marble race", "satisfying", "physics simulation", "pick a color"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(zahl=v.zahl, sieger=v.fb[v.win][0], dauer=v.dur, wert=round(v.sc, 2), versuche=v.versuche))
