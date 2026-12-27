"""Pick A Marble – Rennen Rot gegen Blau (Test 28.12.2026, Ja von Gzim 27.12. 18:47): nur ZWEI grosse Murmeln auf einer Bahn aus Rampen, Drehkreuzen und Bumpern.
Grund: Faecher 26 bis 37 % angesehen (viele kleine Murmeln, Stand nicht auf einen Blick), Rennen auf der Bahn bis 47,1 %. Ehrliche Physik (sim2d.c), gesucht wird nur ein Startwert mit Fuehrungswechseln und knappem Ziel."""
import math, os, random, types
import cv2, numpy as np
import glowkit as K
from glowkit import W, H, FPS, C
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "marble_glow.py"); MG = types.ModuleType("marble_glow_zwei"); MG.__file__ = _p; _q = open(_p, encoding="utf8").read()      # eigene Kopie, damit Groesse und Farben das alte Rennen nicht aendern
for _a, _b in (("- c0 - 62 -", "- c0 - R - 26 -"), ("S = 144;", "S = 200;")): assert _a in _q; _q = _q.replace(_a, _b)
exec(compile(_q, _p, "exec"), MG.__dict__)
R = MG.R = 84; X0, X1, START = MG.X0, MG.X1, MG.START; Wt = (255, 255, 255); Y = (255, 225, 80)
FARB = dict(RED=(255, 52, 66), BLUE=(40, 130, 255), GREEN=(38, 214, 96), YELLOW=(255, 208, 30), PURPLE=(176, 76, 255), WHITE=(240, 244, 255))
PAAR = [("RED", "BLUE")]; paar = lambda n: PAAR[n % len(PAAR)]


def bahn(rng):
    S, P, Rr = [], [], []; y = START + 210
    S.append((X0 - 10, START - 900, X0 - 10, 30000, 10, .35)); S.append((X1 + 10, START - 900, X1 + 10, 30000, 10, .35))
    def ramps(y):
        side = rng.random() < .5; n = rng.choice([2, 3])
        for j in range(n):
            l = rng.uniform(640, 700); a = math.tan(math.radians(rng.uniform(15, 19))); S.append((X0, y, X0 + l, y + l * a, 12, .3) if side else (X1, y, X1 - l, y + l * a, 12, .3)); side = not side; y += 330
        return y + 90
    def spin(y):
        o = rng.choice([-1, 1]); Rr.append((540, y + 170, 215, 13, o * rng.uniform(1.4, 2.0), rng.random() * 3, 3)); return y + 480
    def bump(y):
        for x, dy in ((240, 40), (840, 40), (540, 290)): P.append((x, y + dy, 64, .5, 330))
        return y + 480
    def pins(y):
        for j in range(3):
            for i in range(3 if j % 2 == 0 else 4): P.append(((270 if j % 2 == 0 else 135) + 270 * i, y + j * 215, 20, .55, 0))
        return y + 620
    A = [ramps, spin, bump, pins]; rng.shuffle(A); marks = []
    for f in A + [rng.choice([bump, spin, pins])]: marks.append((y, f.__name__)); y = f(y)
    return S, P, Rr, [], y + 90, marks


class Race:
    def __init__(self, n):
        L = K.lib(); rng = random.Random(5100 + n); best = None; k = 2; fr = 20 * 30
        for trk in range(12):
            S, P, Rr, G, fin, marks = bahn(rng); floor = fin + 560; Sx = K.arr(S + [(X0, floor, X1, floor, 12, .3)]); Px = K.arr(P); Rx = K.arr(Rr); Gx = K.arr([[0.0]])
            for s in range(700):
                r2 = random.Random(n * 7919 + trk * 1009 + s * 13 + 1); p = K.arr([[W / 2 + (-1, 1)[i] * 215 + r2.uniform(-30, 30), START + r2.uniform(-10, 10)] for i in range(k)]).ravel(); v = K.arr([r2.uniform(-90, 90) if j % 2 == 0 else 0 for j in range(2 * k)]); out = np.zeros(fr * k * 2); ev = np.zeros(6 * 4000)
                m = L.marble(k, K.D(R), len(Sx), K.ptr(Sx), len(Px), K.ptr(Px), len(Rx), K.ptr(Rx), K.ptr(p), K.ptr(v), 0, K.ptr(Gx), K.D(fin), fr, MG.SUB, K.D(MG.GRAV), K.ptr(out), K.ptr(ev), 4000, 0)
                E = ev[:6 * m].reshape(-1, 6).copy(); F = E[E[:, 1] == 6]
                if len(F) < 2: continue
                tw = F[0, 0]; mar = F[1, 0] - tw
                if not 9.5 < tw < 13.5 or not .06 < mar < .6: continue
                X = out.reshape(fr, k, 2); j0 = int(tw * 30); d = X[:j0, 0, 1] - X[:j0, 1, 1]; w = int(F[0, 2]); vor = d if w == 0 else -d
                if np.abs(d).max() > 760 or np.hypot(*(X[45:j0] - X[:j0 - 45]).transpose(2, 0, 1)).min() < 60: continue      # beide immer im Bild, niemand steckt
                sg = np.sign(np.where(np.abs(d) < 70, 0, d)); sg = sg[sg != 0]; ch = int((np.diff(sg) != 0).sum()); hint = np.nonzero(vor < -70)[0]
                if ch < 2 or not len(hint): continue
                sp = hint[-1] / 30; sc = min(ch, 6) * .4 + min(sp / tw, .92) * 4 + min(np.abs(d).max(), 420) / 420 - mar - abs(tw - 11.5) * .15
                if best is None or sc > best[0]: best = (sc, dict(S=S, P=P, Rr=Rr, G=G, fin=fin, floor=floor, marks=marks, X=X.copy(), E=E, win=w, tw=tw, outs={}, ch=ch, mar=mar, second=1 - w, gap=float(np.abs(d).max()), pos70=0, spaet=sp))
            if best and trk >= 3 and best[0] > 5.6: break
        if not best: raise SystemExit("kein passendes Rennen")
        self.__dict__.update(best[1]); self.k = k; self.score = best[0]


class Video(MG.Video):
    def __init__(self, n, ep=None):
        self.N = list(paar(n)); MG.MARB[:] = [(x, FARB[x]) for x in self.N]; alt, MG.Race = MG.Race, lambda n, early=False: Race(n)
        try: super().__init__(n)
        finally: MG.Race = alt
        r = self.r; self.end = self.tf; self.win = r.win; self.links = 0; X = r.X; j = np.arange(len(X)); a = np.sort(X[:, :, 1], 1); z = a.mean(1) - 1010; z = np.maximum(z, a[:, 1] - 1400); z = np.minimum(z, r.floor - 1560)
        ke = np.exp(-.5 * (np.arange(-24, 25) / 8) ** 2); ke /= ke.sum(); self.cam = np.convolve(np.pad(z, 24, mode="edge"), ke, "valid"); nf = int(self.dur * FPS) + 3; self.fe = nf - 1; s = np.minimum((np.array([self.st(i / FPS) for i in range(nf)]) * 30).astype(int), len(X) - 1); d = (X[s, 0, 1] - X[s, 1, 1]) / 1400; p = np.clip(.5 + d, .05, .95); p[int(self.end * FPS):] = 1. if self.win == 0 else 0.; self.z = np.stack([p, 1 - p], 1) * 1000

    def hud(self, f, t, s, rank, out):
        r = self.r; q = min(len(r.X) - 1, int(s * 30)); c0 = np.interp(s * 30, np.arange(len(self.cam)), self.cam)
        if t < 2.2:                                                               # Namen an den Murmeln, damit Rot oder Blau in 1 Sekunde klar ist
            a = C.clamp((2.2 - t) / .3)
            for i in (0, 1): K.put(f, self.N[i], 92, self.col[i], r.X[q, i, 1] - c0 - R - 78, 8, a, 1, r.X[q, i, 0])
        if t < self.tf:
            K.put(f, f"{self.N[0]} OR {self.N[1]}?", 150, Wt, 165, 9, 1, 1 + .015 * math.sin(t * 8), maxw=990); l = rank[0]; dy = abs(r.X[q, 0, 1] - r.X[q, 1, 1])
            if t < 2.2 or dy < 70: K.put(f, "WHO WINS THE RACE?", 84, Y, 288, 7)
            else: K.put(f, f"{self.N[l]} LEADS!", 100, self.col[l], 290, 8)
        else:
            d = t - self.tf; e = C.ease_out(min(1, d / .3)); w = r.win; K.put(f, f"{self.N[w]} WINS!", 165, self.col[w], 175, 9, e, .7 + .3 * e, maxw=960); K.put(f, "Did you pick it?", 84, Wt, 295, 7, e)


T = ["{A} Or {B}? The Lead Keeps Changing 🔴🔵", "{A} vs {B}: Who Wins The Race? 🏁", "Pick {A} Or {B} Before They Drop ⏱️", "{A} Or {B}? It's Decided At The Finish Line 📸"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None; n = ep["n"]; a, b = [x.title() for x in paar(n)]
    if preview is None: K.render(Video(n, ep), out)
    return {"title": T[(n + ep.get("tshift", 0) - 19) % len(T)].format(A=a, B=b) + " #shorts", "description": f"Two marbles, one track: {a} or {b}? Pick one before they drop and comment your color 👇\n\nReal physics simulation made by Pick A Marble.\n\n#shorts #marblerace #marblerun #pickacolor #simulation", "tags": ["marble race", "marble run", "pick a color", "satisfying", "simulation"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(sieger=v.N[v.win], zeit=round(v.r.tw, 1), dauer=v.dur, wechsel=v.r.ch, spaet=round(v.r.spaet, 1), abstand=round(v.r.mar, 2), feld=round(v.r.gap), punkte=round(v.r.score, 2), folge=[m[1] for m in v.r.marks]))
