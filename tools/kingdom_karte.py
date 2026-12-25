"""Pick A Kingdom – echte Karte (25.12.2026, Ziel 60 %, Ja des Nutzers): jedes Gebiet startet fuer sich, Nachbarn uebernehmen Nachbarn, bis eine Farbe oder Flagge alles hat.
n gerade = Südamerika mit Flaggen (12 Länder), n ungerade = USA mit 48 Staaten. Reiner Zufall, gesucht wird nur ein Startwert mit spätem Wechsel an der Spitze. Keine Politik, keine Kriegswörter.
Karten: Natural Earth / US Census (us-atlas, world-atlas), Flaggen: flag-icons (MIT)."""
import colorsys, functools, json, math, os, random
import cv2, numpy as np
import glowkit as K
from glowkit import W, H, FPS, C
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/karten/"); Wt = (255, 255, 255); Y = (255, 225, 80); END = 15.5; WI = .30
EMO = dict(zip("BRAZIL ARGENTINA CHILE PERU COLOMBIA VENEZUELA ECUADOR BOLIVIA PARAGUAY URUGUAY GUYANA SURINAME".split(), "BR AR CL PE CO VE EC BO PY UY GY SR".split()))
PAL = [((14, 60, 112), (4, 12, 34)), ((60, 26, 110), (12, 6, 32)), ((8, 84, 92), (2, 18, 26)), ((92, 30, 50), (22, 6, 14))]


@functools.lru_cache(2)
def karte(k):
    d = json.load(open(A + k + ".json")); L = cv2.imread(A + k + ".png", 0); N = d["namen"]; nb = {i: set() for i in range(len(N))}
    for a, b in d["nachbarn"]: nb[a].add(b); nb[b].add(a)
    return N, L, nb


class Video:
    def __init__(self, n, ep=None):
        self.n = n; self.us = n % 2 == 1; self.k = "usa" if self.us else "sued"; self.N, L, nb = karte(self.k); m = len(self.N); rg = random.Random(3100 + n); top, bot = PAL[K.farbe(n // 2, len(PAL))]; self.bg = K.background(top, bot, .5)
        self.x0, self.y0 = ((W - L.shape[1]) // 2, 420) if self.us else (225, 385); self.sc = 1.0
        if not self.us: L = cv2.resize(L, None, fx=.90, fy=.90, interpolation=cv2.INTER_NEAREST)
        self.L = L; self.h, self.w = L.shape; self.land = L > 0; best = None
        for s in range(4000):
            r = random.Random(n * 5003 + s); own = list(range(m)); log = []; st = [own[:]]
            while len(set(own)) > 1 and len(log) < (150 if self.us else 34):
                sz = np.bincount(own, minlength=m); at = [(i, j) for i in range(m) for j in nb[i] if own[i] != own[j]]
                i, j = r.choices(at, [(sz[own[a]] ** (.55 if self.us else .35)) for a, b in at])[0]; own[j] = own[i]; log.append((i, j)); st.append(own[:])
            if len(set(own)) > 1: continue
            z = np.array([np.bincount(o, minlength=m) for o in st]); w = own[0]; ne = len(log); lead = z.argmax(1); fremd = [q for q in range(ne // 4, ne) if z[q, w] < z[q].max()]; letzt = fremd[-1] / ne if fremd else 0; wechsel = int((np.diff(lead[ne // 5:]) != 0).sum())
            if not (75 <= ne <= 140 if self.us else 17 <= ne <= 30): continue
            sc = abs(letzt - .68) * 4 + max(0, 4 - wechsel) * .4
            if best is None or sc < best[0]: best = (sc, log, st, z, w)
            if sc < .35: break
        _, self.log, self.st, self.z, self.win = best; ne = len(self.log); g = np.array([(1 - .72 * (q / ne)) for q in range(ne)]) if self.us else np.array([1 - .45 * q / ne for q in range(ne)]); g[-3:] *= 1.5; self.ts = .45 + np.concatenate([[0], np.cumsum(g)[:-1]]) / g.sum() * (END - .75); self.dur = round((END + 1.5) * FPS) / FPS
        if self.us:
            h = list(range(m)); random.Random(5).shuffle(h); self.col = [tuple(int(v * 255) for v in colorsys.hsv_to_rgb(h[i] / m, .62 + .3 * (i % 2), .80 + .2 * (i % 3) / 2)) for i in range(m)]
        else: self.fl = [cv2.cvtColor(cv2.imread(A + f"flagge_{x}.png"), cv2.COLOR_BGR2RGB) for x in self.N]
        e = cv2.dilate(L, np.ones((3, 3), np.uint8)) != cv2.erode(L, np.ones((3, 3), np.uint8)); self.fein = cv2.GaussianBlur((e & self.land).astype(np.float32), (0, 0), .8); self.dist = {}; self.mid = []
        for i in range(m): d = cv2.distanceTransform((L == i + 1).astype(np.uint8), cv2.DIST_L2, 5); y, x = np.unravel_index(d.argmax(), d.shape); self.mid.append((x, y, d.max()))
        q = np.zeros((H, W), np.float32); q[self.y0:self.y0 + self.h, self.x0:self.x0 + self.w] = self.land; q = cv2.GaussianBlur(q, (0, 0), 16)[..., None]; self.bg = np.clip(self.bg * (1 - .5 * np.roll(q, 12, 0)) + np.array(top, np.float32) * .9 * q * 0, 0, 255).astype(np.uint8)
        self.parts = [(END + rg.uniform(0, .3), rg.uniform(0, math.tau), rg.uniform(200, 1000), [Wt, Y, (120, 220, 255)][j % 3], rg.uniform(.7, 1.3)) for j in range(150)]

    def mini(self, i, s=96):
        if self.us: im = np.zeros((s * 2 // 3, s, 3), np.uint8); im[:] = self.col[i]
        else: im = cv2.resize(self.fl[i], (s, s * 2 // 3), interpolation=cv2.INTER_AREA)
        a = np.zeros(im.shape[:2], np.uint8); cv2.rectangle(a, (2, 2), (s - 3, im.shape[0] - 3), 255, -1); im = im.copy(); cv2.rectangle(im, (1, 1), (s - 2, im.shape[0] - 2), Wt, 3); return np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])

    @functools.lru_cache(4)
    def bild(self, q):
        """Karte nach q Uebernahmen; jede Flagge ist ueber das ganze Gebiet gespannt"""
        own = self.st[q]; o = np.zeros((self.h, self.w, 3), np.uint8); lut = np.array([255] + own, np.uint8)[self.L]; self.lutc = lut
        if self.us: o = np.array(self.col + [(0, 0, 0)] * (256 - len(self.col)), np.uint8)[lut]
        else:
            for i in set(own):
                m = (lut == i).astype(np.uint8); x, y, w, h = cv2.boundingRect(m); f = self.fl[i]; s = max(w / f.shape[1], h / f.shape[0]); g = cv2.resize(f, (int(f.shape[1] * s) + 1, int(f.shape[0] * s) + 1), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR); a, b = (g.shape[1] - w) // 2, (g.shape[0] - h) // 2; cv2.copyTo(g[b:b + h, a:a + w], m[y:y + h, x:x + w], o[y:y + h, x:x + w])
        k = np.ones((3, 3), np.uint8); gr = (cv2.dilate(lut, k) != cv2.erode(lut, k)).astype(np.uint8); gr = cv2.GaussianBlur(cv2.dilate(gr, k).astype(np.float32), (0, 0), .9)[..., None]; o = o * (1 - .28 * self.fein[..., None]); o = o * (1 - gr) + 250 * gr * (self.land[..., None]) + 0; return np.clip(o, 0, 255).astype(np.uint8)

    def frame(self, t):
        q = int(np.searchsorted(self.ts, t + 1e-6)); ne = len(self.log); im = self.bild(q); won = t >= END; al = self.land.astype(np.uint8)
        if q:
            u = (t - self.ts[q - 1]) / min(WI, (self.ts[q] - self.ts[q - 1]) * .9 if q < ne else WI); i, j = self.log[q - 1]
            if u < 1:                                                                    # Uebernahme laeuft vom Angreifer ins neue Gebiet
                alt = self.bild(q - 1); m = (self.L == j + 1); x, y, w, h = cv2.boundingRect(m.astype(np.uint8)); yy, xx = np.mgrid[y:y + h, x:x + w]; d = np.hypot(xx - self.mid[i][0], yy - self.mid[i][1]); dm = d[m[y:y + h, x:x + w]]; lim = dm.min() + (dm.max() - dm.min()) * C.ease_io(max(0, u)); im = im.copy() if True else im; r = im[y:y + h, x:x + w]; mm = m[y:y + h, x:x + w] & (d > lim); r[mm] = alt[y:y + h, x:x + w][mm]
                g = m[y:y + h, x:x + w] & (np.abs(d - lim) < 9); r[g] = 255
        f = self.bg.copy(); R = f[self.y0:self.y0 + self.h, self.x0:self.x0 + self.w]; cv2.copyTo(im, al, R); z = self.z[q]; o = np.argsort(-z, kind="stable")
        if self.us and not won:                                                          # Namen der grossen Reiche auf der Karte
            for i in o[:5]:
                if z[i] < 3: break
                ow = np.array(self.st[q]); js = np.nonzero(ow == i)[0]; b = max(js, key=lambda j: self.mid[j][2]); K.put(f, self.N[i], 40, Wt, self.y0 + self.mid[b][1], 4, 1, 1, self.x0 + min(self.w - 120, max(120, self.mid[b][0])), 230)
        if q and not self.us and not won:
            i, j = self.log[q - 1]; d = t - self.ts[q - 1]
            if d < .5: x, y, _ = self.mid[j]; K.put(f, "+1", 74, Y, self.y0 + y - 60 * d, 6, 1 - d / .5, 1, self.x0 + x)
        n = len(self.N); by = 1120 if self.us else 1010; bx = 540 if self.us else 215
        if not won:
            K.put(f, "PICK A STATE!" if self.us else "PICK A COUNTRY!", 126, Wt, 190, 8, 1, 1 + .02 * math.sin(t * 8)); K.put(f, "WHO TAKES THE WHOLE MAP?", 78, Y, 306, 7)
            for r in range(4 if self.us else 4):                                         # Rangliste
                i = int(o[r])
                if not z[i]: break
                if self.us: y = by + r * 104; K.panel(f, 190, y - 46, 890, y + 46, 26, .42); K.blit(f, self.mini(i, 90), 255, y); K.put(f, self.N[i], 58, Y if r == 0 and z[i] > 1 else Wt, y, 5, 1, 1, 540, 420); K.put(f, str(int(z[i])), 72, Y if r == 0 and z[i] > 1 else Wt, y, 6, 1, 1, 825)
                else: y = by + r * 112; K.panel(f, 40, y - 50, 330, y + 50, 26, .5); K.blit(f, self.mini(i, 128), 118, y); K.put(f, str(int(z[i])), 82, Y if r == 0 and z[i] > 1 else Wt, y, 6, 1, 1, 255)
        else:
            d = t - END; e = C.ease_out(min(1, d / .3)); w = self.win
            for t0, a, sp, c, life in self.parts:
                u = (t - t0) / life
                if 0 <= u < 1: v = t - t0; cv2.circle(f, (int((540 + sp * math.cos(a) * v) * 16), int((850 + sp * math.sin(a) * v - 200 * v + 400 * v * v) * 16)), int(9 * (1 - .6 * u) * 16), c, -1, cv2.LINE_AA, 4)
            K.put(f, self.N[w], 150, Wt, 195, 9, e, .7 + .3 * e, maxw=980); K.put(f, f"TOOK ALL {n}!", 110, Y, 318, 8, e); K.put(f, "Which one did you pick?", 84, Wt, 1190 if self.us else 1490, 7, C.clamp((d - .4) * 5))
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n); S.groove(0, END, 128, .85); la = -1
        for q, t in enumerate(self.ts):
            if t - la < .055: continue
            la = t; z = int(self.z[q + 1].max()); S.bell(t + .05, K.note(min(19, 3 + z * 14 // len(self.N) + q % 3)), .3, .15, (self.mid[self.log[q][1]][0] / self.w - .5)); S.thump(t, .16, 90)
        S.thump(END, .6); S.fanfare(END); S.save(path)


T = {True: ["48 States, 1 Map – Who Takes It All? 🇺🇸", "Will Your State Take The Whole Map? 🇺🇸", "Pick A State Before It Disappears 🗺️", "Which State Ends Up With All 48? 🏆", "Your State vs The Other 47 🇺🇸", "The Map Keeps Changing – Pick A State 🔄", "Did Your State Survive? 👀", "1 State Takes Over The Entire Map 😮", "Small States Can Win This Too 🗺️", "Pick A State. Random Decides The Rest 🎲"],
     False: ["12 Flags, 1 Map – Who Takes It All? 🗺️", "Which Flag Fills South America? 🌎", "Pick A Flag Before It Disappears 👀", "South America: 12 Flags, Only 1 Left 🏆", "Watch 1 Flag Cover The Whole Map 😮", "Your Flag vs 11 Others 🌎", "The Smallest Flag Can Still Win 🎲", "Pick 1 Of 12 Flags – Who Fills The Map? 🗺️", "Every Neighbor Can Flip – Pick A Flag 🔄", "Did Your Flag Make It To The End? 👀"]}


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None; n = ep["n"]; us = n % 2 == 1
    if preview is None: K.render(Video(n, ep), out)
    a = "48 states, one map. Every state can take over a neighbor, chosen at random, until one of them has the whole map. Which state did you pick? 👇" if us else "12 flags, one map. Every flag can take over a neighbor, chosen at random, until one of them fills the whole map. Which flag did you pick? 👇"
    return {"title": T[us][(n // 2 + ep.get("tshift", 0)) % 10] + " #shorts", "description": a + "\n\nRandom computer simulation just for fun – no political meaning.\n\n#shorts #map #simulation " + ("#usa #states" if us else "#southamerica #flags"), "tags": ["map simulation", "map battle", "simulation", "states" if us else "flags"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(sieger=v.N[v.win], schritte=len(v.log), dauer=v.dur))
