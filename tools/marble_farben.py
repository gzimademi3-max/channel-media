"""Pick A Marble – Farben erobern (Test ab Folge 31, Ja von Gzim 31.12.2026, 18:36; ersetzt das Rennen, Schnitt 42 % angesehen).
Feld 10 x 10, halb Farbe 0, halb Farbe 1. Jede Murmel rollt frei auf ihrer Farbe und prallt an fremden Feldern ab: Das getroffene Feld und seine 4 Nachbarn wechseln die Farbe (1 Feld = 1 %).
Grund: Kingdom und Country (um 60 %) zeigen ab Bild 1 einen Stand, der hin und her kippt. Ehrliche Simulation, nur der Startwert wird ausgesucht."""
import math, random
import cv2, numpy as np
import glowkit as K
from glowkit import W, H, FPS, C
END = 14.5; NG = 10; TS = 100; X0, Y0 = 40, 512; R = 36; SUB = 16; Wt = (255, 255, 255); Y = (255, 225, 80)
PAAR = [(("RED", (255, 62, 74)), ("BLUE", (52, 140, 255))), (("GREEN", (52, 210, 104)), ("PINK", (255, 92, 186))), (("YELLOW", (255, 206, 44)), ("PURPLE", (168, 92, 255)))]
paar = lambda n: PAAR[(n - 31) % len(PAAR)]
BG = [((24, 30, 58), (6, 8, 20)), ((30, 26, 52), (8, 6, 18)), ((22, 34, 52), (5, 9, 18))]


def lauf(seed):
    """Position (Bild, Murmel, 2), Stand (Bild, 2), Treffer [(t, Spalte, Zeile, neue Farbe)]"""
    rg = random.Random(seed); g = [[0 if x < NG // 2 else 1 for x in range(NG)] for _ in range(NG)]; L = NG * TS; v = rg.uniform(1250, 1450); B = []
    for k in (0, 1): a = rg.uniform(.45, 1.1) * rg.choice((-1, 1)); B.append([L * (.25 + .5 * k), L * rg.uniform(.35, .65), v * math.cos(a) * (1 if k == 0 else -1), v * math.sin(a)])
    n = int((END + 2) * FPS); P = np.zeros((n, 2, 2)); Z = np.zeros((n, 2), int); T = []; z = [50, 50]; dt = 1 / FPS / SUB; s7 = R * .7071
    for i in range(n):
        for k in (0, 1): P[i, k] = B[k][:2]
        Z[i] = z
        if i >= END * FPS: continue
        for s in range(SUB):
            t = i / FPS + s * dt
            for k, b in enumerate(B):
                for ax in (0, 1):
                    b[ax] += b[2 + ax] * dt; sg = 1 if b[2 + ax] > 0 else -1; hit = None
                    if b[ax] - R < 0 or b[ax] + R > L: b[ax] = min(L - R, max(R, b[ax])); b[2 + ax] = -b[2 + ax]; continue
                    for q, w in ((R, 0), (s7, s7), (s7, -s7)):                          # vorderster Punkt zuerst, dann die zwei Schraegen
                        p = [0, 0]; p[ax] = b[ax] + sg * q; p[1 - ax] = b[1 - ax] + w; cx, cy = (min(NG - 1, max(0, int(u // TS))) for u in p)
                        if g[cy][cx] != k: hit = (cx, cy); break
                    if hit:
                        cx, cy = hit
                        for qx, qy in ((cx, cy), (cx, cy - 1), (cx, cy + 1), (cx - 1, cy), (cx + 1, cy)):          # Farbklecks: getroffenes Feld und seine 4 Nachbarn
                            if 0 <= qx < NG and 0 <= qy < NG and g[qy][qx] != k: g[qy][qx] = k; z[k] += 1; z[1 - k] -= 1; T.append((t, qx, qy, k))
                        b[ax] -= b[2 + ax] * dt; b[2 + ax] = -b[2 + ax]
                        a = math.atan2(b[3], b[2]) + rg.uniform(-.09, .09); m = abs(math.sin(2 * a)); a += .05 * (1 if m < .35 else 0) * rg.choice((-1, 1)); b[2], b[3] = v * math.cos(a), v * math.sin(a)
        if min(z) < 3: return None
    return P, Z, T


class Video:
    def __init__(self, n, ep=None):
        self.n = n; q = paar(n); self.N = [x[0] for x in q]; self.fc = [x[1] for x in q]; self.links = 0; self.end = END; self.fe = int(END * FPS); self.bg = K.background(*BG[K.farbe(n, len(BG))], .5); self.suche(); self.dur = round((END + 1.5) * FPS) / FPS
        self.feld = [np.array(K.mix(c, (10, 12, 26), .42), np.float32) for c in self.fc]
        m = np.zeros((TS, TS), np.uint8); cv2.rectangle(m, (18, 4), (TS - 19, TS - 5), 255, -1); cv2.rectangle(m, (4, 18), (TS - 5, TS - 19), 255, -1)
        for p in ((18, 18), (TS - 19, 18), (18, TS - 19), (TS - 19, TS - 19)): cv2.circle(m, p, 14, 255, -1, cv2.LINE_AA)
        yy = np.linspace(1.16, .84, TS)[:, None]; self.kachel = np.tile((m / 255. * yy).astype(np.float32), (NG, NG))[..., None]; self.dec = np.tile((m / 255.).astype(np.float32), (NG, NG))[..., None]
        self.ku = []
        for c in self.fc: t = np.zeros((240, 240, 3), np.uint8); t[:] = K.ints(K.mix(c, Wt, .18)); self.ku.append(cv2.resize(K.sphere(t, 240), (2 * R, 2 * R), interpolation=cv2.INTER_AREA))
        rg = random.Random(n); self.parts = [(END + rg.uniform(0, .25), rg.uniform(0, math.tau), rg.uniform(250, 1050), [self.fc[self.win], Wt, Y][j % 3], rg.uniform(.7, 1.3)) for j in range(150)]

    def suche(self):
        best = None
        for q in range(1500):
            r = lauf(self.n * 100003 + q)
            if not r: continue
            z = r[1][:self.fe + 1, 0]; d = z - 50; e = d[-1]
            if not 5 <= abs(e) <= 22: continue
            sg = np.sign(d[45:]); f = sg[sg != 0]; w = int((np.diff(f) != 0).sum()); sp = np.nonzero(np.sign(d) == -np.sign(e))[0]
            if not 2 <= w <= 9 or not len(sp) or sp[-1] < 8.5 * FPS or min(d.max(), -d.min()) < 10: continue      # der Verlierer fuehrt noch nach Sekunde 8.5
            hub = min(d.max(), -d.min()); sc = -min(hub, 24) - .3 * sp[-1] / FPS + 2 * max(0, 8 - np.abs(d[:3 * FPS]).max())
            if best is None or sc < best[0]: best = (sc, r)
        if best is None: raise SystemExit("kein Ablauf")
        self.P, self.z, self.T = best[1]; e = self.z[self.fe]; self.win = int(np.argmax(e)); self.stand = [int(x) for x in e]

    def frame(self, t):
        f = self.bg.copy(); won = t >= END; i = min(int(round(t * FPS)), self.fe); tt = min(t, END); L = NG * TS; mir = self.links == 1; z = self.z[i]
        g = np.zeros((NG, NG), int); g[:, NG // 2:] = 1; bl = np.zeros((NG, NG), np.float32)
        for a, cx, cy, k in self.T:
            if a > tt: break
            g[cy, cx] = k; bl[cy, cx] = math.exp(-(t - a) * 9)
        e = C.ease_out(min(1, max(0, t - END) / .35)); col = np.stack(self.feld)[g]
        if won: col = np.where((g == self.win)[..., None], col * (1 - .35 * e) + np.array(self.fc[self.win], np.float32) * .35 * e, col * (1 - .6 * e))
        col = col * (1 - .75 * bl[..., None]) + 255 * .75 * bl[..., None]
        if mir: col = col[:, ::-1]
        big = np.repeat(np.repeat(col, TS, 0), TS, 1).astype(np.float32); S = f[Y0:Y0 + L, X0:X0 + L]; cv2.rectangle(f, (X0 - 14, Y0 - 14), (X0 + L + 13, Y0 + L + 13), (12, 14, 28), -1); cv2.rectangle(f, (X0 - 14, Y0 - 14), (X0 + L + 13, Y0 + L + 13), (225, 232, 250), 5, cv2.LINE_AA)
        S[:] = np.clip(big * self.kachel + S * (1 - self.dec), 0, 255).astype(np.uint8)
        fx = lambda x: X0 + (L - x if mir else x); G = np.zeros((H // 4, W // 4, 3), np.uint8)
        for k in (0, 1):
            pts = [(int(fx(self.P[j, k, 0]) / 4), int((Y0 + self.P[j, k, 1]) / 4)) for j in range(max(0, i - 7), i + 1)]
            for m in range(1, len(pts)): cv2.line(G, pts[m - 1], pts[m], K.ints(v * m / len(pts) for v in K.mix(self.fc[k], Wt, .35)), 3 + m, cv2.LINE_AA)
            cv2.circle(G, pts[-1], R // 4 + 4, self.fc[k], -1, cv2.LINE_AA)
        f = cv2.add(f, cv2.resize(cv2.addWeighted(cv2.GaussianBlur(G, (0, 0), 1.6), .55, cv2.GaussianBlur(G, (0, 0), 7), .7, 0), (W, H)))
        for k in (0, 1):
            x, y = fx(self.P[i, k, 0]), Y0 + self.P[i, k, 1]; cv2.circle(f, (int(x * 16), int(y * 16)), (R + 6) * 16, Wt, -1, cv2.LINE_AA, 4); K.blit(f, self.ku[k], x, y)
        if not won: K.put(f, f"{self.N[self.links]} OR {self.N[1 - self.links]}?", 126, Wt, 165, 8, 1, 1 + .02 * math.sin(t * 8)); K.put(f, "MOST TILES WINS", 88, Y, 280, 7)
        else: K.put(f, f"{self.N[self.win]} WINS!", 160, self.fc[self.win], 180, 10, e, .7 + .3 * e); K.put(f, f"{self.stand[self.win]} OF 100 TILES", 88, Y, 300, 8, e)
        for k, x in ((self.links, 275), (1 - self.links, 805)): K.put(f, f"{int(z[k])}%", 150, self.fc[k], 422, 10, 1, 1.12 if z[k] > z[1 - k] else .92, x, 420)
        K.put(f, ":", 110, Wt, 414, 7)
        for t0, a, sp, c, life in self.parts:
            u = (t - t0) / life
            if 0 <= u < 1: v = t - t0; cv2.circle(f, (int((540 + sp * math.cos(a) * v) * 16), int((1000 + sp * math.sin(a) * v - 200 * v + 400 * v * v) * 16)), int(9 * (1 - .6 * u) * 16), c, -1, cv2.LINE_AA, 4)
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n); S.groove(0, END, 126, .85); last = [-1, -1]
        for j, (t, cx, cy, k) in enumerate(self.T):
            if t - last[k] < .06: continue
            last[k] = t; S.bell(t, K.note((4 if k == 0 else 9) + (NG - 1 - cy) % 6), .16, .11, (-.5 if k == 0 else .5))
        alt = 0
        for i in range(30, self.fe):
            s = int(np.sign(self.z[i, 0] - 50))
            if s and s != alt: S.thump(i / FPS, .4, 90) if alt else None; alt = s
        S.thump(END, .6); S.fanfare(END); S.save(path)


T = ["{A} Or {B}: Every Hit Steals Tiles 🔴🔵", "{A} vs {B}: Who Paints More? 🎨", "Pick {A} Or {B} – 100 Tiles, 1 Winner 🏁", "{A} Or {B}? The Lead Keeps Flipping 👀", "{A} vs {B}: 50/50 At The Start ⚔️"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None; n = ep["n"]; a, b = (x[0].title() for x in paar(n)); i = (n - 31 + ep.get("tshift", 0)) % len(T); t = T[i].format(A=a, B=b); t = t if a == "Red" else t.replace(" 🔴🔵", " 🎨")
    if preview is None: K.render(Video(n, ep), out)
    return {"title": t + " #shorts", "description": f"{a} or {b}? Each color starts with 50 tiles. Every time a marble hits the other color, it splashes its own color there. Who owns more tiles at the end? Comment your color 👇\n\nComputer simulation made by Pick A Marble.\n\n#shorts #marble #pickacolor #simulation #satisfying", "tags": ["marble", "pick a color", "color battle", "simulation", "satisfying"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(sieger=v.N[v.win], stand=v.stand, treffer=len(v.T), min0=int(v.z[:v.fe, 0].min()), max0=int(v.z[:v.fe, 0].max()), dauer=v.dur))
