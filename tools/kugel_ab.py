"""Track The Ball mit nur ZWEI Moeglichkeiten am Schluss (Test 28.12.2026, Ja von Gzim 27.12. 18:19). Bewegung wie kugel_folgen (48,4 % angesehen), aber beim Fragen bleiben nur die richtige Kugel und die, mit der man sie am ehesten verwechselt: A oder B."""
import math, random
import cv2, numpy as np
import glowkit as K, rundenkit as RK
from kugel_folgen import *
from kugel_folgen import NB, SHOW, MOVE, GUESS, SP, RAD, REV, X0, X1, Y0, Y1, Wt, Y, G, lauf, PAL
from glowkit import W, H, FPS, C


KURZ = {29, 30, 31, 32}                                                                         # Test 01.01.2027 (Ja von Gzim 13:37): rund 21 statt 25 s. Bewegung (MOVE) und Tempo unveraendert, nur Wartezeiten kuerzer. Ja von Gzim 01.01. 21:15: auf vier Shorts ausgeweitet (4-Shorts-Regel)
def zeiten(n): return ((.7, .55, .55), (1.2, 1.2, 1.4), (.65, .65, 1.0), 1.0) if n in KURZ else (SHOW, GUESS, REV, RK.END)


class Video:
    def __init__(self, n, ep=None):
        SHOW, GUESS, REV, END = zeiten(n); self.GUESS = GUESS; self.kurz = n in KURZ
        self.n = n; self.ab = True; rg = random.Random(7300 + n); top, bot, self.cc, _, self.ac = PAL[K.farbe(n, len(PAL))]; bg = K.background(top, bot, .5); cv2.rectangle(bg, (X0 - 12, Y0 - 12), (X1 + 12, Y1 + 12), K.ints(self.ac), 8, cv2.LINE_AA); K.panel(bg, X0 - 8, Y0 - 8, X1 + 8, Y1 + 8, 6, .45); self.bg = bg; t = 0.0; self.R = []
        self.nor = K.sphere(np.full((160, 160, 3), (205, 212, 235), np.uint8), 160); self.hot = K.sphere(np.full((160, 160, 3), (255, 50, 60), np.uint8), 160)
        for ri in range(3):
            nb, r = NB[ri], RAD[ri]; best = None
            for _ in range(14):
                X, hit = lauf(rg, nb, r, SP[ri], MOVE[ri]); e = X[-1]; md = min(math.dist(e[i], e[j]) for i in range(nb) for j in range(i)); 
                for z in range(nb):                                                     # Ziel mit vielen nahen Begegnungen, Ende weit weg vom Anfang
                    d = np.linalg.norm(X - X[:, z:z + 1], axis=2); d[:, z] = 1e9; nah = int((np.diff((d < 2.3 * r).astype(int), axis=0) == 1).sum()); weg = math.dist(X[0, z], e[z]); sc = min(nah, 4 + ri) + min(weg, 500) / 250 + (md > 2 * r + 12) * 3
                    if best is None or sc > best[0]: best = (sc, X, z, hit)
            _, X, z, hit = best; o = sorted(range(nb), key=lambda i: (X[-1, i, 1] // 260, X[-1, i, 0])); num = {i: k + 1 for k, i in enumerate(o)}
            d = np.linalg.norm(X - X[:, z:z + 1], axis=2); d[:, z] = 1e9; ruh = np.linalg.norm(X[-1] - X[-1, z], axis=1); ruh[z] = 0
            w = max((i for i in range(nb) if i != z), key=lambda i: int((np.diff((d[:, i] < 2.6 * r).astype(int)) == 1).sum()) + min(ruh[i], 400) / 200)      # die Kugel, mit der man das Ziel am ehesten verwechselt
            num = {i: 1 + (X[-1, i, 0] > X[-1, z + w - i, 0]) for i in (z, w)}
            s = t; m = s + SHOW[ri]; g = m + MOVE[ri]; tr = g + GUESS[ri]; en = tr + REV[ri]; self.R.append(dict(start=s, move=m, ask=g, tr=tr, end=en, X=X, z=z, num=num, hit=hit, r=r, nb=nb, w=w)); t = en
        self.dur = round((t + END) * FPS) / FPS; q = [r["X"][-1, r["z"]] for r in self.R]; self.cf = [RK.Confetti(n + i, [r["tr"] + .03], self.ac, *q[i]) for i, r in enumerate(self.R)]

    def frame(self, t):
        f = self.bg.copy(); ri = next((i for i, r in enumerate(self.R) if t < r["end"]), 2); r = self.R[ri]; u = t - r["start"]; k = min(len(r["X"]) - 1, max(0, int(round((t - r["move"]) * FPS)))); X = r["X"][k]; sc = r["r"] / 80; done = t >= r["tr"]; z = r["z"]; last = t >= self.R[-1]["end"]
        rot = 1 if t < r["move"] else max(0, 1 - (t - r["move"]) / .55) if not done else 1
        if rot > 0: f = RK.glow(f, *X[z], 150 * rot, (255, 60, 70) if not done else (60, 255, 130))
        for i in range(r["nb"]):
            x, y = X[i]; K.blit(f, K.shadow(r["r"], .4), x + 5, y + 9); K.blit(f, self.nor, x, y, 1 if t < r["ask"] or i == z or (i == r["w"] and not done) else max(.22, 1 - (t - r["ask"]) / .15), sc)
            if i == z and rot > 0: K.blit(f, self.hot, x, y, rot, sc * (1 + .10 * math.sin(t * 14) * (not done and t < r["move"])))
        if t < r["move"]:                                                              # Pfeil und Ring auf das Ziel
            x, y = X[z]; cv2.circle(f, (int(x), int(y)), int(r["r"] + 20 + 8 * math.sin(t * 14)), Y, 9, cv2.LINE_AA)
        if t >= r["ask"]:
            for i in (r["z"], r["w"]): K.put(f, " AB"[r["num"][i]], 104, Wt if not done or i != z else Y, X[i][1], 7, 1 if not done or i == z else .4, 1, X[i][0])
        self.cf[ri].draw(f, t); RK.dots(f, ri, self.ac)
        if last: RK.endcard(f, C.ease_out((t - self.R[-1]["end"]) / .3), self.ac)
        elif done: RK.answer(f, f"BALL {' AB'[r['num'][z]]}!", "Did you keep up?", C.ease_out((t - r["tr"]) / .22))
        elif t >= r["ask"]: K.put(f, "A OR B?", 150, Wt, 228, 9, 1, 1 + .03 * math.sin(t * 11)); RK.timer(f, r["tr"] - t, self.GUESS[ri], self.ac)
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


T = ["A Or B? Follow The Red Ball 🔴", "Ball A Or Ball B? Don't Look Away 👀", "Only 2 Balls Left – Which One Was Red? 🔴", "A Or B: Level 3 Tricks Everyone 😵"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None
    if preview is None: K.render(Video(ep["n"], ep), out)
    return {"title": T[(ep["n"] + ep.get("tshift", 0) - 18) % len(T)] + " #shorts", "description": "One ball lights up red. Then they all look the same and start moving. At the end only two are left: A or B? Comment your score 👇\n\nReal collisions, no tricks: the ball is never swapped.\n\n#shorts #focustest #braintest #tracktheball #puzzle", "tags": ["focus test", "track the ball", "brain test", "eye test", "puzzle"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(dauer=v.dur, loesung=[" AB"[r["num"][r["z"]]] for r in v.R]))
