"""Track The Ball – «Follow this ball» (25.12.2026, Ziel 60 %): eine Kugel leuchtet kurz, dann sehen alle gleich aus und fliegen durcheinander. Wo ist sie jetzt?
3 Runden, jede mit mehr Kugeln. Kugeln stossen echt zusammen, nichts wird vertauscht."""
import math, random
import cv2, numpy as np
import glowkit as K, rundenkit as RK
from trackball_glow import PAL
from glowkit import W, H, FPS, C
X0, X1, Y0, Y1 = 60, 1020, 470, 1430; Wt = (255, 255, 255); Y = (255, 225, 80); G = (110, 255, 160)
NB, SHOW, MOVE, GUESS, SP, RAD = (4, 6, 8), (.9, .8, .8), (3.6, 4.0, 4.4), (1.7, 1.7, 1.9), (520, 640, 760), (74, 68, 62); REV = (.9, .9, 1.4)


def lauf(rg, nb, r, sp, T):
    """Bahnen aller Kugeln (Bild, Kugel, 2): gleich schnell, elastische Stoesse"""
    while True:
        p = [];
        for _ in range(4000):
            q = (rg.uniform(X0 + r + 10, X1 - r - 10), rg.uniform(Y0 + r + 10, Y1 - r - 10))
            if all(math.dist(q, o) > 2 * r + 24 for o in p): p.append(q)
            if len(p) == nb: break
        if len(p) == nb: break
    p = np.array(p); a = np.array([rg.uniform(0, math.tau) for _ in range(nb)]); v = np.stack([np.cos(a), np.sin(a)], 1) * sp; out = []; hit = []; sub = 8; dt = 1 / FPS / sub
    for f in range(int(T * FPS) + 1):
        out.append(p.copy()); k = min(1, (f + 1) / 8) * min(1, max(.12, (T * FPS - f) / 9))
        for _ in range(sub):
            p += v * dt * k
            for d, lo, hi in ((0, X0, X1), (1, Y0, Y1)):
                m = p[:, d] < lo + r; v[m, d] = np.abs(v[m, d]); p[m, d] = lo + r; m = p[:, d] > hi - r; v[m, d] = -np.abs(v[m, d]); p[m, d] = hi - r
            for i in range(nb):
                for j in range(i):
                    d = p[i] - p[j]; l = math.hypot(*d)
                    if 1e-6 < l < 2 * r:
                        e = d / l; p[i] += e * (2 * r - l) / 2; p[j] -= e * (2 * r - l) / 2; q = (v[i] - v[j]) @ e
                        if q < 0: v[i] -= q * e; v[j] += q * e; hit.append(f / FPS)
            l = np.linalg.norm(v, axis=1, keepdims=True); v *= sp / np.maximum(l, 1)
    return np.array(out), hit


class Video:
    def __init__(self, n, ep=None):
        self.n = n; rg = random.Random(7300 + n); top, bot, self.cc, _, self.ac = PAL[K.farbe(n, len(PAL))]; bg = K.background(top, bot, .5); cv2.rectangle(bg, (X0 - 12, Y0 - 12), (X1 + 12, Y1 + 12), K.ints(self.ac), 8, cv2.LINE_AA); K.panel(bg, X0 - 8, Y0 - 8, X1 + 8, Y1 + 8, 6, .45); self.bg = bg; t = 0.0; self.R = []
        self.nor = K.sphere(np.full((160, 160, 3), (205, 212, 235), np.uint8), 160); self.hot = K.sphere(np.full((160, 160, 3), (255, 50, 60), np.uint8), 160)
        for ri in range(3):
            nb, r = NB[ri], RAD[ri]; best = None
            for _ in range(14):
                X, hit = lauf(rg, nb, r, SP[ri], MOVE[ri]); e = X[-1]; md = min(math.dist(e[i], e[j]) for i in range(nb) for j in range(i)); 
                for z in range(nb):                                                     # Ziel mit vielen nahen Begegnungen, Ende weit weg vom Anfang
                    d = np.linalg.norm(X - X[:, z:z + 1], axis=2); d[:, z] = 1e9; nah = int((np.diff((d < 2.3 * r).astype(int), axis=0) == 1).sum()); weg = math.dist(X[0, z], e[z]); sc = min(nah, 4 + ri) + min(weg, 500) / 250 + (md > 2 * r + 12) * 3
                    if best is None or sc > best[0]: best = (sc, X, z, hit)
            _, X, z, hit = best; o = sorted(range(nb), key=lambda i: (X[-1, i, 1] // 260, X[-1, i, 0])); num = {i: k + 1 for k, i in enumerate(o)}
            s = t; m = s + SHOW[ri]; g = m + MOVE[ri]; tr = g + GUESS[ri]; en = tr + REV[ri]; self.R.append(dict(start=s, move=m, ask=g, tr=tr, end=en, X=X, z=z, num=num, hit=hit, r=r, nb=nb)); t = en
        self.dur = round((t + RK.END) * FPS) / FPS; q = [r["X"][-1, r["z"]] for r in self.R]; self.cf = [RK.Confetti(n + i, [r["tr"] + .03], self.ac, *q[i]) for i, r in enumerate(self.R)]

    def frame(self, t):
        f = self.bg.copy(); ri = next((i for i, r in enumerate(self.R) if t < r["end"]), 2); r = self.R[ri]; u = t - r["start"]; k = min(len(r["X"]) - 1, max(0, int(round((t - r["move"]) * FPS)))); X = r["X"][k]; sc = r["r"] / 80; done = t >= r["tr"]; z = r["z"]; last = t >= self.R[-1]["end"]
        rot = 1 if t < r["move"] else max(0, 1 - (t - r["move"]) / .55) if not done else 1
        if rot > 0: f = RK.glow(f, *X[z], 150 * rot, (255, 60, 70) if not done else (60, 255, 130))
        for i in range(r["nb"]):
            x, y = X[i]; K.blit(f, K.shadow(r["r"], .4), x + 5, y + 9); K.blit(f, self.nor, x, y, 1 if not done or i == z else .35, sc)
            if i == z and rot > 0: K.blit(f, self.hot, x, y, rot, sc * (1 + .10 * math.sin(t * 14) * (not done and t < r["move"])))
        if t < r["move"]:                                                              # Pfeil und Ring auf das Ziel
            x, y = X[z]; cv2.circle(f, (int(x), int(y)), int(r["r"] + 20 + 8 * math.sin(t * 14)), Y, 9, cv2.LINE_AA)
        if t >= r["ask"]:
            for i in range(r["nb"]): K.put(f, str(r["num"][i]), 88, Wt if not done or i != z else Y, X[i][1], 7, 1 if not done or i == z else .4, 1, X[i][0])
        self.cf[ri].draw(f, t); RK.dots(f, ri, self.ac)
        if last: RK.endcard(f, C.ease_out((t - self.R[-1]["end"]) / .3), self.ac)
        elif done: RK.answer(f, f"BALL {r['num'][z]}!", "Did you keep up?", C.ease_out((t - r["tr"]) / .22))
        elif t >= r["ask"]: K.put(f, "WHICH ONE?", 128, Wt, 228, 9, 1, 1 + .03 * math.sin(t * 11)); RK.timer(f, r["tr"] - t, GUESS[ri], self.ac)
        else: K.put(f, "FOLLOW THIS BALL" if t < r["move"] + .5 else "DON'T LOSE IT!", 112, Wt, 228, 8); K.put(f, ["LEVEL 1", "LEVEL 2: FASTER", "LEVEL 3: INSANE"][ri], 86, [Y, Y, (255, 110, 110)][ri], 350, 7)
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n)
        for ri, r in enumerate(self.R):
            S.bell(r["start"] + .05, K.note(8 + ri), .5, .22); S.bell(r["start"] + .3, K.note(11 + ri), .5, .2); S.groove(r["move"], r["tr"], [118, 136, 156][ri], .85); la = -1
            for h in r["hit"]:
                if h - la > .08: S.bell(r["move"] + h, K.note(6 + int(h * 7) % 8), .14, .1); la = h
            for k in range(3): S.bell(r["ask"] + k * .5, 1000 + 120 * k, .14, .13)
            S.thump(r["tr"], .55); [S.bell(r["tr"] + .05 + m * .06, K.note(z + 4 + ri), 1.0, .2) for m, z in enumerate((0, 2, 4, 7))]
        S.save(path)


T = ["Follow The Red Ball… If You Can 👀", "Don't Blink: Which Ball Was Red? 🔴", "Did You Lose It In Level 3? 😵", "Keep Your Eye On One Ball 👁️", "They All Look The Same Now… Which One? 🤔", "Can You Track 1 Ball Out Of 8? 🔴", "Level 3 Is Insane – Follow The Ball ⚡", "Your Eyes Will Lose It – Prove Me Wrong 👀", "One Ball Turns White… Where Is It? ⚪", "Focus Test: Follow This Ball 🎯",
     "Where Did You Lose It? Level 1, 2 Or 3 😬", "Only For Fast Eyes: Track The Ball ⚡", "Stare At The Red Ball And Don't Let Go 🔴", "3 Levels, 1 Ball – How Far Do You Get? 🏆"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None
    if preview is None: K.render(Video(ep["n"], ep), out)
    return {"title": T[(ep["n"] + ep.get("tshift", 0)) % len(T)] + " #shorts", "description": "One ball lights up red. Then they all look the same and start moving. Follow it for 3 levels – which number is it? Comment your score 👇\n\nReal collisions, no tricks: the ball is never swapped.\n\n#shorts #focustest #braintest #tracktheball #puzzle", "tags": ["focus test", "track the ball", "brain test", "eye test", "puzzle"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(dauer=v.dur, loesung=[r["num"][r["z"]] for r in v.R]))
