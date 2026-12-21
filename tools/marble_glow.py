"""Pick A Marble – neuer Stil (Probe 19.12.2026): echte Fallbahn mit Stiften, Rampen, Drehkreuzen, Bumpern.
Ehrliche Physik (sim2d.c): Es wird nur ein Startwert mit spannendem Verlauf gesucht, im Ablauf wird nichts nachgeholfen."""
import math, random
import cv2, numpy as np
import glowkit as K
from glowkit import W, H, FPS, C
R = 40; X0, X1 = 46, 1034; START = 900; SUB = 24; GRAV = 1150.0
MARB = [("RED", (255, 52, 66)), ("BLUE", (40, 120, 255)), ("GREEN", (38, 214, 96)), ("YELLOW", (255, 208, 30)), ("PURPLE", (176, 76, 255)), ("WHITE", (240, 244, 255))]
PAL = [((20, 26, 64), (6, 7, 22), [(70, 170, 255), (150, 100, 255), (255, 90, 170), (255, 170, 60)]), ((8, 48, 50), (4, 12, 18), [(60, 235, 190), (60, 180, 255), (140, 120, 255), (255, 110, 160)]),
       ((56, 20, 34), (16, 6, 14), [(255, 120, 90), (255, 190, 60), (255, 90, 150), (170, 110, 255)]), ((34, 20, 66), (9, 5, 20), [(190, 110, 255), (255, 100, 190), (255, 160, 80), (90, 220, 220)]),
       ((72, 40, 10), (18, 10, 4), [(255, 190, 60), (255, 120, 60), (255, 90, 120), (120, 220, 200)]), ((14, 58, 24), (4, 14, 8), [(130, 230, 80), (40, 210, 160), (250, 220, 80), (90, 170, 255)]),
       ((10, 44, 92), (4, 9, 28), [(60, 210, 255), (90, 130, 255), (255, 220, 90), (255, 110, 110)]), ((80, 14, 60), (20, 5, 18), [(255, 100, 190), (255, 150, 90), (180, 120, 255), (90, 230, 200)])]


def track(rng, early=False):
    """Abschnitte in zufaelliger Reihenfolge -> Segmente, Stifte, Drehkreuze, Kontrolllinien"""
    S, P, Rr, G = [], [], [], []; y = START + 260
    S.append((X0 - 10, START - 900, X0 - 10, 30000, 10, .35)); S.append((X1 + 10, START - 900, X1 + 10, 30000, 10, .35))
    def pegs(y):
        n = rng.choice([5, 6]); off = rng.random() < .5
        if early and y < START + 300: n -= 3                       # Test «early» (21.12.): erstes Stiftfeld kürzer, erste rote Linie früher
        for j in range(n):
            c = 6 if (j + off) % 2 else 5; sp = 150; x = W / 2 - sp * (c - 1) / 2
            for i in range(c): P.append((x + i * sp, y + j * 142, 15, .55, 0))
        return y + (n - 1) * 142 + 190
    def ramps(y):
        side = rng.random() < .5; n = rng.choice([3, 4])
        for j in range(n):
            l = rng.uniform(690, 760); a = math.tan(math.radians(rng.uniform(13, 17)))
            S.append((X0, y, X0 + l, y + l * a, 11, .3) if side else (X1, y, X1 - l, y + l * a, 11, .3)); side = not side; y += 262
        return y + 130
    def spin(y):
        o = rng.choice([-1, 1]); Rr.append((300, y + 120, 150, 12, o * rng.uniform(1.6, 2.3), rng.random() * 3, 3)); Rr.append((780, y + 120, 150, 12, -o * rng.uniform(1.6, 2.3), rng.random() * 3, 3)); Rr.append((540, y + 430, 175, 12, o * rng.uniform(1.5, 2.1), 0, 4))
        for x in (170, 910): P.append((x, y + 400, 20, .55, 0))
        return y + 690
    def bump(y):
        for x, dy in ((300, 60), (780, 60), (540, 250), (250, 430), (830, 430)): P.append((x, y + dy, 58, .5, 330))
        return y + 620
    def funnel(y):
        g = 112; S.append((X0, y, W / 2 - g, y + 300, 11, .3)); S.append((X1, y, W / 2 + g, y + 300, 11, .3)); S.append((W / 2 - g, y + 300, W / 2 - g, y + 360, 11, .3)); S.append((W / 2 + g, y + 300, W / 2 + g, y + 360, 11, .3))
        S.append((W / 2, y + 520, W / 2 - 230, y + 640, 11, .4)); S.append((W / 2, y + 520, W / 2 + 230, y + 640, 11, .4)); return y + 800
    kinds = [pegs, spin, bump, ramps, funnel]; mid = kinds[1:]; rng.shuffle(mid); order = [pegs] + mid + [rng.choice([pegs, spin, bump])]
    def rest(y):                                                     # «early»: die vorne fehlenden Stiftreihen kommen kurz vor dem Ziel, Bahn bleibt gleich lang
        for j in range(3):
            c = 6 if j % 2 else 5
            for i in range(c): P.append((W / 2 - 75 * (c - 1) + i * 150, y + j * 142, 15, .55, 0))
        return y + 474
    if early: order.append(rest)
    marks = []
    for i, f in enumerate(order):
        marks.append((y, f.__name__)); y = f(y)
        if i in (1, 3, 4): G.append(y - 40); y += 70
    return S, P, Rr, G, y + 130, marks


class Race:
    def __init__(self, n, early=False):
        L = K.lib(); rng = random.Random(9100 + n); best = None; k = len(MARB); st = dict.fromkeys('abcd', 0); self.st = st
        for trk in range(16 if early else 4):
            S, P, Rr, G, fin, marks = track(rng, early); floor = fin + 560
            Sx = K.arr(S + [(X0, floor, X1, floor, 12, .3)]); Px = K.arr(P); Rx = K.arr(Rr); Gx = K.arr(G); fr = 30 * 30
            for s in range(900):
                r2 = random.Random(n * 7919 + trk * 1009 + s * 13 + 1); slot = list(range(k)); r2.shuffle(slot); p = K.arr([[W / 2 + (slot[i] - (k - 1) / 2) * 124 + r2.uniform(-14, 14), START + r2.uniform(-12, 12)] for i in range(k)]).ravel(); v = K.arr([r2.uniform(-60, 60) if j % 2 == 0 else 0 for j in range(2 * k)])
                out = np.zeros(fr * k * 2); ev = np.zeros(6 * 4000)
                m = L.marble(k, K.D(R), len(Sx), K.ptr(Sx), len(Px), K.ptr(Px), len(Rx), K.ptr(Rx), K.ptr(p), K.ptr(v), len(Gx), K.ptr(Gx), K.D(fin), fr, SUB, K.D(GRAV), K.ptr(out), K.ptr(ev), 4000, 1)
                if m < 0: st['a'] += 1; continue
                E = ev[:6 * m].reshape(-1, 6); F = E[E[:, 1] == 6]; O = E[E[:, 1] == 5]
                st['a'] += 1
                if len(F) < 2 or len(O) < 2: continue
                st['b'] += 1
                O = O[O[:, 0] < F[0, 0] + .01]; tw = F[0, 0]; mar = F[1, 0] - tw
                if early and (len(O) < 2 or not 2.0 < O[0, 0] < 3.6): continue
                if len(O) < 2 or not 14 < tw < 18.5 or mar > .75 or np.diff(O[:, 0]).min() < 1.6: continue
                st['c'] += 1; X = out.reshape(fr, k, 2)
                tot = {int(e[2]): float(e[0]) for e in O}                         # niemand darf steckenbleiben
                if any(np.hypot(*(X[30:int(min(tot.get(i, tw + 1.2), tw + 1.2) * 30), i][45:] - X[30:int(min(tot.get(i, tw + 1.2), tw + 1.2) * 30), i][:-45]).T).min() < 45 for i in range(k)): continue
                st['d'] += 1; w = int(F[0, 2]); j0 = int(tw * 30); lead = np.argmax(X[:j0, :, 1], 1); ch = int((np.diff(lead) != 0).sum())
                outs = {int(e[2]): float(e[0]) for e in O}; al = [i for i in range(k) if i not in outs or outs[i] > .7 * tw]; pos70 = sorted(al, key=lambda i: -X[int(.7 * tw * 30), i, 1]).index(w)
                gap = np.mean([np.ptp(X[q, [i for i in range(k) if i not in outs or outs[i] * 30 > q], 1]) for q in range(0, j0, 10)])
                sc = min(ch, 14) * .25 + min(pos70, 2) * 1.2 - mar * 1.5 - gap / 260 - abs(O[0, 0] - 3.6) * .25
                if best is None or sc > best[0]: best = (sc, dict(S=S, P=P, Rr=Rr, G=G, fin=fin, floor=floor, marks=marks, X=X, E=E, win=w, tw=tw, outs=outs, ch=ch, mar=mar, second=int(F[1, 2]), gap=gap, pos70=pos70))
            if best and trk >= 1 and best[0] > 2.5: break
        if not best: raise SystemExit(f"kein passendes Rennen gefunden {st}")
        self.__dict__.update(best[1]); self.k = k; self.score = best[0]


HOOK = False  # 21.12.2026 Hook-Test: erste ~1,4 s grosse Kugelreihe + «PICK ONE / DON'T SWITCH!» statt kleiner Rangliste (nur wenn ep["hook"])


class Video:
    def __init__(self, n, early=False):
        self.n = n; self.r = r = Race(n, early); self.col = [c for _, c in MARB]; self.T0 = 0.0; self.SL0 = r.tw - .42; self.SLX = 2.1       # Zeitlupe auf den letzten Metern
        self.tf = self.T0 + self.SL0 + .42 * self.SLX; self.dur = round((self.tf + 1.3) * FPS) / FPS  # 20.12. Nutzer: harter Schnitt max ~1.3 s nach dem Ergebnis (Retention-Analyse)
        top, bot, self.hue = PAL[K.farbe(n, len(PAL))]; self.bg = K.background(top, bot); self.world()
        # Murmeln: Glas mit farbigem Wirbel, 48 Drehstufen
        S = 144; yy, xx = (np.mgrid[0:S, 0:S].astype(np.float32) + .5) / S * 2 - 1; self.spr = []
        for c in self.col:
            c = np.array(c, np.float32); dk = c * .42; lt = c + (255 - c) * .62; o = []
            for q in range(48):
                a = math.tau * q / 48; u = xx * math.cos(a) + yy * math.sin(a); v = -xx * math.sin(a) + yy * math.cos(a); w = np.sin(2.6 * u + 1.5 * np.sin(2.4 * v)); m1 = np.clip((w - .55) / .12, 0, 1)[..., None]; m2 = np.clip((-w - .72) / .12, 0, 1)[..., None]
                t = c * (1 - m1) + lt * m1; t = t * (1 - m2) + dk * m2; o.append(cv2.resize(K.sphere(np.clip(t, 0, 255).astype(np.uint8), S), (2 * R, 2 * R), interpolation=cv2.INTER_AREA))
            self.spr.append(o)
        self.big = [cv2.resize(K.sphere(np.full((8, 8, 3), c, np.uint8) if 0 else cv2.resize(np.uint8([[c]]), (200, 200)), 200), (200, 200)) for c in self.col]; self.sh = K.shadow(R); self.hero = self.spr_big(r.win)
        X = r.X; self.rot = np.cumsum(np.concatenate([np.zeros((1, r.k)), np.clip(np.diff(X[:, :, 0], axis=0), -40, 40) / R]), 0)
        # Kamera: folgt dem Feld weich, Fuehrende etwas unter der Mitte
        y = []
        for q in range(len(X)):
            al = [i for i in range(r.k) if i not in r.outs or r.outs[i] * 30 > q]; ys = np.sort(X[q, al, 1])[::-1]; y.append(max(ys[0] - 1130, min((ys[0] + ys[min(2, len(ys) - 1)]) / 2 - 960, ys[0] - 900)))
        y = np.minimum(np.array(y), r.floor - 1500); ke = np.exp(-.5 * (np.arange(-24, 25) / 9) ** 2); ke /= ke.sum(); self.cam = np.convolve(np.pad(y, 24, mode="edge"), ke, "valid")
        al = np.arange(r.k); self.rank = None; self.slot = None; rg = random.Random(n); self.parts = []
        for t, a, i, x, yv, v in r.E:
            if a in (0, 1, 2, 3, 4) and v > 320 or a == 3:
                for _ in range(7 if a == 3 else 4): q = rg.uniform(0, math.tau); sp = rg.uniform(80, 330); self.parts.append((self.vt(t), x, yv, sp * math.cos(q), sp * math.sin(q), self.col[int(i)], rg.uniform(.25, .5), 3.5))
            if a == 5:
                for _ in range(60): q = rg.uniform(0, math.tau); sp = rg.uniform(120, 720); self.parts.append((self.vt(t), x, yv, sp * math.cos(q), sp * math.sin(q), self.col[int(i)], rg.uniform(.5, 1.1), 6))
        for w in (0, .5, 1.0, 1.6):
            x0, y0 = rg.uniform(250, 830), r.fin + rg.uniform(-500, 0)
            for j in range(70): q = rg.uniform(0, math.tau); sp = rg.uniform(150, 760); self.parts.append((self.tf + w, x0, y0, sp * math.cos(q), sp * math.sin(q), [self.col[r.win], (255, 255, 255), (255, 215, 80)][j % 3], rg.uniform(.7, 1.4), 6))
        self.flash = {}                                     # Bumper/Stifte leuchten beim Treffer
        for t, a, i, x, yv, v in r.E:
            if a in (1, 3):
                d = [math.hypot(x - p[0], yv - p[1]) - p[2] for p in r.P]; self.flash.setdefault(int(np.argmin(d)), []).append((self.vt(t), self.col[int(i)]))
        self.order = []

    def spr_big(self, i):
        S = 290; yy, xx = (np.mgrid[0:S, 0:S].astype(np.float32) + .5) / S * 2 - 1; c = np.array(self.col[i], np.float32); o = []
        for q in range(48):
            a = math.tau * q / 48; u = xx * math.cos(a) + yy * math.sin(a); v = -xx * math.sin(a) + yy * math.cos(a); w = np.sin(2.6 * u + 1.5 * np.sin(2.4 * v)); m1 = np.clip((w - .55) / .06, 0, 1)[..., None]; m2 = np.clip((-w - .72) / .06, 0, 1)[..., None]
            t = c * (1 - m1) + (c + (255 - c) * .62) * m1; t = t * (1 - m2) + c * .42 * m2; o.append(K.sphere(np.clip(t, 0, 255).astype(np.uint8), S))
        return o

    def vt(self, s): return self.T0 + (s if s < self.SL0 else self.SL0 + min(s - self.SL0, .42) * self.SLX + max(0, s - self.SL0 - .42))
    def st(self, t):
        t -= self.T0
        return max(0, t if t < self.SL0 else self.SL0 + min((t - self.SL0) / self.SLX, .42) + max(0, t - self.SL0 - .42 * self.SLX))

    def hueat(self, y): u = max(0, min(.999, (y - START) / (self.r.fin - START))) * (len(self.hue) - 1); i = int(u); return K.mix(self.hue[i], self.hue[i + 1], u - i)

    def world(self):
        """Feste Bahn einmal zeichnen (RGBA-aehnlich: Farbe + Maske), dazu Schatten und Leuchten"""
        r = self.r; self.Y0 = -200; HH = int(r.floor + 900); o = np.zeros((HH, W, 3), np.uint8); m = np.zeros((HH, W), np.uint8); F = 16
        pt = lambda x, y: (int(round(x * F)), int(round((y - self.Y0) * F)))
        for s in r.S + [(X0, r.floor, X1, r.floor, 12, .3)]:
            x1, y1, x2, y2, h, _ = s
            if x1 == x2 and y2 - y1 > 5000:                  # Seitenwaende stueckweise, Farbe wandert mit
                for y in range(0, HH, 12): c = self.hueat(y + self.Y0); xa = x1 - h if x1 > 500 else x1 + h; cv2.rectangle(o, (int(xa - 6 if x1 < 500 else xa), y), (int(xa if x1 < 500 else xa + 6), y + 12), K.ints(c), -1); m[y:y + 12, (slice(0, int(xa)) if x1 < 500 else slice(int(xa), W))] = 255
                continue
            c = self.hueat((y1 + y2) / 2); cv2.line(o, pt(x1, y1), pt(x2, y2), K.ints(K.mix(c, (0, 0, 0), .45)), int(2 * h), cv2.LINE_AA, 4); cv2.line(o, pt(x1, y1 - h * .45), pt(x2, y2 - h * .45), K.ints(c), int(h * .95), cv2.LINE_AA, 4); cv2.line(o, pt(x1, y1 - h * .7), pt(x2, y2 - h * .7), K.ints(K.mix(c, (255, 255, 255), .7)), 3, cv2.LINE_AA, 4); cv2.line(m, pt(x1, y1), pt(x2, y2), 255, int(2 * h), cv2.LINE_AA, 4)
        for x, y, rr, _, kick in r.P:
            c = self.hueat(y); cv2.circle(m, pt(x, y), int(rr * F), 255, -1, cv2.LINE_AA, 4)
            if kick: 
                for q, cc in ((1, K.mix(c, (255, 255, 255), .75)), (.86, K.mix(c, (0, 0, 0), .55)), (.62, c), (.36, K.mix(c, (255, 255, 255), .6))): cv2.circle(o, pt(x, y), int(rr * q * F), K.ints(cc), -1, cv2.LINE_AA, 4)
            else:
                for q, d, cc in ((1, 0, K.mix(c, (0, 0, 0), .45)), (.8, 2, c), (.36, 5, K.mix(c, (255, 255, 255), .85))): cv2.circle(o, pt(x - d, y - d), int(rr * q * F), K.ints(cc), -1, cv2.LINE_AA, 4)
        for i, g in enumerate(r.G):                         # Kontrolllinie
            for x in range(X0, X1, 38): cv2.rectangle(o, (x, int(g - self.Y0 - 3)), (min(X1, x + 22), int(g - self.Y0 + 3)), (255, 70, 80), -1); cv2.rectangle(m, (x, int(g - self.Y0 - 3)), (min(X1, x + 22), int(g - self.Y0 + 3)), 200, -1)
        fy = int(r.fin - self.Y0); q = (X1 - X0) / 26
        for a in range(3):
            for b in range(26): v = 250 if (a + b) % 2 else 22; cv2.rectangle(o, (int(X0 + b * q), fy + int(a * q)), (int(X0 + (b + 1) * q) - 1, fy + int((a + 1) * q) - 1), (v, v, v), -1)
        m[fy:fy + int(3 * q), X0:X1] = 235
        sm = cv2.resize(o, (W // 4, HH // 4), interpolation=cv2.INTER_AREA); gl = cv2.resize(cv2.addWeighted(cv2.GaussianBlur(sm, (0, 0), 4), .55, cv2.GaussianBlur(sm, (0, 0), 16), .8, 0), (W, HH)); self.glow = gl
        sd = cv2.GaussianBlur(cv2.resize(m, (W // 4, HH // 4), interpolation=cv2.INTER_AREA), (0, 0), 2.5); sd = cv2.warpAffine(sd, np.float32([[1, 0, 2.5], [0, 1, 4.5]]), (W // 4, HH // 4)); self.shade = 255 - (cv2.resize(sd, (W, HH)) * .55).astype(np.uint8); self.o = o; self.im = cv2.merge([255 - m] * 3); self.o = cv2.multiply(o, cv2.merge([m] * 3), scale=1 / 255)

    def frame(self, t):
        r = self.r; s = self.st(t); q = s * 30; qi = min(len(r.X) - 2, int(q)); u = q - qi; X = r.X[qi] * (1 - u) + r.X[qi + 1] * u; cam = self.cam[qi] * (1 - u) + self.cam[qi + 1] * u
        kick = sum(math.exp(-(t - self.vt(o)) * 7) for o in r.outs.values() if 0 <= t - self.vt(o) < .6); cam += 9 * kick * math.sin(t * 60); c0 = int(round(cam)); y0 = c0 - self.Y0; sl = slice(y0, y0 + H)
        f = cv2.multiply(self.bg, cv2.merge([self.shade[sl]] * 3), scale=1 / 255); f = cv2.add(f, self.glow[sl]); f = cv2.add(cv2.multiply(f, self.im[sl], scale=1 / 255), self.o[sl])
        F = 16; P = lambda x, y: (int(round(x * F)), int(round((y - c0) * F)))
        out = {i for i, o in r.outs.items() if s >= o}; live = [i for i in range(r.k) if i not in out]; rank = sorted(live, key=lambda i: -X[i, 1]) if s < r.tw else [r.win] + sorted([i for i in live if i != r.win], key=lambda i: -X[i, 1]); rank += sorted(out, key=lambda i: -r.outs[i])
        g = np.zeros((H // 4, W // 4, 3), np.uint8)                                              # Leuchtebene klein
        for i, hs in self.flash.items():
            x, y, rr, _, kk = r.P[i]
            if -100 < y - c0 < H + 100:
                for th, col in hs:
                    if 0 <= t - th < .4: e = math.exp(-(t - th) * 9); cv2.circle(f, P(x, y), int((rr + 6 * e) * F), K.ints(K.mix(self.hueat(y), K.mix(col, (255, 255, 255), .55), e)), -1 if not kk else 10, cv2.LINE_AA, 4); cv2.circle(g, (int(x / 4), int((y - c0) / 4)), int(rr / 2.4), K.ints(v * e for v in col), -1, cv2.LINE_AA)
        for cx, cy, l, h, om, ph, na in r.Rr:
            if -250 < cy - c0 < H + 250:
                c = self.hueat(cy)
                for j in range(int(na)):
                    a = ph + om * s + math.tau * j / na; e = P(cx + l * math.cos(a), cy + l * math.sin(a)); cv2.line(f, P(cx + 7, cy + 12), (e[0] + 7 * F, e[1] + 12 * F), K.ints(v * .35 for v in self.bg[900, 540]), int(2 * h), cv2.LINE_AA, 4); cv2.line(f, P(cx, cy), e, K.ints(K.mix(c, (0, 0, 0), .35)), int(2 * h), cv2.LINE_AA, 4); cv2.line(f, P(cx, cy), e, K.ints(K.mix(c, (255, 255, 255), .35)), int(h), cv2.LINE_AA, 4); cv2.line(g, (int(cx / 4), int((cy - c0) / 4)), (e[0] // 64, e[1] // 64), K.ints(v * .5 for v in c), 6, cv2.LINE_AA)
                cv2.circle(f, P(cx, cy), 24 * F, K.ints(K.mix(c, (255, 255, 255), .75)), -1, cv2.LINE_AA, 4); cv2.circle(f, P(cx, cy), 13 * F, K.ints(K.mix(c, (0, 0, 0), .5)), -1, cv2.LINE_AA, 4)
        for i in live:                                                                            # Schweif
            a = max(0, qi - 11); tr = r.X[a:qi + 1, i]
            for j in range(1, len(tr)):
                w = j / len(tr); cv2.line(g, (int(tr[j - 1, 0] / 4), int((tr[j - 1, 1] - c0) / 4)), (int(tr[j, 0] / 4), int((tr[j, 1] - c0) / 4)), K.ints(v * .55 * w for v in self.col[i]), max(1, int(13 * w)), cv2.LINE_AA)
        for t0, x, y, vx, vy, col, life, sz in self.parts:
            uu = (t - t0) / life
            if 0 <= uu < 1:
                dt = t - t0; px, py = x + vx * dt, y + vy * dt + 320 * dt * dt
                if -20 < py - c0 < H + 20: cv2.circle(f, P(px, py), int(sz * (1 - .6 * uu) * F), K.ints(K.mix(col, (255, 255, 255), .3)), -1, cv2.LINE_AA, 4); cv2.circle(g, (int(px / 4), int((py - c0) / 4)), 2, K.ints(v * (1 - uu) for v in col), -1)
        f = cv2.add(f, cv2.resize(cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), 2.2), .8, cv2.GaussianBlur(g, (0, 0), 9), .9, 0), (W, H)))
        for i in live: K.blit(f, self.sh, X[i, 0] + 8, X[i, 1] - c0 + 13)
        for i in reversed(rank):
            if i in live: K.blit(f, self.spr[i][int(self.rot[qi, i] / math.tau * 48) % 48], X[i, 0], X[i, 1] - c0)
        if t < self.tf: l = rank[0]; yy = X[l, 1] - c0 - 62 - 4 * math.sin(t * 9); cv2.fillPoly(f, [np.int32([[X[l, 0] - 19, yy - 13], [X[l, 0] + 19, yy - 13], [X[l, 0], yy + 10]])], (255, 225, 80), cv2.LINE_AA)
        self.hud(f, t, s, rank, out); return f

    def hud(self, f, t, s, rank, out):
        r = self.r
        if self.slot is None or t < .02: self.slot = {i: float(j) for j, i in enumerate(rank)}; self.th = t
        a = 1 - math.exp(-max(0, min(.2, t - self.th)) * 9); self.th = t
        for j, i in enumerate(rank): self.slot[i] += (j - self.slot[i]) * a
        # Hook: bis 1,0 s stehen die 6 Kugeln gross in einer Reihe (kein Panel, keine Zahlen), 1,0-1,45 s fliegen sie in die Rangliste; e = 0 gross .. 1 normale Anzeige
        e = 1.0
        if HOOK and t < 1.45: e = C.clamp((t - 1.0) / .45); e = e * e * (3 - 2 * e)
        if HOOK and t < .02: self.h0 = {i: j for j, i in enumerate(rank)}      # feste Plaetze in der grossen Reihe (Reihenfolge von Bild 1)
        if t < self.tf + .25:
            pw = (W - 130) / r.k
            if e > .01:
                K.panel(f, 40, 150, W - 40, 330, 40, .38 * e)
                for j in range(r.k): K.put(f, str(j + 1), 40, (255, 225, 90) if j == 0 else (235, 238, 250), 302, 3, (1 if j < r.k - len(out) else .25) * e, 1, 65 + pw * (j + .5))
            for i in sorted(range(r.k), key=lambda i: -self.slot[i]):
                x = 65 + pw * (self.slot[i] + .5)
                if e < 1:                                    # grosse Reihe: 164 px je Kugel, leichte Welle, damit ab Bild 1 Bewegung da ist
                    j = getattr(self, "h0", self.slot)[i]; K.blit(f, self.big[i], (W / 2 + (j - 2.5) * 172) * (1 - e) + x * e, (478 - 16 * abs(math.sin(t * 6.5 - j * .55))) * (1 - e) + 222 * e, 1, .82 + (.52 - .82) * e); continue
                K.blit(f, self.big[i], x, 222, .28 if i in out else 1, .5 if i in out else .52)
                if i in out: cv2.line(f, (int(x - 30), 192), (int(x + 30), 252), (255, 60, 70), 9, cv2.LINE_AA); cv2.line(f, (int(x + 30), 192), (int(x - 30), 252), (255, 60, 70), 9, cv2.LINE_AA)
        Wt = (255, 255, 255)
        if HOOK and t < 2.5:                                 # ein grosses Element + klare Aufgabe (Hook-Studie 21.12.: «PICK ONE – DON'T SWITCH»), kein Countdown
            a = C.clamp((2.5 - t) / .35); K.put(f, "PICK ONE", 210, Wt, 262, 10, 1 - e, 1 + .03 * math.sin(t * 9)); K.put(f, "DON'T SWITCH!", 132, (255, 225, 80), 678 + (430 - 678) * e, 8, a, 1 + .03 * math.sin(t * 9 + 1)); K.put(f, "Last place is OUT", 74, Wt, 548, 6, a * C.clamp((t - 1.4) / .2))
        elif t < 2.5: a = C.clamp((2.5 - t) / .35); K.put(f, "PICK A COLOR!", 128, Wt, 430, 8, a, 1 + .03 * math.sin(t * 9)); K.put(f, "Last place is OUT", 74, (255, 225, 80), 548, 6, a)
        for i, o in r.outs.items():
            d = t - self.vt(o)
            if 0 <= d < 1.4 and t < self.tf: K.put(f, f"{MARB[i][0]} IS OUT!", 108, self.col[i], 440, 8, C.clamp((1.5 - d) / .25), 1 + .25 * math.exp(-d * 12), maxw=840)
        if self.vt(self.SL0) - .05 < t < self.tf: K.put(f, "PHOTO FINISH!", 108, (255, 225, 80), 440, 8, C.clamp((t - self.vt(self.SL0)) * 8 + .4))
        if t >= self.tf:
            d = t - self.tf; e = C.ease_out(min(1, d / .4)); w = r.win; K.blit(f, self.hero[int(t * 14) % 48], W / 2, 400, e, .5 + .5 * e); K.put(f, f"{MARB[w][0]} WINS!", 160, self.col[w], 650, 9, e, .7 + .3 * e + .015 * math.sin(d * 8), maxw=900)
            if d > .8: K.put(f, "Did you pick it?", 78, Wt, 790, 6, C.clamp((d - .8) * 4))

    def audio(self, path):
        r = self.r; S = K.Sound(self.dur, self.n); S.groove(.0, self.vt(self.SL0), 120, .9); base = [0, 2, 4, 5, 7, 9]
        for t, a, i, x, y, v in r.E:
            vt = self.vt(t); pan = .7 * (x - 540) / 540; g = min(1, v / 900)
            if vt > self.tf + 2.5: continue
            if a == 1: S.bell(vt, K.note(base[int(i)] + 5), .35, .05 + .10 * g, pan)
            elif a == 3: S.bell(vt, K.note(base[int(i)] + 3), .6, .2, pan); S.thump(vt, .22, 90)
            elif a == 2: S.bell(vt, K.note(base[int(i)], 196), .25, .05 + .08 * g, pan, .4)
            elif a in (0, 4): S.bell(vt, K.note(base[int(i)] + (2 if a == 4 else 0), 392), .12, .03 + .06 * g, pan, .5)
            elif a == 5 and t < r.tw: S.down(vt); S.thump(vt, .5)
        S.thump(self.tf, .7); S.fanfare(self.tf); S.save(path)


TITLES = ["Pick A Marble – 3 Get Knocked Out 🏁", "18 Lead Changes? Pick A Color 😱", "Which Marble Survives The Spinners? 🌀", "Last Place Is OUT – Pick Your Color 🔴🔵", "Pegs, Ramps, Bumpers – Which Color Wins? 🎢", "Photo Finish! Did You Pick Right? 📸", "Choose A Color Before They Drop 👀", "Can Your Marble Beat The Red Lines? 🚨", "The Leader Never Feels Safe 😬 Pick A Marble",
 "6 Marbles Fall, 1 Wins – Pick Yours 🏆", "Don't Be Last At The Red Line ✂️", "New Track, New Chaos – Pick A Color 🎢", "Your Marble Is Leading… For Now 😅", "Who Gets Stuck In The Pegs? Pick A Marble 🤔", "Marble Drop: Guess The Winner 🥇", "Bumpers Decide Everything – Pick A Color 💥", "From Last To First? Marble Drop 🚀", "Pick One Color. No Changing. 🤝", "Slow Motion Finish – Who Gets It? 🏁", "The Marble You Pick Will Be… 👀",
 "Red, Blue, Green, Yellow, Purple Or White? 🎨", "3 Knockouts, 1 Winner – Marble Drop 🔥", "Is Your Color Fast Enough? 🏁", "Watch The Arrow: Who Leads Now? 🔻", "This Marble Race Is So Close 😮"]
TITLES += ["One Wrong Bounce And It's Over 😬", 'Which Color Reaches The Bottom First? 🏁', 'Pick Your Marble Before The First Peg 👀', '3 Red Lines. 3 Marbles Gone. ✂️', 'Spinner Chaos – Who Gets Through? 🌀', 'Your Color vs 5 Others – Can It Win? 🏆', 'Guess The Last Marble Left 🤔', 'Which Marble Falls Behind First? 😅', 'The Underdog Marble – Is It Yours? 🐢', 'Straight Down Or Stuck? Pick A Color 🎯', 'Every Bounce Can Change The Winner 💥', 'Trust Your Color – Marble Knockout 🔴', 'Who Makes It Past The Third Line? 🚨', 'Fast Start, Slow Finish? Pick A Marble 🐇', 'Would You Have Picked The Winner? 👑', 'Marble Knockout: 6 In, 1 Out On Top 🥇', 'Lucky Bounce Or Fast Marble? 🍀', "Your Pick Has One Job: Don't Be Last 😱", 'Glass Marbles, Neon Track – Pick One 🌈', 'Is First Place Safe? Watch The End 👀', 'Gravity Picks The Winner – Do You Agree? 🪂', 'The Bumpers Want Your Marble Out 😈', 'Which Color Escapes The Cutoff? ✂️', 'Take A Side: 6 Colors, 1 Track 🎨', 'Down It Goes – Who Comes Out First? 🎢', 'Can You Call The Top Marble Early? 🔮', 'Pick Now, Regret Later? Marble Drop 😂', 'Last Line, Two Marbles – Who Wins? 🤯', 'One Track, Six Marbles, No Mercy 🔥', 'Which Marble Takes The Lead Here? 🔻', 'Choose Fast – The Drop Starts Now ⏱️', 'Who Survives All 3 Knockouts? 💪', 'The Slowest Marble Gets Cut – Pick Well ⚠️', "Don't Blink At The Finish Line 📸", 'Only One Color Gets The Crown 👑']  # 20.12.: 4 Shorts/Tag brauchen >= 56 Titel fuer 14 Tage ohne Wiederholung
TITLES[1] = "The Lead Keeps Changing – Pick A Color 😱"


def make(ep, out, preview=None):
    global HOOK
    K.merke(ep); HOOK = bool(ep.get("hook"))
    if preview is None: K.render(Video(ep["n"], bool(ep.get("early"))), out)
    d = "6 marbles drop through pegs, ramps, spinners and bumpers – and last place is out at every red line. Pick your color in the first 2 seconds – did your marble win? Comment your color! 👇\n\nAll races are computer physics simulations made by Pick A Marble.\n\n#shorts #marblerace #marblerun #pickacolor #simulation"
    return {"title": TITLES[(ep["n"] + ep.get("tshift", 0)) % len(TITLES)] + " #shorts", "description": d, "tags": ["marble race", "marble run", "pick a color", "marble simulation", "satisfying", "race"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(sieger=MARB[v.r.win][0], zeit=round(v.r.tw, 1), dauer=v.dur, raus={MARB[i][0]: round(o, 1) for i, o in v.r.outs.items()}, wechsel=v.r.ch, abstand=round(v.r.mar, 2), feld=round(v.r.gap), rang70=v.r.pos70, punkte=round(v.r.score, 2), folge=[m[1] for m in v.r.marks]))
