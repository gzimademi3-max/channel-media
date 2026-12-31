"""The Bounce Lab – «Ball verdoppelt sich» in drei Abläufen (25.12.2026, Nutzer: das beste Format nehmen, Ringe ersetzen).
n % 4: 0 und 2 = klassisch (bounce_glow2 «multi», unverändert), 1 = zwei Farben gegeneinander, 3 = «1 entkommt, 3 kommen zurück». Ehrliche Physik, nur der Startwert wird ausgesucht."""
import ctypes, math, os, random, subprocess, tempfile
import cv2, numpy as np
import glowkit as K, bounce_glow2 as G
from glowkit import W, H, FPS, C
CX, CY, RG, TH = G.CX, G.CY, G.RG, G.TH; MB = 1100; Wt = (255, 255, 255); Y = (255, 225, 80)
DUO = [(("RED", (255, 66, 78)), ("BLUE", (58, 150, 255))), (("GREEN", (62, 222, 110)), ("PINK", (255, 96, 190))), (("YELLOW", (255, 214, 50)), ("PURPLE", (176, 98, 255))), (("ORANGE", (255, 146, 40)), ("CYAN", (52, 220, 232)))]
ART = ("klassisch", "duo", "klassisch", "drei"); ART2 = ("duo",) * 4      # ab 22 NUR zwei Farben (Gzim 27.12. 11:12): 58,4 % angesehen, Zahl schaetzen 45,3 und 42,0 %
art = lambda n: (ART2 if n >= 22 else ART)[n % 4]; paar = lambda n: DUO[((n + n // 4) if n >= 22 else n // 4) % 4]; kern = lambda n: 2 * (14 + n // 2) + 1          # klassisch: ungerade Nummern ab 29, bisher bis 25 gebraucht

GROSS = {22}                    # Test 27.12.2026 (Ja vom Nutzer, nur 1 Short): die zwei Baelle starten gross und beschriftet und schrumpfen in ihre Bahn; Vergleich 58,4 % angesehen
_l = None
def lib():
    global _l
    if _l is None:
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "multi2.c"); so = os.path.join(tempfile.gettempdir(), f"multi2_{int(os.path.getmtime(src))}.so")
        if not os.path.exists(so): t = f"{so}.{os.getpid()}"; subprocess.run(["gcc", "-O2", "-ffp-contract=off", "-shared", "-fPIC", "-o", t, src, "-lm"], check=True); os.replace(t, so)
        _l = ctypes.CDLL(so)
    return _l


class Video(G.Video):
    def __init__(self, n):
        self.nr = n; self.a = art(n); super().__init__(kern(n) if self.a == "klassisch" else 100001 + 2 * n)
        if self.a == "duo": self.paar = paar(n); self.fc = [c for _, c in self.paar]; self.parts = [p[:5] + (random.Random(i).choice([self.fc[self.sieger], Wt]),) + p[6:] for i, p in enumerate(self.parts)]

    def multi(self):
        if self.a == "klassisch": return super().multi()
        L = lib(); fr = 19 * 30; rnd = random.Random(self.nr * 23 + 7); best = None; duo = self.a == "duo"; kb, ns = (2, 2) if duo else (3, 1); r = 17 if duo else 15; self.r = r; I = ctypes.c_int
        for q in range(9000 if self.nr in GROSS else 900):
            om = rnd.choice([-1, 1]) * rnd.uniform(.8, 1.3); gap = math.radians(rnd.uniform(58, 78) if duo else rnd.uniform(44, 60)); a0 = rnd.uniform(0, math.tau); out = np.zeros(fr * MB * 2); fam = np.zeros(MB, np.int32); ev = np.zeros(6 * 40000); voll = I(0)
            m = L.multi2(MB, kb, ns, K.D(r), K.D(RG - TH / 2), K.D(om), K.D(a0), K.D(gap), ctypes.c_uint(rnd.randrange(1 << 30)), fr, 8, K.D(260), K.D(16.5), K.ptr(out), fam.ctypes.data_as(ctypes.POINTER(I)), K.ptr(ev), 40000, ctypes.byref(voll))
            if voll.value: continue
            E = ev[:6 * m].reshape(-1, 6).copy(); X = E[E[:, 1] == 1]
            if len(X) < 5 or X[0, 0] > 2.4 or (self.nr in GROSS and X[0, 0] < 1.22): continue
            z = np.ones((fr, ns), int); f = np.minimum((X[:, 0] * 30).astype(int) + 1, fr - 1)
            for a, b in zip(f, X[:, 5].astype(int)): z[a:, b] += kb - 1
            ende = z[int(16.5 * 30) + 1]; tot = ende.sum(); sc = abs(X[0, 0] - (1.6 if self.nr in GROSS else 1.3)) + np.diff(X[:6, 0]).max() * .5
            if not (60 if self.nr in GROSS else 90 if duo else 130) < tot < 330: continue
            if duo:
                d = z[:, 0] - z[:, 1]; s = [int(v) for v in np.sign(d[:496]) if v]; w = [i for i in range(1, len(s)) if s[i] != s[i - 1]]; ab = abs(ende[0] - ende[1]) / tot
                if ende[0] == ende[1] or not .02 < ab < .16 or not w or max(X[X[:, 5] == k][0, 0] if (X[:, 5] == k).any() else 99 for k in (0, 1)) > 5: continue
                spaet = np.nonzero(np.sign(d[:496]) == -np.sign(ende[0] - ende[1]))[0]
                if not len(spaet) or spaet[-1] < 180: continue                              # der spätere Verlierer führt noch nach Sekunde 6
                sc += max(0, 11 - spaet[-1] / 30) * .3
            if best is None or sc < best[0]: best = (sc, om, gap, a0, out.reshape(fr, MB, 2), fam, E, z)
            if sc < 1.7: break
        if best is None: raise SystemExit("kein Ablauf")
        _, self.om, self.gap, self.a0, self.X, self.fam, self.E, self.z = best; self.end = 16.5; e = self.z[int(16.5 * 30) + 1]; self.num = int(e.sum()); self.zahl = [int(v) for v in e]; self.sieger = int(np.argmax(e)); self.hc = [G.hue(self.h0 + i * .137) for i in range(MB)]
        self.cnt = [0]                                                                    # von der Grundklasse nicht mehr gebraucht

    def frame(self, t):
        if self.a == "klassisch": return super().frame(t)
        duo = self.a == "duo"; f = self.bg.copy(); F = 16; g = np.zeros((H // 4, W // 4, 3), np.uint8); P = lambda x, y: (int((CX + x) * F), int((CY + y) * F)); Q = lambda x, y: (int((CX + x) / 4), int((CY + y) / 4)); won = t >= self.end
        X = self.X; fi = min(int(t * 30), int(self.end * 30), len(X) - 1); zi = min(int(t * 30), int(self.end * 30) + 1); z = self.z[zi]; col = getattr(self, "ring", (235, 240, 255)) if duo else G.hue(self.h0 + t * .05, .6); a = self.a0 + self.om * t; r = self.r
        gr = C.clamp((t - .8) / .4) if self.nr in GROSS else 1; gr = gr * gr * (3 - 2 * gr); big = []
        an = np.linspace(a + self.gap, a + math.tau, 240) if not won else np.linspace(0, math.tau, 240)
        for i in np.nonzero(X[fi, :, 0] < 1e8)[0]:
            q = X[fi, i]
            if abs(q[0]) > 620: continue
            if gr < 1 and i < 2: big.append((self.fam[i], q)); continue
            p0 = X[max(0, fi - 4), i]; c = self.fc[self.fam[i]] if duo else self.hc[i]
            if p0[0] < 1e8: cv2.line(g, Q(*p0), Q(*q), K.ints(v * .4 for v in c), 5, cv2.LINE_AA)
            cv2.circle(f, P(*q), r * F, c, -1, cv2.LINE_AA, 4)
            if duo: cv2.circle(f, P(*q), r * F, K.ints(v * .55 for v in c), 3, cv2.LINE_AA, 4)
            cv2.circle(f, P(q[0] - 4, q[1] - 5), 5 * F, Wt, -1, cv2.LINE_AA, 4)
        le = [e[0] for e in self.E if e[1] == 1 and e[0] <= t]; kick = math.exp(-(t - le[-1]) * 10) if le else 0
        pl = lambda q: np.stack([(CX + q * np.cos(an)) * F, (CY + q * np.sin(an)) * F], 1).round().astype(np.int32); cv2.polylines(g, [pl(RG) // 64], False, col, 7, cv2.LINE_AA); rr = RG + 5 * kick
        for t0, x0, y0, vx, vy, c, life, sz in self.parts:
            u = (t - t0) / life
            if 0 <= u < 1: d = t - t0; cv2.circle(f, P(x0 + vx * d, y0 + vy * d + 400 * d * d), int(sz * (1 - .6 * u) * F), c, -1, cv2.LINE_AA, 4)
        f = cv2.add(f, cv2.resize(cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), 2.4), .6, cv2.GaussianBlur(g, (0, 0), 11), 1 + .5 * kick, 0), (W, H)))
        cv2.polylines(f, [pl(rr)], False, K.ints(K.mix(col, (0, 0, 0), .35)), TH + 6, cv2.LINE_AA, 4); cv2.polylines(f, [pl(rr)], False, K.ints(K.mix(col, Wt, .5 * kick)), TH - 2, cv2.LINE_AA, 4); cv2.polylines(f, [pl(rr + 3)], False, K.ints(K.mix(col, Wt, .75)), 4, cv2.LINE_AA, 4)
        if not won:
            for e in (an[0], an[-1]): cv2.circle(f, P(rr * math.cos(e), rr * math.sin(e)), 16 * F, (255, 70, 80) if not duo else Y, -1, cv2.LINE_AA, 4)
        for k, q in big:
            x = CX + (-178 + 356 * k) * (1 - gr) + q[0] * gr; y = CY + q[1] * gr; b = 150 + (r - 150) * gr; b *= 1 + .04 * math.sin(t * 9) * (1 - gr); c = self.fc[k]; z4 = lambda v: int(v * F)
            cv2.circle(f, (z4(x), z4(y)), z4(b), c, -1, cv2.LINE_AA, 4); cv2.circle(f, (z4(x), z4(y)), z4(b), K.ints(v * .55 for v in c), 3 + int(5 * (1 - gr)), cv2.LINE_AA, 4); cv2.circle(f, (z4(x - b * .34), z4(y - b * .42)), z4(b * .2), Wt, -1, cv2.LINE_AA, 4)
            if gr < .5: K.put(f, self.paar[k][0], 82, Wt, y + 14, 8, 1 - 2 * gr, 1, x, 270)
        d = t - self.end; e = C.ease_out(min(1, max(0, d) / .35))
        if duo:
            for k, cx in ((0, 330), (1, 750)): K.put(f, str(int(z[k])), 150, self.fc[k], 1530, 9, 1, 1 + (.12 * kick if le and not won else 0), cx, 360)
            K.put(f, ":", 120, Wt, 1520, 7)
            if not won: K.put(f, "PICK A COLOR", 118, Wt, 210, 8); K.put(f, "MOST BALLS WINS", 100, Y, 335, 8)
            else: K.put(f, f"{self.paar[self.sieger][0]} WINS!", 170, self.fc[self.sieger], 270, 10, e, .7 + .3 * e)
            if d > .6: K.put(f, "Did you pick it?", 68, Wt, 1645, 6, C.clamp((d - .6) * 4))
        elif not won: K.put(f, "1 ESCAPES", 124, Wt, 210, 8); K.put(f, "3 COME BACK", 124, Y, 335, 8); n = int(z[0]); K.put(f, f"{n} BALL" + ("S" if n > 1 else ""), 150, Wt, 1530, 8, 1, 1 + .15 * kick)
        else:
            K.put(f, f"{self.num} BALLS!", 170, Y, 270, 9, e, .7 + .3 * e)
            if d > .5: K.put(f, "From just 1", 110, Wt, 1530, 8, C.clamp((d - .5) * 4))
            if d > 1: K.put(f, "Was your guess right?", 68, Wt, 1640, 6, C.clamp((d - 1) * 4))
        return f


T = {"klassisch": G.TM[13:] + ["Every Escape Makes Two More 🌀", "One Exit. Double The Balls. 😮", "Guess The Number Of Balls At The End 🎯", "It Was Just 1 Ball… 😅", "This Gap Doubles Everything 🔥", "Can You Guess The Final Count? 🔢", "Balls Out, Twice The Balls In 😂", "The Circle Is Getting Crowded 😬", "From 1 To How Many? 👀", "Watch 1 Ball Turn Into A Crowd 🌈",
                   "Escape Doubles It – Keep Counting 🔊", "How Crowded Will It Get? 🤔", "Every Way Out Leads Back In – Twice 🌀"] + G.TM[:13],
     "duo": ["{A} vs {B}: Which Color Multiplies More? 🎨", "Pick {A} Or {B} – Most Balls Wins 🏆", "{A} Or {B}? Every Escape Doubles It 😮", "{A} vs {B}: Who Fills The Circle? 🌀", "Choose {A} Or {B} Before The First Escape ⏱️", "{A} Against {B} – It's Closer Than You Think 👀", "1 {A} Ball vs 1 {B} Ball – Who Ends With More? 🤔", "{A} vs {B} Ball Battle: Pick Your Side 🔥",
             "Will {A} Or {B} Take Over? 🎯", "{A} vs {B}: Double Or Lose 😬"],
     "drei": ["1 Escapes, 3 Come Back 😱", "Every Escape Brings 3 New Balls 🌀", "Triple Trouble: How Many Balls At The End? 🤔", "It Triples Every Time One Gets Out 🔥", "1 Out, 3 In – Guess The Final Count 🎯", "3 For 1: This Gets Out Of Hand Fast 😂", "What If 3 Balls Come Back? 😮", "1 Ball, 1 Gap, 3 Times The Chaos 🌈", "Don't Let It Out – 3 Will Return 😬", "Guess The Balls When Every Escape Triples 🔢"]}
D = {"klassisch": "One ball, one gap – and every ball that escapes comes back as two. How many balls are there at the end? Guess in the comments 👇",
     "duo": "Two colors, one gap. Every ball that escapes comes back as two of the same color. Which color has more balls at the end? Pick one in the comments 👇",
     "drei": "One ball, one gap – and every ball that escapes comes back as three. How many balls are there at the end? Guess in the comments 👇"}


def make(ep, out, preview=None):
    K.merke(ep); n = ep["n"]; a = art(n)
    if preview is None: K.render(Video(n), out)
    p = T[a]; i = (n // 2 if a == "klassisch" else n if n >= 22 else n // 4) + ep.get("tshift", 0); t = p[i % len(p)]
    if a == "duo": A, B = (x[0].title() for x in paar(n)); t = t.format(A=A, B=B)
    return {"title": t + " #shorts", "description": D[a] + "\n\nComputer physics simulation made by The Bounce Lab.\n\n#shorts #satisfying #oddlysatisfying #physics #simulation #bouncelab", "tags": ["satisfying", "oddly satisfying", "physics simulation", "bouncing ball", "simulation"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(ablauf=v.a, ende=v.end, zahl=v.num, dauer=v.dur, farben=getattr(v, "zahl", None)))
