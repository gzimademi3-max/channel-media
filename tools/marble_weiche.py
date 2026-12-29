"""Pick A Marble – Rennen auf festem Bild mit KIPP-WEICHE (Test 29.12.2026, Plan Antigravity ki-team 002, Ja von Gzim 08:21): goldener Balken in der Mitte, Uhr laeuft ab Bild 1 sichtbar ab, bei Sekunde ~5 kippt er auf die andere Seite.
Nur Weiche und passende Bahn sind neu, sonst wie marble_bild.py (43,1 % angesehen). Ehrlich: die Weiche kippt stur nach der Uhr, gesucht wird nur ein Startwert."""
import math, os, random, types
import cv2, numpy as np
import glowkit as K
from glowkit import FPS, C
_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "marble_bild.py"); B = types.ModuleType("marble_bild_weiche"); B.__file__ = _p; exec(compile(open(_p, encoding="utf8").read(), _p, "exec"), B.__dict__)
M, MG, X0, X1, START, R, FIN, BODEN = B.M, B.MG, B.X0, B.X1, B.START, B.R, B.FIN, B.BODEN
G = .5; CX, CY, L, HB, WI, TK, DK = 540, 925, 215, 15, math.radians(20), 4.7, .22; GOLD = (255, 214, 64); ROT = (255, 82, 82)


def bahn(rng):
    S = [(X0 - 10, -600, X0 - 10, 3000, 10, .4), (X1 + 10, -600, X1 + 10, 3000, 10, .4)]; l = rng.uniform(330, 365); a = math.tan(math.radians(rng.uniform(13, 17))); y = 1115; S += [(X0, y, X0 + l, y + l * a, 12, .35), (X1, y, X1 - l, y + l * a, 12, .35)]
    o = rng.choice([-1, 1]); Rr = [(x, 665, 122, 13, v * rng.uniform(1.6, 2.6), rng.random() * 3, 3) for x, v in ((285, o), (795, -o))]; P = [(x, 1345 + rng.uniform(-8, 8), 54, .6, 480) for x in (330, 750)] if rng.random() < .5 else [(540, 1345, 60, .6, 480)]
    return S, P, Rr


class Race:
    def __init__(self, n):
        L_ = K.lib(); rng = random.Random(9900 + n); s0 = rng.choice([-1, 1]); best = None; k = 2; fr = 18 * 30; we = np.array([CX, CY, L, HB, -s0 * WI, s0 * WI, TK, DK], float); L_.weiche(K.ptr(we))
        try:
            for trk in range(90):
                S, P, Rr = bahn(rng); Sx = K.arr(S + [(X0, BODEN, X1, BODEN, 12, .3)]); Px = K.arr(P); Rx = K.arr(Rr); Gx = K.arr([[0.0]])
                for s in range(700):
                    r2 = random.Random(n * 7919 + trk * 1009 + s * 13 + 1); p = K.arr([[540 + (-1, 1)[i] * 190 + r2.uniform(-60, 60), START + r2.uniform(-6, 6)] for i in range(k)]).ravel(); v = K.arr([r2.uniform(-160, 160) if j % 2 == 0 else 0 for j in range(2 * k)]); out = np.zeros(fr * k * 2); ev = np.zeros(6 * 4000)
                    m = L_.marble(k, K.D(R), len(Sx), K.ptr(Sx), len(Px), K.ptr(Px), len(Rx), K.ptr(Rx), K.ptr(p), K.ptr(v), 0, K.ptr(Gx), K.D(FIN), fr, MG.SUB, K.D(MG.GRAV * G), K.ptr(out), K.ptr(ev), 4000, 0)
                    E = ev[:6 * m].reshape(-1, 6).copy(); F = E[E[:, 1] == 6]
                    if len(F) < 2: continue
                    tw = F[0, 0]; mar = F[1, 0] - tw
                    if not 6.8 < tw < 11.5 or not .08 < mar < 1.0: continue
                    X = out.reshape(fr, k, 2); j0 = int(tw * 30); d = X[:j0, 0, 1] - X[:j0, 1, 1]; w = int(F[0, 2]); vor = d if w == 0 else -d; jt = int(TK * 30); auf = [bool(((np.abs(X[jt - 6:jt + 24, i, 0] - CX) < L - 40) & (X[jt - 6:jt + 24, i, 1] > CY - 140) & (X[jt - 6:jt + 24, i, 1] < CY - 25)).sum() >= 6) for i in (0, 1)]      # liegt um den Kippmoment wirklich auf dem Balken
                    if not any(auf) or X[:j0, :, 1].min() < 370 or np.hypot(*(X[45:j0] - X[:j0 - 45]).transpose(2, 0, 1)).min() < 25: continue
                    g = np.where(np.abs(d) < 50, 0, d); t = np.nonzero(g)[0]; sg = np.sign(g[t]); wo = t[1:][np.diff(sg) != 0] / 30; hint = np.nonzero(vor < -50)[0]; nach = wo[wo > TK]
                    if not len(nach): continue
                    sp = hint[-1] / 30; sc = sum(auf) * .8 + min(len(wo), 5) * .4 + min(sp / tw, .92) * 3 - mar * 2 - abs(tw - 8.8) * .2 - abs(nach[0] - TK - 1) * .3
                    if best is None or sc > best[0]: E = np.vstack([E, [TK, 2, w, CX, CY, 800]]); E = E[np.argsort(E[:, 0], kind="stable")]; best = (sc, dict(S=S, P=P, Rr=Rr, G=[], fin=FIN, floor=BODEN, marks=[(0, "weiche")], X=X.copy(), E=E, win=w, tw=tw, outs={}, ch=len(wo), mar=mar, second=1 - w, gap=float(np.abs(d).max()), pos70=0, spaet=sp, wo=wo, auf=auf, s0=s0))
                if best and trk >= 10 and best[0] > 5.0: break
        finally: L_.weiche(K.ptr(np.zeros(8)))
        if not best: raise SystemExit("kein passendes Rennen")
        self.__dict__.update(best[1]); self.k = k; self.score = best[0]


M.Race = Race


class Video(B.Video):
    def hud(self, f, t, s, rank, out):
        r = self.r; u = C.clamp((s - TK) / DK); w = -r.s0 * WI + 2 * r.s0 * WI * u; F = 16; c, z = math.cos(w), math.sin(w); P = lambda q, dy=0: (int((CX + q * c) * F), int((CY + q * z + dy) * F)); bl = math.exp(-max(0, s - TK) * 6) if s >= TK else 0; rest = max(0, TK - s); warn = rest < 1.6 and s < TK; col = K.mix(GOLD, ROT, .5 + .5 * math.sin(s * 18)) if warn else K.mix(GOLD, (255, 255, 255), bl)
        cv2.line(f, P(-L, 10), P(L, 10), (0, 0, 0), 2 * HB, cv2.LINE_AA, 4); cv2.line(f, P(-L), P(L), K.ints(K.mix(col, (0, 0, 0), .45)), 2 * HB, cv2.LINE_AA, 4); cv2.line(f, P(-L, -4), P(L, -4), K.ints(col), HB, cv2.LINE_AA, 4)
        if s < TK + .5:                                                          # Uhr am Gelenk, ab Bild 1 sichtbar
            a = C.clamp((TK + .5 - s) / .3); y = CY + 74; ov = f[y - 60:y + 60, CX - 60:CX + 60].copy(); cv2.circle(f, (CX, y), 50, (14, 18, 34), -1, cv2.LINE_AA); cv2.ellipse(f, (CX, y), (46, 46), -90, 0, 360 * rest / TK, K.ints(col), 9, cv2.LINE_AA); K.put(f, str(max(1, math.ceil(rest))) if s < TK else "!", 66, (255, 255, 255), y, 4, 1, 1 + .12 * math.exp(-((-rest) % 1) * 6) if s < TK else 1.2, CX)
            if a < 1: q = f[y - 60:y + 60, CX - 60:CX + 60]; q[:] = cv2.addWeighted(q, a, ov, 1 - a, 0)
        cv2.circle(f, (CX, CY), 20, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(f, (CX, CY), 11, (60, 50, 20), -1, cv2.LINE_AA); super().hud(f, t, s, rank, out)


T = ["Red Or Blue? Watch The Gate Flip 🔴🔵", "Pick {A} Or {B} – One Gate Decides 🚪", "{A} Or {B}: The Gate Flips In 5 Seconds ⏱️"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None; n = ep["n"]; a, b = [x.title() for x in M.paar(n)]
    if preview is None: K.render(Video(n, ep), out)
    return {"title": T[(n + ep.get("tshift", 0) - 21) % len(T)].format(A=a, B=b) + " #shorts", "description": f"Two marbles, one gate: {a} or {b}? Pick one before the gate flips and comment your color 👇\n\nReal physics simulation made by Pick A Marble.\n\n#shorts #marblerace #marblerun #pickacolor #simulation", "tags": ["marble race", "marble run", "pick a color", "satisfying", "simulation"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(sieger=v.N[v.win], zeit=round(v.r.tw, 1), dauer=v.dur, wechsel=v.r.ch))
