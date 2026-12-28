"""Pick A Marble – Rennen Rot gegen Blau auf EINEM festen Bild (Test 28.12.2026 abends, Vorschlag Antigravity ki-team 001, Ja von Gzim 17:51): Start, Hindernisse und Ziel ab Bild 1 sichtbar, keine Kamerafahrt.
Sonst wie marble_rennen.py (37,6 % angesehen, dort scrollte das Bild). Ehrliche Physik, gesucht wird nur ein Startwert."""
import os, types
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "marble_rennen.py"); _q = open(_p, encoding="utf8").read(); M = types.ModuleType("marble_rennen_bild"); M.__file__ = _p
for _a, _b in (("R = MG.R = 84", "MG.START = 450; R = MG.R = 56"), ("- c0 - R - 78, 8", "- c0 + R + 58, 8"),): assert _a in _q; _q = _q.replace(_a, _b)
exec(compile(_q, _p, "exec"), M.__dict__)
import math, random
import numpy as np
import glowkit as K
from glowkit import FPS
X0, X1, START, R, MG = M.X0, M.X1, M.START, M.R, M.MG; FIN, BODEN, G = 1470, 1625, .62


def bahn(rng):
    S = [(X0 - 10, -600, X0 - 10, 3000, 10, .4), (X1 + 10, -600, X1 + 10, 3000, 10, .4)]; P, Rr = [], []; y = START + 150
    art = rng.choice("ABC")
    def rampen(y):
        s = rng.random() < .5
        for j in range(2):
            l = rng.uniform(560, 660); a = math.tan(math.radians(rng.uniform(10, 14))); S.append((X0, y, X0 + l, y + l * a, 12, .35) if s else (X1, y, X1 - l, y + l * a, 12, .35)); s = not s; y += 215
        return y + 10
    def stoss(y, m=3):
        for x in ([215, 540, 865] if m == 3 else [378, 702]): P.append((x, y + rng.uniform(-12, 12), 58, .6, 520))
        return y + 190
    def kreuz(y):
        o = rng.choice([-1, 1])
        for x, v in ((285, o), (795, -o)): Rr.append((x, y + 85, 142, 13, v * rng.uniform(1.8, 2.6), rng.random() * 3, 3))
        return y + 290
    for f in {"A": (rampen, stoss, kreuz), "B": (kreuz, rampen, stoss), "C": (stoss, rampen, kreuz)}[art]: y = f(y) if f is not stoss else stoss(y, rng.choice([2, 3]))
    return S, P, Rr, y, art


class Race:
    def __init__(self, n):
        L = K.lib(); rng = random.Random(8800 + n); best = None; k = 2; fr = 18 * 30
        for trk in range(160):
            S, P, Rr, y, art = bahn(rng)
            if y > FIN + 60: continue
            Sx = K.arr(S + [(X0, BODEN, X1, BODEN, 12, .3)]); Px = K.arr(P); Rx = K.arr(Rr); Gx = K.arr([[0.0]])
            for s in range(500):
                r2 = random.Random(n * 7919 + trk * 1009 + s * 13 + 1); p = K.arr([[540 + (-1, 1)[i] * 190 + r2.uniform(-40, 40), START + r2.uniform(-6, 6)] for i in range(k)]).ravel(); v = K.arr([r2.uniform(-160, 160) if j % 2 == 0 else 0 for j in range(2 * k)]); out = np.zeros(fr * k * 2); ev = np.zeros(6 * 4000)
                m = L.marble(k, K.D(R), len(Sx), K.ptr(Sx), len(Px), K.ptr(Px), len(Rx), K.ptr(Rx), K.ptr(p), K.ptr(v), 0, K.ptr(Gx), K.D(FIN), fr, MG.SUB, K.D(MG.GRAV * G), K.ptr(out), K.ptr(ev), 4000, 0)
                E = ev[:6 * m].reshape(-1, 6).copy(); F = E[E[:, 1] == 6]
                if len(F) < 2: continue
                tw = F[0, 0]; mar = F[1, 0] - tw
                if not 7.8 < tw < 12.5 or not .08 < mar < 1.1: continue
                X = out.reshape(fr, k, 2); j0 = int(tw * 30); d = X[:j0, 0, 1] - X[:j0, 1, 1]; w = int(F[0, 2]); vor = d if w == 0 else -d
                if X[:j0, :, 1].min() < 380 or np.hypot(*(X[40:j0] - X[:j0 - 40]).transpose(2, 0, 1)).min() < 45: continue
                g = np.where(np.abs(d) < 60, 0, d); t = np.nonzero(g)[0]; sg = np.sign(g[t]); wo = t[1:][np.diff(sg) != 0] / 30; ch = len(wo); hint = np.nonzero(vor < -60)[0]
                if ch < 3 or not len(hint) or not ((wo > 3.2) & (wo < 7)).any(): continue
                sp = hint[-1] / 30; sc = min(ch, 7) * .4 + min(sp / tw, .92) * 4 - mar * .8 - abs(tw - 10) * .25
                if best is None or sc > best[0]: best = (sc, dict(S=S, P=P, Rr=Rr, G=[], fin=FIN, floor=BODEN, marks=[(0, art)], X=X.copy(), E=E, win=w, tw=tw, outs={}, ch=ch, mar=mar, second=1 - w, gap=float(np.abs(d).max()), pos70=0, spaet=sp, wo=wo))
            if best and trk >= 8 and best[0] > 4.9: break
        if not best: raise SystemExit("kein passendes Rennen")
        self.__dict__.update(best[1]); self.k = k; self.score = best[0]


M.Race = Race


class Video(M.Video):
    def __init__(self, n, ep=None): super().__init__(n, ep); self.cam = np.zeros(len(self.cam))


T = ["{A} Or {B}: Who Gets Down First? 🔴🔵", "Pick {A} Or {B} – First One Down Wins 🏁", "{A} vs {B}: So Close At The End 😮"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None; n = ep["n"]; a, b = [x.title() for x in M.paar(n)]
    if preview is None: K.render(Video(n, ep), out)
    return {"title": T[(n + ep.get("tshift", 0) - 20) % len(T)].format(A=a, B=b) + " #shorts", "description": f"Two marbles, one board: {a} or {b}? Pick one before they drop and comment your color 👇\n\nReal physics simulation made by Pick A Marble.\n\n#shorts #marblerace #marblerun #pickacolor #simulation", "tags": ["marble race", "marble run", "pick a color", "satisfying", "simulation"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(sieger=v.N[v.win], zeit=round(v.r.tw, 1), dauer=v.dur, wechsel=v.r.ch))
