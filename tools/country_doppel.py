"""Pick A Country – «1 raus, 2 kommen zurück» (25.12.2026, Ziel 60 %): das beste Bounce-Prinzip (60–66 % angesehen) mit 4 Flaggen.
Jede Flagge startet mit 1 Kugel. Wer durch die Lücke fällt, kommt doppelt zurück. Am Schluss gewinnt das Land mit den meisten Kugeln.
Ehrliche Physik (multi2.c), gesucht wird nur ein Startwert mit knappem Ende."""
import ctypes, math, os, random, sys
import cv2, numpy as np
import glowkit as K, bounce_mehr as BM, country as CO, country_glow as CG
from glowkit import W, H, FPS, C
CX, CY, RG, TH = 540, 930, 470, 18; MB = 700; R = 33; NS = 4; END = 14.5; Wt = (255, 255, 255); Y = (255, 225, 80)


GR = [["AUSTRIA", "SWITZERLAND", "POLAND", "INDONESIA", "DENMARK", "PERU", "ALBANIA", "JAPAN"], ["IRELAND", "ITALY", "MEXICO", "HUNGARY", "NIGERIA", "BULGARIA"], ["COLOMBIA", "BELGIUM", "GERMANY", "SPAIN"], ["FRANCE", "NETHERLANDS", "NORWAY", "CHILE", "THAILAND"], ["ARGENTINA", "GREECE", "FINLAND", "ESTONIA"], ["BRAZIL"], ["SWEDEN"], ["BANGLADESH"]]


def wahl(n):
    """4 Flaggen, die man auf einen Blick unterscheidet (aus 4 verschiedenen Farbgruppen, die grossen Gruppen haeufiger)"""
    rg = random.Random(5200 + n); g = []
    while len(g) < NS:
        q = rg.choices(range(len(GR)), [3, 3, 3, 3, 2, 2, 1, .4])[0]
        if q not in g: g.append(q)
    by = {f[0]: f for f in CO.FLAGS}; return [by[rg.choice(GR[q])] for q in g]


class Video:
    def __init__(self, n, ep=None):
        self.n = n; rg = random.Random(5200 + n); top, bot, self.c1, _ = CG.PAL[K.farbe(n, len(CG.PAL))]; self.bg = K.background(top, bot, .5); self.f = wahl(n)
        cl = CG.Video.clean; tex = [cl(self, kind, cols) for _, kind, cols in self.f]; self.gr = [K.sphere(cv2.resize(t, (420, 420), interpolation=cv2.INTER_AREA), 420) for t in tex]
        self.spr = [cv2.resize(g, (2 * R, 2 * R), interpolation=cv2.INTER_AREA) for g in self.gr]; self.mini = [cv2.resize(g, (120, 120), interpolation=cv2.INTER_AREA) for g in self.gr]
        self.suche(); self.dur = round((END + 1.5) * FPS) / FPS; self.parts = []
        for j in range(150): a = rg.uniform(0, math.tau); s = rg.uniform(200, 1000); self.parts.append((END + rg.uniform(0, .3), s * math.cos(a), s * math.sin(a) - 200, [self.c1, Wt, Y][j % 3], rg.uniform(.7, 1.3)))

    def suche(self):
        L = BM.lib(); fr = int((END + 2) * 30); rnd = random.Random(self.n * 41 + 11); best = None; I = ctypes.c_int
        for q in range(2500):
            om = rnd.choice([-1, 1]) * rnd.uniform(.8, 1.3); gap = math.radians(rnd.uniform(46, 66)); a0 = rnd.uniform(0, math.tau); out = np.zeros(fr * MB * 2); fam = np.zeros(MB, np.int32); ev = np.zeros(6 * 30000); voll = I(0)
            m = L.multi2(MB, 2, NS, K.D(R), K.D(RG - TH / 2), K.D(om), K.D(a0), K.D(gap), ctypes.c_uint(rnd.randrange(1 << 30)), fr, 8, K.D(260), K.D(END), K.ptr(out), fam.ctypes.data_as(ctypes.POINTER(I)), K.ptr(ev), 30000, ctypes.byref(voll))
            if voll.value: continue
            E = ev[:6 * m].reshape(-1, 6).copy(); X = E[E[:, 1] == 1]
            if len(X) < 12 or X[0, 0] > 1.6: continue
            z = np.ones((fr, NS), int); f = np.minimum((X[:, 0] * 30).astype(int) + 1, fr - 1)
            for a, b in zip(f, X[:, 5].astype(int)): z[a:, b] += 1
            e = z[int(END * 30)]; tot = e.sum(); s = np.sort(e)[::-1]
            if not 55 < tot < 170 or s[0] == s[1] or s[0] - s[1] > .12 * tot or e.min() < 3: continue
            lead = np.argmax(z[45:int(END * 30)], 1); w = int((np.diff(lead) != 0).sum()); spaet = np.nonzero(lead != int(np.argmax(e)))[0]
            if not 2 <= w <= 14 or not len(spaet) or spaet[-1] < 210: continue            # der spätere Sieger führt frühestens ab Sekunde 8.5 endgültig
            sc = abs(X[0, 0] - .9) + np.diff(X[:7, 0]).max() * .4 + max(0, 330 - spaet[-1]) / 150
            if best is None or sc < best[0]: best = (sc, om, gap, a0, out.reshape(fr, MB, 2), fam, E, z)
            if sc < 1.3: break
        if best is None: raise SystemExit("kein Ablauf")
        _, self.om, self.gap, self.a0, self.X, self.fam, self.E, self.z = best; self.zahl = [int(v) for v in self.z[int(END * 30)]]; self.win = int(np.argmax(self.zahl))

    def frame(self, t):
        f = self.bg.copy(); F = 16; won = t >= END; fi = min(int(t * 30), int(END * 30)); z = self.z[fi]; P = lambda x, y: (int((CX + x) * F), int((CY + y) * F)); a = self.a0 + self.om * min(t, END); le = [e for e in self.E if e[1] == 1 and e[0] <= t]; kick = math.exp(-(t - le[-1][0]) * 9) if le else 0
        g = np.zeros((H // 4, W // 4, 3), np.uint8); an = np.linspace(a + self.gap, a + math.tau, 240) if not won else np.linspace(0, math.tau, 240); pl = lambda q: np.stack([(CX + q * np.cos(an)) * F, (CY + q * np.sin(an)) * F], 1).round().astype(np.int32)
        cv2.polylines(g, [pl(RG) // 64], False, self.c1, 7, cv2.LINE_AA); f = cv2.add(f, cv2.resize(cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), 2.4), .6, cv2.GaussianBlur(g, (0, 0), 11), 1 + .5 * kick, 0), (W, H)))
        rr = RG + 5 * kick; cv2.polylines(f, [pl(rr)], False, K.ints(K.mix(self.c1, (0, 0, 0), .35)), TH + 6, cv2.LINE_AA, 4); cv2.polylines(f, [pl(rr)], False, self.c1, TH - 2, cv2.LINE_AA, 4); cv2.polylines(f, [pl(rr + 3)], False, K.ints(K.mix(self.c1, Wt, .75)), 4, cv2.LINE_AA, 4)
        for i in np.nonzero(self.X[fi, :, 0] < 1e8)[0]:
            x, y = self.X[fi, i]
            q = 1 - C.ease_io(min(1, t / .95)); s = 1 + 1.7 * q                          # Bild 1: Flaggen gross, dann auf Spielgroesse
            if abs(x) < 620: K.blit(f, self.gr[self.fam[i]] if q > 0 else self.spr[self.fam[i]], CX + x * s * (1 + .3 * q), CY + y * s * (1 + .3 * q), 1 if not won or self.fam[i] == self.win else max(.12, 1 - (t - END) * 4), s * 2 * R / 420 if q > 0 else 1)
        if not won:
            for e in (an[0], an[-1]): cv2.circle(f, P(rr * math.cos(e), rr * math.sin(e)), 15 * F, Y, -1, cv2.LINE_AA, 4)
            for e in le[-1:]:                                                            # «x2» fliegt bei jedem Ausbruch auf
                d = t - e[0]
                if d < .45: K.put(f, "x2", 110, Y, CY - 40 - 160 * d, 8, 1 - d / .45, 1, CX)
            K.put(f, "PICK A COUNTRY!", 118, Wt, 200, 8, 1, 1 + .02 * math.sin(t * 8)); K.put(f, "1 GETS OUT = 2 COME BACK", 84, Y, 318, 7)
        order = np.argsort(-z, kind="stable"); lead = int(order[0])
        for k in range(NS):                                                              # Stand unter dem Ring
            cx = 150 + 260 * k; hot = k == (self.win if won else lead) and (won or z[order[0]] > z[order[1]]); K.panel(f, cx - 120, 1432, cx + 120, 1536, 30, .4); K.blit(f, self.mini[k], cx - 62, 1484, 1, .78); K.put(f, str(int(z[k])), 84, Y if hot else Wt, 1484, 6, 1, 1.08 if hot else 1, cx + 42, 130)
        if won:
            d = t - END; e = C.ease_out(min(1, d / .3)); K.blit(f, self.gr[self.win], CX, CY - 40, e, .5 + .5 * e)
            for t0, vx, vy, c, life in self.parts:
                u = (t - t0) / life
                if 0 <= u < 1: q = t - t0; cv2.circle(f, P(vx * q, vy * q + 400 * q * q), int(9 * (1 - .6 * u) * F), c, -1, cv2.LINE_AA, 4)
            K.put(f, self.f[self.win][0], 150, Wt, 200, 9, e, maxw=940); K.put(f, f"WINS WITH {self.zahl[self.win]}!", 104, Y, 326, 8, e); K.put(f, "Which 4 countries next?", 82, Wt, 1290, 7, C.clamp((d - .4) * 5))
        return f

    def audio(self, path):
        A = K.Sound(self.dur, self.n); A.groove(0, END, 124, .8); last = -1; k = 0
        for e in self.E:
            if e[1] == 0 and e[0] - last > .07 and e[0] < END: A.bell(e[0], K.note(4 + int(k) % 9), .16, .07, .8 * e[3] / RG); last = e[0]; k += 1
            if e[1] == 1 and e[0] < END: A.bell(e[0], K.note(min(18, 6 + int(e[5]) * 2)), .4, .16); A.bell(e[0] + .06, K.note(min(20, 9 + int(e[5]) * 2)), .4, .14)
        A.thump(END, .6); A.fanfare(END); A.save(path)


T = ["1 Gets Out, 2 Come Back – Which Country Wins?", "{A}, {B}, {C} Or {D}? Most Balls Wins", "Every Escape Doubles The Flag", "4 Flags Start With 1 Ball Each… Who Takes Over?", "Pick 1 Of 4 Countries – It Doubles Fast", "{A} vs {B} vs {C} vs {D}: Who Multiplies Most?", "Falling Out Is Good Here – Pick A Flag", "Which Flag Fills The Ring?",
     "Your Country Doubles Every Time It Escapes", "From 1 Ball To How Many? {A} Or {B}", "This Flag Battle Gets Crowded", "The Lead Changes Until The End – Pick A Country"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None; n = ep["n"]; f = [x[0] for x in wahl(n)]
    if preview is None: K.render(Video(n, ep), out)
    t = T[(n + ep.get("tshift", 0)) % len(T)].format(**{k: x.title() for k, x in zip("ABCD", f)}); em = "".join(CO.emoji(x) for x in f)
    return {"title": f"{t} {em} #shorts"[:100], "description": f"4 countries, 1 ball each. Every ball that falls out of the ring comes back as two. The country with the most balls wins. Which 4 countries should play next? 👇\n\nIn this one: {', '.join(x.title() for x in f)}.\n\nRandom computer simulation just for fun – no political meaning.\n\n#shorts #countryballs #flags #simulation #satisfying",
            "tags": ["country battle", "countryballs", "flag battle", "simulation", "satisfying"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(flaggen=[x[0] for x in v.f], zahl=v.zahl, sieger=v.f[v.win][0], dauer=v.dur))
