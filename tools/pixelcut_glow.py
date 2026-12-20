"""Pixel Cut – neuer Stil (Probe 19.12.2026): echte Klinge schneidet das Bild, hinter der Klinge liegt die feinere Stufe; kantenglatte Motive, Umgebungslicht, Wellen-Finale."""
import functools, math, random
import cv2, numpy as np
from PIL import Image, ImageDraw
import glowkit as K, pixelcut as PX
from glowkit import W, H, FPS, C
S = 960; X0, Y0 = (W - S) // 2, 440; NC = 14; DT = [.62] * 4 + [1.08] * 6 + [.62] * 4; T0 = .06; CUT = .46; Q = 4  # 20.12. Nutzer: Hook sofort, kein Vorspiel
TS = [T0 + sum(DT[:i]) for i in range(NC + 1)]; TR = TS[-1] + .15; DUR = TR + 1.5  # 20.12. Nutzer: harter Schnitt max ~1.3 s nach dem Ergebnis (Retention-Analyse)
NAME = {"saturn": "SATURN", "cat_beach": "A COOL CAT", "dog_party": "A PARTY DOG", "ice_cream": "ICE CREAM", "alarm_clock": "AN ALARM CLOCK", "owl": "AN OWL", "octopus": "AN OCTOPUS", "umbrella": "AN UMBRELLA", "pizza": "PIZZA", "coffee": "COFFEE", "balloon": "A HOT AIR BALLOON", "frog": "A FROG KING", "watermelon": "WATERMELON"}


class Smooth:
    """Zeichnet die 512er-Motive in 4-facher Groesse -> glatte Kanten"""
    def __init__(self, d): self.d = d
    def __getattr__(self, name):
        fn = getattr(self.d, name)
        def sc(v): return [sc(x) for x in v] if isinstance(v, (list, tuple)) and v and isinstance(v[0], (list, tuple)) else [x * Q for x in v]
        def call(xy, *a, **k):
            if name == "rounded_rectangle":
                if a: a = (a[0] * Q,) + a[1:]
                if "radius" in k: k["radius"] *= Q
            if name == "line": k["width"] = max(1, int(k.get("width", 1) * Q))
            elif "width" in k: k["width"] = int(k["width"] * Q)
            return fn([tuple(p) for p in sc(xy)] if isinstance(xy[0], (list, tuple)) else sc(xy), *a, **k)
        return call


class Video:
    def __init__(self, n):
        self.n = n; self.dur = round(DUR * FPS) / FPS; self.name, fn, j = PX.SCENES[n % len(PX.SCENES)]; self.joke = j[(n // len(PX.SCENES)) % len(j)]; im = Image.new("RGB", (512 * Q, 512 * Q)); fn(Smooth(ImageDraw.Draw(im)), random.Random(n)); a = cv2.resize(np.asarray(im), (S, S), interpolation=cv2.INTER_AREA)
        yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S; li = 1.06 - .22 * np.clip(np.hypot(xx - .38, yy - .32) - .35, 0, 1); self.art = np.clip(a * li[..., None], 0, 255).astype(np.uint8); rg = random.Random(4000 + n); first = rg.choice("vh"); self.ax = [first if i % 2 == 0 else ("h" if first == "v" else "v") for i in range(NC)]; self.lv = [(1, 1)]
        for x in self.ax: nx, ny = self.lv[-1]; self.lv.append((nx * 2, ny) if x == "v" else (nx, ny * 2))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); self.vig = np.clip(1.15 - np.hypot((xx - W / 2) / 900, (yy - 900) / 1250), .12, 1)[..., None]; self.blade = {"v": self.knife()}; self.blade["h"] = self.blade["v"][::-1].transpose(1, 0, 2).copy(); self.parts = []
        for i in range(NC):
            for k in range(46): p = rg.random(); q = rg.uniform(-1, 1); t = TS[i] + CUT * p; e = self.ez(p); along = rg.random(); cx, cy = (X0 + e * S, Y0 + along * S) if self.ax[i] == "v" else (X0 + along * S, Y0 + e * S); self.parts.append((t, cx, cy, 260 * q, rg.uniform(-420, 60), None, rg.uniform(.2, .45), 4))
        self.cl = [tuple(int(v) for v in self.art[rg.randrange(S), rg.randrange(S)]) for _ in range(8)] + [(255, 255, 255), (255, 220, 90)]
        for k in range(150): q = rg.uniform(0, math.tau); sp = rg.uniform(300, 1250); self.parts.append((TR + .45, W / 2, Y0 + S / 2, sp * math.cos(q), sp * math.sin(q) - 350, self.cl[k % 10], rg.uniform(.9, 1.8), 11))
        self.mask = np.zeros((S, S), np.uint8); r = 36; cv2.rectangle(self.mask, (r, 0), (S - r, S), 255, -1); cv2.rectangle(self.mask, (0, r), (S, S - r), 255, -1)
        for x in (r, S - r - 1):
            for y in (r, S - r - 1): cv2.circle(self.mask, (x, y), r, 255, -1, cv2.LINE_AA)
        self.mask = cv2.merge([self.mask] * 3)

    ez = staticmethod(lambda p: C.ease_io(max(0, min(1, p))))

    def knife(self):
        """Kochmesser, senkrecht, Schneide nach links (RGBA)"""
        h, w, q = 1330, 150, 2; im = np.zeros((h * q, w * q, 4), np.float32); yy, xx = np.mgrid[0:h * q, 0:w * q].astype(np.float32) / q; L = S + 60
        edge = 10 + 72 * np.clip(1 - yy / 170, 0, 1) ** 2.2; bl = (yy < L) & (yy > 2) & (xx > edge) & (xx < 92); u = (xx - edge) / np.maximum(1, 92 - edge); st = 168 + 40 * np.sin(yy / 210 + 1.2) + 34 * u + 46 * np.exp(-((yy / L - .33 - .12 * u) / .05) ** 2) + 30 * np.exp(-((yy / L - .72 - .12 * u) / .03) ** 2); st = np.where(xx - edge < 13, 248, st); st = np.where(np.abs(xx - edge - 14) < 1.2, 130, st); st = np.where(xx > 88, 120, st)
        im[bl] = np.dstack([st * .97, st * .99, np.minimum(255, st * 1.04), np.full_like(st, 255)])[bl]; bo = (yy >= L) & (yy < L + 34) & (xx > 24) & (xx < 98); g = 120 + 110 * np.exp(-((xx - 52) / 12) ** 2); im[bo] = np.dstack([g, g, g * 1.05, np.full_like(g, 255)])[bo]
        c, ry = 60, h - 40; hw = 33 + 5 * np.sin((yy - L) / 62); ha = (yy >= L + 34) & (np.abs(xx - c) < hw) & ((yy < ry) | (np.hypot(xx - c, yy - ry) < hw)); sh = .5 + .75 * np.exp(-((xx - 46) / 15) ** 2) + .06 * np.sin(xx * 1.3 + np.sin(yy / 24) * 2); im[ha] = np.dstack([118 * sh, 62 * sh, 34 * sh, np.full_like(sh, 255)])[ha]
        for k in (90, 165, 240): cv2.circle(im, (c * q, int((L + k) * q)), 8 * q, (235, 225, 190, 255), -1, cv2.LINE_AA)
        im = np.clip(im, 0, 255); im[..., :3] *= im[..., 3:] / 255; im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); al = np.maximum(im[..., 3:], 1) / 255; return np.dstack([np.clip(im[..., :3] / al, 0, 255), im[..., 3]]).astype(np.uint8)

    @functools.lru_cache(None)
    def level(self, k):
        nx, ny = self.lv[k]; sm = np.asarray(Image.fromarray(self.art).resize((nx, ny), Image.BOX)); big = cv2.resize(sm, (S, S), interpolation=cv2.INTER_NEAREST).astype(np.float32); tw, th = S / nx, S / ny; xx, yy = np.meshgrid((np.arange(S) + .5) % tw, (np.arange(S) + .5) % th); dx, dy = np.minimum(xx, tw - xx), np.minimum(yy, th - yy); m = min(tw, th); amp = np.clip((m - 5) / 40, 0, 1) * .75 + .25 * np.clip((m - 3) / 10, 0, 1); bw = max(1.5, min(16, m * .10)); r = min(22, m * .18)
        d = np.where((dx < r) & (dy < r), r - np.hypot(r - dx, r - dy), np.minimum(dx, dy)); bev = np.clip(1 - d / bw, 0, 1); light = np.where(dy <= dx, np.where(yy < th / 2, 1, -1), np.where(xx < tw / 2, .6, -.6)); s = 1 + amp * (.42 * bev * light + .10 * (1 - yy / th * 2)); gap = np.clip((d - .3 * amp) / 1.2, 0, 1) if m > 6 else np.ones_like(d); o = big * s[..., None]
        if m > 24: gl = np.exp(-(((xx / tw - .5) / .40) ** 4 + ((yy / th - .17) / .075) ** 2)); o += (255 - o) * (.38 * amp * gl)[..., None]
        o *= (1 - amp * .72 * (1 - gap))[..., None]; return np.clip(o, 0, 255).astype(np.uint8)

    @functools.lru_cache(None)
    def amb(self, k):
        nx, ny = self.lv[k]; s = cv2.resize(np.asarray(Image.fromarray(self.art).resize((nx, ny), Image.BOX)), (27, 27), interpolation=cv2.INTER_AREA if nx > 27 else cv2.INTER_NEAREST); s = cv2.GaussianBlur(cv2.copyMakeBorder(s, 11, 10, 2, 2, cv2.BORDER_REPLICATE), (0, 0), 4); b = cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32); g = b.mean(2, keepdims=True); b = np.clip(g + (b - g) * 1.7, 0, 255); th = np.array([(96, 40, 190), (20, 90, 200), (190, 30, 110), (0, 130, 130)][self.n % 4], np.float32); return np.clip((b * .24 + th * .50) * self.vig + (4, 3, 12), 0, 255).astype(np.uint8)

    def frame(self, t):
        Wt = (255, 255, 255); Y = (255, 222, 80); i = max([j for j in range(NC) if t >= TS[j]], default=-1); p = (t - TS[i]) / CUT if i >= 0 else 2; cutting = i >= 0 and p < 1 and t < TR; k = i + 1; e = self.ez(p) if cutting else 1
        if cutting and t < TR:
            im = self.level(k - 1).copy(); N = self.level(k); z = int(e * S); f = cv2.addWeighted(self.amb(k - 1), 1 - e, self.amb(k), e, 0)
            if self.ax[i] == "v": im[:, :z] = N[:, :z]
            else: im[:z] = N[:z]
            w = int(90 * min(1, (1 - p) * 3)); a = max(0, z - w)                           # frisch geschnittener Streifen glueht
            if z > a: st = im[:, a:z] if self.ax[i] == "v" else im[a:z]; gr = np.linspace(0, .55, z - a, dtype=np.float32); gr = gr[None, :, None] if self.ax[i] == "v" else gr[:, None, None]; st[:] = (st + (255 - st) * gr).astype(np.uint8)
        else: im = self.level(min(k, NC)); f = self.amb(min(k, NC)).copy()
        if t >= TR:                                                                         # Finale: Welle macht das Bild glatt
            q = (t - TR) / .75; im = im.copy()
            if q < 1.3:
                yy, xx = np.ogrid[0:S, 0:S]; d = np.sqrt((xx - S / 2) ** 2 + (yy - S / 2) ** 2).astype(np.float32) / (S * .71); m = np.clip((q * 1.15 - d) * 9, 0, 1)[..., None]; gl = np.exp(-((q * 1.15 - d) * 9) ** 2)[..., None]; im = np.clip(im * (1 - m) + self.art * m + 150 * gl, 0, 255).astype(np.uint8)
            else:
                im = self.art.copy(); sh = (t - TR - 1.1) / .8
                if 0 < sh < 1: yy, xx = np.ogrid[0:S, 0:S]; g = np.exp(-(((xx + yy * .5) / S - 1.7 * sh) / .07) ** 2)[..., None] * .5; im = (im + (255 - im) * g).astype(np.uint8)
            f = cv2.addWeighted(f, 1 + .5 * min(1, max(0, q)), f, 0, 0)
        kick = sum(math.exp(-(t - (a + CUT)) * 13) for a in TS[:-1] if 0 <= t - (a + CUT) < .35); z = 1 + .012 * kick + (.035 * math.sin(math.pi * min(1, (t - TR) / .5)) if t >= TR else 0)
        o = f[Y0:Y0 + S, X0:X0 + S]; o[:] = cv2.add(cv2.multiply(o, 255 - self.mask, scale=1 / 255), cv2.multiply(im, self.mask, scale=1 / 255))
        if z > 1.001: f = cv2.warpAffine(f, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 920 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        for t0, x, y, vx, vy, c, life, sz in self.parts:
            u = (t - t0) / life
            if 0 <= u < 1: d = t - t0; cv2.circle(f, (int((x + vx * d) * 16), int((y + vy * d + 800 * d * d) * 16)), int(sz * (1 - .6 * u) * 16), c or (255, 250, 225), -1, cv2.LINE_AA, 4)
        if cutting:
            kn = self.blade[self.ax[i]]; a = min(1, p * 8, (1 - p) * 8); g = np.zeros((H // 4, W // 4, 3), np.uint8)
            if self.ax[i] == "v": x = X0 + e * S; cv2.line(g, (int(x / 4), Y0 // 4), (int(x / 4), (Y0 + S) // 4), (200, 215, 255), 4)
            else: y = Y0 + e * S; cv2.line(g, (X0 // 4, int(y / 4)), ((X0 + S) // 4, int(y / 4)), (200, 215, 255), 4)
            f = cv2.add(f, cv2.resize(cv2.GaussianBlur(g, (0, 0), 6), (W, H)))
            if self.ax[i] == "v": K.blit(f, self.dark(kn), x + 88, Y0 - 34 + kn.shape[0] / 2, .45 * a); K.blit(f, kn, x + 65, Y0 - 50 + kn.shape[0] / 2, a)
            else: K.blit(f, self.dark(kn), X0 + S + 50 - kn.shape[1] / 2 + 270 - 270, y + 90, .0); K.blit(f, kn, X0 - 290 + kn.shape[1] / 2, y + 65, a)
        if t < TR:
            if 6 <= k <= 9: K.put(f, "GUESS NOW!", 150, Y, 215, 9, 1, 1 + .03 * math.sin(t * 11))
            else: K.put(f, "WHAT IS IT?", 150, Wt, 215, 9)
            K.put(f, f"Hint: {PX.CATEGORY[self.name]}", 74, Y if not 6 <= k <= 9 else Wt, 352, 6); x0, w = X0 + 8, (S - 16) / NC
            for j in range(NC): cv2.line(f, (int(x0 + j * w + 9), 1452), (int(x0 + (j + 1) * w - 9), 1452), Y if j < k else (70, 70, 92), 18, cv2.LINE_AA)
            K.put(f, f"CUT {k} OF {NC}" if k else f"{NC} CUTS", 78, Wt, 1520, 6, 1, 1 + .06 * kick)
        else:
            q = C.ease_out((t - TR - .3) / .35); nm = NAME.get(self.name, "A " + self.name.replace("_", " ").upper()); K.put(f, nm + "!", 150, (110, 255, 160), 250, 9, q, .7 + .3 * q, maxw=980); K.put(f, "Which cut did you know it?", 70, Wt, 1472, 6, C.clamp((t - TR - .9) * 4))
        return f

    @functools.lru_cache(None)
    def _d(self, i): o = cv2.GaussianBlur(self.blade[i], (0, 0), 9); o[..., :3] = 0; return o
    def dark(self, kn): return self._d("v" if kn is self.blade["v"] else "h")

    def audio(self, path):
        G = K.Sound(self.dur, self.n); G.groove(0, TR, 116, .7)
        for i in range(NC):
            m = int(CUT * G.sr); q = np.arange(m) / m; nz = np.diff(G.rg.normal(size=m), prepend=0); G.add(TS[i], nz * np.sin(math.pi * q) ** 1.5 * .075); t = TS[i] + CUT * .92; G.thump(t, .5, 70); G.hat(t, .07, .05); G.bell(t, K.note(i), .6, .2); G.bell(TS[i] + .05, 2350, .35, .035)
        G.thump(TR + .1, .6); G.fanfare(TR + .25); G.save(path)


def make(ep, out, preview=None):
    if preview is None: K.render(Video(ep["n"]), out)
    m = PX.make(ep, "/tmp/_meta_only", preview=[]); return m


if __name__ == "__main__": K.cli(Video, lambda v: dict(dauer=v.dur, motiv=v.name))
