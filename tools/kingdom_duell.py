"""Pick A Kingdom – Duell (Test 27.12.2026, Ja des Nutzers 26.12., 22:35): nur ZWEI Laender auf einer Karte, zwei klare Farben, eine grosse Anzeige. Halb und halb ab Bild 1, die Grenze wandert, bis eine Seite alles hat.
Grund: Studio 26.12.: Karte mit 12 Laendern 32,1 % angesehen, Bounce mit zwei Farben 58,4 %. Zufall mit Schwung, gesucht wird nur ein Startwert mit spaetem Wechsel an der Spitze. Keine Politik, keine Kriegswoerter."""
import math, random
import cv2, numpy as np
import glowkit as K, kingdom_karte as KK
from glowkit import W, H, FPS, C
Wt = (255, 255, 255); Y = (255, 225, 80); END = 15.0; NC = 240
FA = dict(BRAZIL=(28, 190, 84), ARGENTINA=(104, 190, 255), COLOMBIA=(255, 208, 30), CHILE=(236, 52, 52), PERU=(236, 52, 60), URUGUAY=(96, 176, 255), ECUADOR=(255, 208, 30), PARAGUAY=(70, 110, 255), BOLIVIA=(40, 176, 84), VENEZUELA=(255, 208, 30))
FE = dict(BRAZIL="🇧🇷", ARGENTINA="🇦🇷", COLOMBIA="🇨🇴", CHILE="🇨🇱", PERU="🇵🇪", URUGUAY="🇺🇾", ECUADOR="🇪🇨", PARAGUAY="🇵🇾", BOLIVIA="🇧🇴", VENEZUELA="🇻🇪")
# (Seite 0, Seite 1, Richtung von Seite 0 auf der Karte); Nummer 25 = erster Test, Reihenfolge laeuft ab dort durch
DU = [("BRAZIL", "ARGENTINA", (.55, -1)), ("COLOMBIA", "CHILE", (0, -1)), ("PERU", "URUGUAY", (-1, -.3)), ("CHILE", "ARGENTINA", (-1, 0)), ("COLOMBIA", "BRAZIL", (-1, -.4)), ("ECUADOR", "PERU", (0, -1)), ("BRAZIL", "URUGUAY", (0, -1)), ("BOLIVIA", "PARAGUAY", (-1, -.5)), ("VENEZUELA", "ARGENTINA", (0, -1)),
      ("PERU", "BRAZIL", (-1, 0)), ("COLOMBIA", "PERU", (0, -1)), ("CHILE", "URUGUAY", (-1, 0)), ("ECUADOR", "PARAGUAY", (-1, -1)), ("VENEZUELA", "CHILE", (.4, -1)), ("PERU", "ARGENTINA", (0, -1)), ("COLOMBIA", "PARAGUAY", (0, -1)),
      ("BOLIVIA", "CHILE", (1, -.5)), ("VENEZUELA", "BRAZIL", (-.4, -1)), ("BOLIVIA", "ARGENTINA", (0, -1)), ("BRAZIL", "PARAGUAY", (1, -.3)), ("PERU", "BOLIVIA", (-1, -.6))]   # ab 41 neue Nachbarpaare (31.12.2026), nur klar verschiedene Farben
PAL = [((12, 44, 74), (4, 12, 30)), ((52, 26, 96), (12, 6, 32)), ((10, 70, 78), (2, 18, 26)), ((78, 28, 52), (20, 6, 14))]
paar = lambda n: DU[(n - 25) % len(DU)]


class Video:
    def __init__(self, n, ep=None):
        self.links = 0; self.n = n; a, b, ri = paar(n); self.N = [a, b]; self.col = [FA[a], FA[b]]; self.bg = K.background(*PAL[(n - 25) % len(PAL)], .5); L = (KK.karte("sued")[1] > 0).astype(np.uint8); ys, xs = np.nonzero(L); L = L[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; s = 1000 / L.shape[0]; L = cv2.resize(L, None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST); L = np.pad(L, 6); self.land = L > 0; self.h, self.w = L.shape; self.x0, self.y0 = (W - self.w) // 2, 545
        k, _, _, _ = None, 0, 0, 0; cc, lab, st, _ = cv2.connectedComponentsWithStats(L); self.land &= lab == 1 + int(st[1:, 4].argmax()); ys, xs = np.nonzero(self.land); rs = np.random.RandomState(n); P = np.stack([xs, ys], 1)[rs.choice(len(xs), NC, False)].astype(np.float32); Q = np.stack([xs, ys], 1)[::37].astype(np.float32)
        near = lambda q: np.concatenate([((q[a:a + 4000, None] - P[None]) ** 2).sum(2).argmin(1) for a in range(0, len(q), 4000)])
        for _ in range(12): c = near(Q); P = np.stack([Q[c == i].mean(0) if (c == i).any() else P[i] for i in range(NC)])
        self.L = np.zeros((self.h, self.w), np.uint8); self.L[ys, xs] = near(np.stack([xs, ys], 1).astype(np.float32)); self.P = P; nb = [set() for _ in range(NC)]
        for a, b, m in ((self.L[:, :-1], self.L[:, 1:], self.land[:, :-1] & self.land[:, 1:]), (self.L[:-1], self.L[1:], self.land[:-1] & self.land[1:])):
            for i, j in set(zip(a[m & (a != b)].tolist(), b[m & (a != b)].tolist())): nb[i].add(j); nb[j].add(i)
        d = -(P[:, 0] * ri[0] + P[:, 1] * ri[1]); o = np.argsort(d); s0 = np.ones(NC, int); s0[o[:NC // 2]] = 0; best = None              # Nordosten = Seite 0, Suedwesten = Seite 1, genau halb
        for sd in range(4000):
            r = random.Random(n * 7001 + sd); own = s0.tolist(); log = []; z = NC // 2; Z = [z]; m = 0.0
            while 0 < z < NC and len(log) < 1500:
                m += -.012 * m + r.gauss(0, .16); a = 0 if r.random() < 1 / (1 + math.exp(-m)) else 1; c = [j for j in range(NC) if own[j] != a and any(own[k] == a for k in nb[j])]; g = [sum(own[k] == a for k in nb[j]) ** 2 for j in c]; j = r.choices(c, g)[0]; own[j] = a; z += 1 if a == 0 else -1; log.append(j); Z.append(z)
            if 0 < z < NC or not 420 <= len(log) <= 1300: continue
            Z = np.array(Z); w = 0 if z else 1; v = Z / NC if w == 0 else 1 - Z / NC; f = np.nonzero(v < .5)[0]; ne = len(log); last = f[-1] / ne if len(f) else 0; tief = v[ne // 6:].min(); we = int((np.diff(np.sign(v[ne // 25:] - .5)) != 0).sum()); sc = abs(last - .66) * 4 + abs(tief - .27) * 3 + max(0, 3 - we) * .4
            if best is None or sc < best[0]: best = (sc, log, Z, w, last, tief)
            if sc < .3: break
        _, self.log, self.Z, self.win, self.last, self.tief = best; self.own0 = s0; self.dur = round((END + 1.5) * FPS) / FPS; nf = int(self.dur * FPS) + 2; self.q = np.clip((np.arange(nf) / FPS - .15) / (END - .15), 0, 1) * len(self.log); self.q = self.q.astype(int); self.z = np.stack([self.Z[self.q], NC - self.Z[self.q]], 1)
        self.fl = [cv2.cvtColor(cv2.imread(KK.A + f"flagge_{x}.png"), cv2.COLOR_BGR2RGB) for x in self.N]; self.bad = [self.badge(f, 300) for f in self.fl]; O = np.empty((nf, NC), np.uint8); cur = s0.copy(); a = 0
        for i in range(nf):
            for j in self.log[a:self.q[i]]: cur[j] ^= 1
            a = self.q[i]; O[i] = cur
        self.O = O; T = np.zeros((nf, 2, 3), np.float32); G = np.array([(self.L[self.land] == i).sum() for i in range(NC)], np.float32)
        for i in range(nf):
            for k in (0, 1):
                g = G * (O[i] == k); T[i, k] = (*((P * g[:, None]).sum(0) / g.sum()), g.sum() / G.sum()) if g.sum() else T[i - 1, k] * (1, 1, 0)
        for k in (0, 1): T[:, k] = cv2.blur(T[:, k], (1, 9), borderType=cv2.BORDER_REPLICATE)
        self.T = T; e = cv2.dilate(self.land.astype(np.uint8), np.ones((9, 9))) - self.land.astype(np.uint8); self.rand = cv2.GaussianBlur(e.astype(np.float32), (0, 0), 1)[..., None]; rg = random.Random(n); self.parts = [(END + rg.uniform(0, .3), rg.uniform(0, math.tau), rg.uniform(200, 1000), [Wt, Y, self.col[self.win]][j % 3], rg.uniform(.7, 1.3)) for j in range(150)]

    def badge(self, f, s):
        h = s * 2 // 3; im = cv2.resize(f, (s, h), interpolation=cv2.INTER_AREA); a = np.zeros((h, s), np.uint8); r = 26; cv2.rectangle(a, (r, 0), (s - r, h), 255, -1); cv2.rectangle(a, (0, r), (s, h - r), 255, -1)
        for x, y in ((r, r), (s - r - 1, r), (r, h - r - 1), (s - r - 1, h - r - 1)): cv2.circle(a, (x, y), r, 255, -1, cv2.LINE_AA)
        i = cv2.erode(a, np.ones((15, 15), np.uint8), borderValue=0)[..., None] / 255; return np.dstack([(im * i + 255 * (1 - i)).astype(np.uint8), a])

    def frame(self, t):
        i = min(len(self.q) - 1, int(round(t * FPS))); won = t >= END; f = self.bg.copy(); lut = self.O[i][self.L]; c = np.array(self.col, np.uint8)[lut]; gr = cv2.morphologyEx(lut, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); gr[~self.land] = 0; gr = cv2.dilate(gr, np.ones((7, 7), np.uint8)); gr[~self.land] = 0; gl = cv2.GaussianBlur(gr.astype(np.float32), (0, 0), 14)[..., None]; ln = cv2.GaussianBlur(gr.astype(np.float32), (0, 0), 1.2)[..., None]
        o = c * (1 - np.clip(gl * .9, 0, .6)) + 255 * np.clip(gl * .9, 0, .6); o = o * (1 - ln) + 255 * ln; R = f[self.y0:self.y0 + self.h, self.x0:self.x0 + self.w]; m = self.land[..., None]; R[:] = np.clip(np.where(m, o, R * (1 - self.rand) + 255 * self.rand), 0, 255).astype(np.uint8); z = self.z[i]
        A, B = self.T[i]; sch = max(0, 205 - (B[1] - A[1])) / 2 * min(1, max(0, 300 - abs(A[0] - B[0])) / 90) * min(1, min(A[2], B[2]) / .12)      # Flaggen nie uebereinander: Seite 0 nach oben, Seite 1 nach unten
        for k in (0, 1):
            x, y, a = self.T[i, k]; y += -sch if k == 0 else sch
            if a > .05: K.blit(f, self.bad[k], self.x0 + x, self.y0 + y, min(1, (a - .05) / .05), .32 + .68 * math.sqrt(a) * (1 + (.08 * math.exp(-(t - END) * 5) if won else 0)))
        if not won: K.put(f, "PICK A COUNTRY!", 126, Wt, 175, 8, 1, 1 + .02 * math.sin(t * 8)); K.put(f, "WHO TAKES THE MAP?", 84, Y, 290, 7)
        else: e = C.ease_out(min(1, (t - END) / .3)); K.put(f, self.N[self.win], 160, Wt, 175, 9, e, .7 + .3 * e, maxw=980); K.put(f, "TOOK IT ALL!", 104, Y, 300, 8, e)
        pr = int(round(100 * z[0] / NC)); pr = min(99, max(1, pr)) if 0 < z[0] < NC else pr
        for k, x in ((self.links, 275), (1 - self.links, 805)): v = pr if k == 0 else 100 - pr; K.put(f, f"{v}%", 150, self.col[k], 440, 10, 1, 1.0 if v == 100 else 1.12 if z[k] > z[1 - k] else .92, x, 420)
        K.put(f, ":", 110, Wt, 432, 7)
        for t0, a, sp, c, life in self.parts:
            u = (t - t0) / life
            if 0 <= u < 1: v = t - t0; cv2.circle(f, (int((540 + sp * math.cos(a) * v) * 16), int((950 + sp * math.sin(a) * v - 200 * v + 400 * v * v) * 16)), int(9 * (1 - .6 * u) * 16), c, -1, cv2.LINE_AA, 4)
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n); S.groove(0, END, 128, .85); v = self.z[:, 0] / NC; alt = v[0] > .5
        for i in range(4, int(END * FPS), 5): d = abs(v[i] - v[i - 4]); S.bell(i / FPS, K.note(int(3 + 14 * max(v[i], 1 - v[i]) + i // 5 % 3)), .10 + min(.18, d * 3), .13, .5 if v[i] < v[i - 4] else -.5)
        for i in range(9, int(END * FPS)):
            s = v[i] > .5
            if s != alt and v[i] != .5: alt = s; S.thump(i / FPS, .4, 90)
        S.thump(END, .6); S.fanfare(END); S.save(path)


T = ["{A} vs {B}: Who Takes The Map?", "{A} Or {B}? Pick One Side", "Half {A}, Half {B} – Who Wins It All?", "{A} vs {B}: The Line Keeps Moving", "Pick {A} Or {B} Before It Flips", "{A} Against {B}: 1 Map, 1 Winner", "Can {A} Turn It Around Against {B}?", "{A} Or {B}? Watch The Border",
     "{A} vs {B}: 50/50 Until It Isn't", "Who Do You Trust: {A} Or {B}?", "{A} vs {B}: Don't Switch Sides"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None; n = ep["n"]; a, b, _ = paar(n); e, g = FE[a], FE[b]
    if preview is None: K.render(Video(n, ep), out)
    return {"title": T[(n - 25 + ep.get("tshift", 0)) % len(T)].format(A=a.title(), B=b.title()) + f" {e}{g} #shorts", "description": f"{a.title()} or {b.title()}? Both start with half of the map. The line moves at random until one side has it all. Which one did you pick? 👇\n\nRandom computer simulation just for fun – no political meaning.\n\n#shorts #map #simulation #{a.lower()} #{b.lower()}", "tags": ["map simulation", "simulation", a.lower(), b.lower(), "south america"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(sieger=v.N[v.win], schritte=len(v.log), letzter=round(v.last, 2), tief=round(float(v.tief), 2), dauer=v.dur))
