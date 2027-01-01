"""Pick A Country – Duell (Test 27.12.2026, Wunsch von Gzim 13:49): nur ZWEI Laender, grosse Flaggenkugeln, 1 raus = 2 zurueck, wer am Schluss mehr hat, gewinnt.
Grund: Grundregel «das oder das» (Bounce Rot/Blau und Kingdom-Duell je 59,3 % angesehen). Gleiche Physik wie country_doppel."""
import ctypes, math, os, random, sys
import cv2, numpy as np
import glowkit as K, bounce_mehr as BM, country as CO, country_glow as CG
from glowkit import W, H, FPS, C
CX, CY, RG, TH = 540, 1075, 470, 18; MB = 700; R = 40; NS = 2; END = 14.5; Wt = (255, 255, 255); Y = (255, 225, 80)
SOFORT = range(19, 10 ** 6)                                                     # kein grosser Anfang, Kugeln ab Bild 1: Test 30.12.2026 59,1 % gegen 48 % Schnitt mit grossem Anfang, uebernommen


DU = [("SPAIN", "SWEDEN"), ("ITALY", "BRAZIL"), ("JAPAN", "GERMANY"), ("FRANCE", "ARGENTINA"), ("SWITZERLAND", "GREECE"), ("BELGIUM", "NORWAY"), ("MEXICO", "POLAND"), ("NETHERLANDS", "SPAIN"), ("IRELAND", "DENMARK"), ("COLOMBIA", "PERU")]


NEU = {27: ("FRANCE", "BRAZIL"), 28: ("JAPAN", "SWEDEN"), 29: ("GERMANY", "GREECE"), 30: ("MEXICO", "ARGENTINA"), 31: ("COLOMBIA", "IRELAND"), 32: ("NETHERLANDS", "BRAZIL"), 33: ("BELGIUM", "GREECE"), 34: ("NORWAY", "IRELAND"), 35: ("CHILE", "BRAZIL"), 36: ("PERU", "GREECE")}   # fest pro Folge (Antigravity 005, Ja von Gzim 01.01.2027); DU nicht verlaengern, sonst verschiebt sich die Reihenfolge


def wahl(n): by = {f[0]: f for f in CO.FLAGS}; return [by[x] for x in NEU.get(n) or DU[(n - 12) % len(DU)]]


class Video:
    def __init__(self, n, ep=None):
        self.n = n; rg = random.Random(5200 + n); top, bot, self.c1, _ = CG.PAL[K.farbe(n, len(CG.PAL))]; self.bg = K.background(top, bot, .5); self.f = wahl(n); self.links = 0; self.N = [x[0] for x in self.f]; self.fc = [(255, 214, 60), (90, 180, 255)]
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
            if len(X) < 8 or not 1.25 < X[0, 0] < 2.6: continue
            z = np.ones((fr, NS), int); f = np.minimum((X[:, 0] * 30).astype(int) + 1, fr - 1)
            for a, b in zip(f, X[:, 5].astype(int)): z[a:, b] += 1
            e = z[int(END * 30)]; tot = e.sum(); s = np.sort(e)[::-1]
            if not 26 < tot < 95 or s[0] == s[1] or s[0] - s[1] > .2 * tot or e.min() < 3: continue
            lead = np.argmax(z[45:int(END * 30)], 1); w = int((np.diff(lead) != 0).sum()); spaet = np.nonzero(lead != int(np.argmax(e)))[0]
            if not 2 <= w <= 14 or not len(spaet) or spaet[-1] < 210: continue            # der spätere Sieger führt frühestens ab Sekunde 8.5 endgültig
            sc = abs(X[0, 0] - 1.6) + np.diff(X[:7, 0]).max() * .4 + max(0, 330 - spaet[-1]) / 150
            if best is None or sc < best[0]: best = (sc, om, gap, a0, out.reshape(fr, MB, 2), fam, E, z)
            if sc < 1.3: break
        if best is None: raise SystemExit("kein Ablauf")
        _, self.om, self.gap, self.a0, self.X, self.fam, self.E, self.z = best; self.zahl = [int(v) for v in self.z[int(END * 30)]]; self.win = int(np.argmax(self.zahl)); self.end = END

    def frame(self, t):
        f = self.bg.copy(); F = 16; won = t >= END; fi = min(int(t * 30), int(END * 30)); z = self.z[fi]; P = lambda x, y: (int((CX + x) * F), int((CY + y) * F)); a = self.a0 + self.om * min(t, END); le = [e for e in self.E if e[1] == 1 and e[0] <= t]; kick = math.exp(-(t - le[-1][0]) * 9) if le else 0
        g = np.zeros((H // 4, W // 4, 3), np.uint8); an = np.linspace(a + self.gap, a + math.tau, 240) if not won else np.linspace(0, math.tau, 240); pl = lambda q: np.stack([(CX + q * np.cos(an)) * F, (CY + q * np.sin(an)) * F], 1).round().astype(np.int32)
        cv2.polylines(g, [pl(RG) // 64], False, self.c1, 7, cv2.LINE_AA); f = cv2.add(f, cv2.resize(cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), 2.4), .6, cv2.GaussianBlur(g, (0, 0), 11), 1 + .5 * kick, 0), (W, H)))
        rr = RG + 5 * kick; cv2.polylines(f, [pl(rr)], False, K.ints(K.mix(self.c1, (0, 0, 0), .35)), TH + 6, cv2.LINE_AA, 4); cv2.polylines(f, [pl(rr)], False, self.c1, TH - 2, cv2.LINE_AA, 4); cv2.polylines(f, [pl(rr + 3)], False, K.ints(K.mix(self.c1, Wt, .75)), 4, cv2.LINE_AA, 4)
        for i in np.nonzero(self.X[fi, :, 0] < 1e8)[0]:
            x, y = self.X[fi, i]
            q = 0 if self.n in SOFORT else 1 - C.ease_io(min(1, max(0, t - .7) / .45)); s = 1 + 3.6 * q                          # Bild 1: Flaggen gross, dann auf Spielgroesse
            if abs(x) < 620: K.blit(f, self.gr[self.fam[i]] if q > 0 else self.spr[self.fam[i]], CX + x * (1 - q) + (-215 + 430 * self.fam[i]) * q, CY + y * (1 - q), 1 if not won or self.fam[i] == self.win else max(.12, 1 - (t - END) * 4), s * 2 * R / 420 if q > 0 else 1)
        if not won:
            for e in (an[0], an[-1]): cv2.circle(f, P(rr * math.cos(e), rr * math.sin(e)), 15 * F, Y, -1, cv2.LINE_AA, 4)
            for e in le[-1:]:                                                            # «x2» fliegt bei jedem Ausbruch auf
                d = t - e[0]
                if d < .45: K.put(f, "x2", 110, Y, CY - 40 - 160 * d, 8, 1 - d / .45, 1, CX)
            K.put(f, "PICK A COUNTRY!", 126, Wt, 165, 8, 1, 1 + .02 * math.sin(t * 8)); K.put(f, "MOST BALLS WINS", 88, Y, 280, 7)
        for k, x in ((0, 150), (1, 930)):                                                # grosser Stand oben, Flagge aussen
            hot = z[k] > z[1 - k]; K.blit(f, self.gr[k], x, 430, 1, .40); K.put(f, str(int(z[k])), 170, Y if hot else Wt, 432, 10, 1, 1.05 if hot else .9, x + (212 if k == 0 else -212), 220)
        K.put(f, ":", 130, Wt, 422, 8)
        if t < 1.6 and self.n in SOFORT:                                                # Namen unter den Flaggen, Spiel laeuft schon
            for k in (0, 1): K.put(f, self.N[k], 64, Wt, 535, 7, min(1, (1.6 - t) / .3), 1, 215 + 650 * k, 330)
        elif t < 1.2:
            for k in (0, 1): K.put(f, self.N[k], 92, Wt, CY + 235, 8, min(1, (1.2 - t) / .3), 1, CX - 215 + 430 * k, 400)
        if won:
            d = t - END; e = C.ease_out(min(1, d / .3)); K.blit(f, self.gr[self.win], CX, CY, e, .5 + .5 * e)
            for t0, vx, vy, c, life in self.parts:
                u = (t - t0) / life
                if 0 <= u < 1: q = t - t0; cv2.circle(f, P(vx * q, vy * q + 400 * q * q), int(9 * (1 - .6 * u) * F), c, -1, cv2.LINE_AA, 4)
            K.put(f, self.f[self.win][0], 150, Wt, 165, 9, e, maxw=940); K.put(f, f"WINS WITH {self.zahl[self.win]}!", 100, Y, 290, 8, e); pass
        return f

    def audio(self, path):
        A = K.Sound(self.dur, self.n); A.groove(0, END, 124, .8); last = -1; k = 0
        for e in self.E:
            if e[1] == 0 and e[0] - last > .07 and e[0] < END: A.bell(e[0], K.note(4 + int(k) % 9), .16, .07, .8 * e[3] / RG); last = e[0]; k += 1
            if e[1] == 1 and e[0] < END: A.bell(e[0], K.note(min(18, 6 + int(e[5]) * 2)), .4, .16); A.bell(e[0] + .06, K.note(min(20, 9 + int(e[5]) * 2)), .4, .14)
        A.thump(END, .6); A.fanfare(END); A.save(path)


T = ["{A} Or {B}? Every Escape Doubles It", "{A} vs {B}: Who Ends With More?", "Pick {A} Or {B} – No Switching", "1 {A} vs 1 {B}: It Doubles Fast", "{A} Or {B}? Watch The Last Second", "{A} Against {B}: Most Balls Wins", "Can {A} Catch {B}?"]


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None; n = ep["n"]; a, b = wahl(n); A, B = a[0].title(), b[0].title()
    if preview is None: K.render(Video(n, ep), out)
    return {"title": T[(n - 12 + ep.get("tshift", 0)) % len(T)].format(A=A, B=B) + f" {CO.emoji(a[0])}{CO.emoji(b[0])} #shorts", "description": f"{A} or {B}? One ball each. Every ball that falls out of the ring comes back as two. The country with the most balls wins. Which one did you pick? 👇\n\nRandom computer simulation just for fun – no political meaning.\n\n#shorts #countryballs #flags #simulation #satisfying", "tags": ["country battle", "countryballs", "flag battle", "simulation", "satisfying"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(flaggen=[x[0] for x in v.f], zahl=v.zahl, sieger=v.f[v.win][0], dauer=v.dur))
