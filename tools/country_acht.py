"""Pick A Country – Probe «8 Flaggen» (25.12.2026): weniger und groessere Kugeln, die Luecke beginnt schmal und wird mit jedem Ausscheiden breiter,
Schlussfrage «Which country next?». Keine Serie, kein Titelverteidiger. Ehrliche Physik wie in country_glow (gesucht wird nur ein Startwert)."""
import math, random
import numpy as np
import eigen, glowkit as K
from glowkit import W, H, FPS, C
KN = 8; B0 = eigen.kopie("country_glow", "country_acht_basis", R=84); CO = B0.CO; R, RG, TH = B0.R, B0.RG, B0.TH
GAP = [0, 0, 92, 84, 76, 68, 60, 52, 44]                                # Grad je nach Anzahl uebriger Flaggen


class Battle:
    def __init__(self, n, ep=None):
        rng = random.Random(8100 + n); self.f = rng.sample(CO.FLAGS, KN); self.k = k = KN; self.champ = None; self.ser = ("", "", 0, 0); om = rng.choice([-1, 1]) * rng.uniform(.8, 1.0); L = K.lib(); fr = 24 * 30; best = None; gap = K.arr([math.radians(g) for g in GAP]); D = K.D

        def lauf(p, v, a0, quick):
            out = np.zeros(fr * k * 2 + fr); ev = np.zeros(6 * 6000); left = K.ctypes.c_int(); m = L.country(k, D(R), D(RG - TH / 2), D(om), D(a0), K.ptr(gap), K.ptr(p), K.ptr(v), fr, 16, D(B0.GRAV), K.ptr(out), K.ptr(ev), 6000, K.ctypes.byref(left), quick); return out, ev[:6 * m].reshape(-1, 6), left.value
        for s in range(20000):
            r2 = random.Random(n * 10007 + s); ix = list(range(k)); r2.shuffle(ix); p = np.zeros((k, 2)); v = np.zeros((k, 2)); a0 = r2.uniform(0, math.tau)
            for q, i in enumerate(ix): w = math.tau * q / 7 + .2; rad = 285 if q < 7 else 0; p[i] = rad * math.cos(w), rad * math.sin(w); w = r2.uniform(0, math.tau); v[i] = 600 * math.cos(w), 600 * math.sin(w)
            p, v = K.arr(p).ravel(), K.arr(v).ravel(); p0, v0 = p.copy(), v.copy(); out, E, left = lauf(p, v, a0, 1)
            if left != 1: continue
            T = E[E[:, 1] == 2][:, 0]; dt = np.diff(T)
            if not (11 < T[-1] < 15.5 and .8 < T[0] < 2.0 and dt.max() < 3.2 and dt.min() > .45 and 1.8 < dt[-1] < 3.2): continue
            sc = np.std(dt[:-1]) + abs(dt[-1] - 2.5) * .4
            if best is None or sc < best[0]: best = (sc, a0, p0, v0)
        if best is None: raise SystemExit("kein passender Ablauf")
        self.score, self.a0, p, v = best; out, self.E, _ = lauf(p, v, self.a0, 0); O = self.E[self.E[:, 1] == 2]; self.om = om; self.X = out[:fr * k * 2].reshape(fr, k, 2); self.gap = out[fr * k * 2:]
        self.out = {int(e[2]): float(e[0]) for e in O}; self.end = float(O[-1, 0]); self.win = self.winner = next(i for i in range(k) if i not in self.out)


_B = {}
def battle(n, ep=None):
    if n not in _B: _B.clear(); _B[n] = Battle(n, ep)
    return _B[n]
B0.battle = battle


class Video(B0.Video):
    def hud(self, f, t, gone, left, won, X):
        b = self.b; Wt = (255, 255, 255); Y = (255, 225, 80); nm = b.f
        if not won:
            K.panel(f, 40, 112, W - 40, 236, 44, .38); pw = (W - 110) / b.k; import cv2
            for i in range(b.k):
                x = 55 + pw * (i + .5); K.blit(f, self.mini[i], x, 174, .22 if i in gone else 1, 1.28)
                if i in gone:
                    for d in (-1, 1): cv2.line(f, (int(x - 28 * d), 146), (int(x + 28 * d), 202), (255, 60, 70), 10, cv2.LINE_AA)
            lo = max([o for o in b.out.values() if o <= t], default=-9); d = t - lo
            if lo < 0: K.put(f, "PICK A COUNTRY!", 112, Wt, 322, 8, 1, 1 + .025 * math.sin(t * 9)); K.put(f, "Last one inside wins", 66, Y, 420, 6)
            elif d < .9: i = next(i for i, o in b.out.items() if o == lo); K.put(f, f"{nm[i][0]} OUT!", 110, (255, 96, 96), 350, 8, 1, 1 + .08 * math.exp(-d * 12), maxw=900)
            elif left == 2: K.put(f, "FINAL 2", 132, Y, 350, 8, 1, 1 + .03 * math.sin(t * 10))
            else: K.put(f, f"{left} LEFT", 132, Wt, 350, 8)
        else:
            d = t - b.end; e = C.ease_io(min(1, d / .45)); w = b.win; x, y = B0.CX + X[w, 0], B0.CY + X[w, 1]; K.blit(f, self.hero[w], x * (1 - e) + B0.CX * e, y * (1 - e) + (B0.CY - 40) * e, 1, (2 * R / 420) * (1 - e) + e)
            K.put(f, nm[w][0], 160, Wt, 275, 9, C.clamp(d * 4), maxw=940); K.put(f, "WINS!", 130, Y, 418, 9, C.clamp((d - .1) * 4), 1 + .02 * math.sin(d * 8)); K.put(f, "Which country next?", 88, Wt, 1330, 7, C.clamp((d - .55) * 5))


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None
    b = battle(ep["n"]); order = [x[0] for x in b.f]; win = order[b.win]
    if preview is None: K.render(Video(ep["n"], ep), out)
    em = "".join(CO.emoji(x) for x in order[:3]); names = ", ".join(x.title() for x in order)
    T = ["8 Countries, 1 Growing Gap – Who Stays In?", "The Gap Grows Every Time One Falls Out", "Pick 1 Of 8 Countries Before It Starts", "8 Flags Go In, Only 1 Stays", "Which Of These 8 Countries Survives?", "The Exit Keeps Getting Bigger – Pick A Flag",
         "Can Your Country Beat 7 Others?", "8 Countries, 7 Fall Out – Who Is Left?", "Small Gap, Big Trouble – Pick A Country", "Who Falls First? 8 Flags In A Ring"]
    return {"title": f"{T[(ep['n'] - 5 + ep.get('tshift', 0)) % len(T)]} {em} #shorts"[:100], "description": f"8 countries in a spinning ring. The gap gets bigger every time one falls out. Which country should be in the next one? 👇\n\nIn this battle: {names}.\n\nRandom computer simulation just for fun – no political meaning.\n\n#shorts #countryballs #flags #simulation", "tags": ["country battle", "countryballs", "flag battle", "simulation"], "kids": "no"}   # kein winner: sonst nimmt die Serie (country_glow.champion) ihn als Titelverteidiger


if __name__ == "__main__": K.cli(Video, lambda v: dict(sieger=v.b.f[v.b.win][0], flaggen=[x[0] for x in v.b.f], dauer=v.dur, raus=[round(o, 1) for o in sorted(v.b.out.values())]))
