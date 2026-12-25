"""Pixel Cut – Probe «126 Schnitte» (25.12.2026, Idee nach Nischen-Vergleich): jeder Schnitt teilt genau eine Spalte oder Zeile, das Messer wird immer schneller,
Zähler für Schnitte und Pixel, Schnitt schon im ersten Bild. Motive, Messer und Finale aus pixelcut_glow."""
import functools, math, random
import cv2, numpy as np
import glowkit as K, pixelcut as PX, pixelcut_glow as G
from glowkit import W, H, FPS, C
S, X0, Y0 = G.S, G.X0, G.Y0; LV = 6; NC = 2 * (2 ** LV - 1); T_CUT = 12.6; Dmin = .042


def zeiten():
    """Dauer pro Schnitt: beginnt bei .8 s, faellt geometrisch bis Dmin; Summe = T_CUT"""
    lo, hi = .8, .9999
    for _ in range(60):
        q = (lo + hi) / 2; s = sum(max(Dmin, .8 * q ** i) for i in range(NC))
        if s < T_CUT: lo = q
        else: hi = q
    d = [max(Dmin, .8 * lo ** i) for i in range(NC)]; t = [0.0]
    for x in d[:-1]: t.append(t[-1] + x)
    return t, d


TS, DT = zeiten(); TR = TS[-1] + DT[-1] + .12; DUR = TR + 1.6


class Video(G.Video):
    def __init__(self, n):
        super().__init__(n); self.dur = round(DUR * FPS) / FPS; rg = random.Random(9000 + n); self.cuts = []; xs, ys = [0, S], [0, S]; self.grid = [((0, S), (0, S))]
        first = rg.choice("vh")
        for l in range(LV):
            for ax in (first, "h" if first == "v" else "v"):
                e = xs if ax == "v" else ys
                for m in [(a + b) // 2 for a, b in zip(e[:-1], e[1:])]:
                    e.append(m); e.sort(); self.cuts.append((ax, m)); self.grid.append((tuple(xs), tuple(ys)))
        assert len(self.cuts) == NC and (len(xs) - 1) * (len(ys) - 1) == 4 ** LV
        self.parts = [p for p in self.parts if p[7] == 11]; self.parts = [(TR + .45,) + p[1:] for p in self.parts]                     # nur das Konfetti vom Finale
        for i, (ax, m) in enumerate(self.cuts):
            for _ in range(max(2, int(26 * DT[i]))): a = rg.random() * S; cx, cy = (X0 + m, Y0 + a) if ax == "v" else (X0 + a, Y0 + m); self.parts.append((TS[i], cx, cy, rg.uniform(-260, 260), rg.uniform(-380, 60), None, rg.uniform(.2, .4), 4))
        self.par_t = np.array([p[0] for p in self.parts])

    @functools.lru_cache(12)
    def bild(self, k):
        xs, ys = (np.array(v) for v in self.grid[k]); a = self.art.astype(np.float64); w, h = np.diff(xs), np.diff(ys)
        sm = np.add.reduceat(np.add.reduceat(a, ys[:-1], 0), xs[:-1], 1) / (h[:, None] * w[None, :])[..., None]
        ix, iy = np.repeat(np.arange(len(w)), w), np.repeat(np.arange(len(h)), h); big = sm[iy][:, ix].astype(np.float32); p = np.arange(S) + .5
        tw = w[ix][None, :].astype(np.float32); th = h[iy][:, None].astype(np.float32); xx = (p - xs[ix])[None, :].astype(np.float32); yy = (p - ys[iy])[:, None].astype(np.float32)
        dx, dy = np.minimum(xx, tw - xx), np.minimum(yy, th - yy); m = np.minimum(tw, th); amp = np.clip((m - 5) / 40, 0, 1) * .75 + .25 * np.clip((m - 3) / 10, 0, 1); bw = np.clip(m * .10, 1.5, 16); r = np.minimum(22, m * .18)
        d = np.where((dx < r) & (dy < r), r - np.hypot(r - dx, r - dy), np.minimum(dx, dy)); bev = np.clip(1 - d / bw, 0, 1); light = np.where(dy <= dx, np.where(yy < th / 2, 1, -1), np.where(xx < tw / 2, .6, -.6))
        s = 1 + amp * (.42 * bev * light + .10 * (1 - yy / th * 2)); gap = np.where(m > 6, np.clip((d - .3 * amp) / 1.2, 0, 1), 1); o = big * s[..., None]
        gl = np.where(m > 24, np.exp(-(((xx / tw - .5) / .40) ** 4 + ((yy / th - .17) / .075) ** 2)), 0); o += (255 - o) * (.38 * amp * gl)[..., None]
        return np.clip(o * (1 - amp * .72 * (1 - gap))[..., None], 0, 255).astype(np.uint8)

    @functools.lru_cache(12)
    def licht(self, k):
        s = cv2.resize(cv2.resize(self.bild(k), (108, 108), interpolation=cv2.INTER_AREA), (27, 27), interpolation=cv2.INTER_AREA); s = cv2.GaussianBlur(cv2.copyMakeBorder(s, 11, 10, 2, 2, cv2.BORDER_REPLICATE), (0, 0), 4); b = cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32); g = b.mean(2, keepdims=True); b = np.clip(g + (b - g) * 1.7, 0, 255)
        th = np.array([(96, 40, 190), (20, 90, 200), (190, 30, 110), (0, 130, 130)][self.n % 4], np.float32); return np.clip((b * .24 + th * .50) * self.vig + (4, 3, 12), 0, 255).astype(np.uint8)

    def frame(self, t):
        Wt = (255, 255, 255); Y = (255, 222, 80); i = max(j for j in range(NC) if t >= TS[j] - 1e-6) if t < TR else NC - 1; u = t - TS[i]; k = i + 1; im = self.bild(k).copy(); f = self.licht(k).copy(); fin = t >= TR; q = 0
        if fin:
            q = (t - TR) / .75
            if q < 1.3: yy, xx = np.ogrid[0:S, 0:S]; d = np.sqrt((xx - S / 2) ** 2 + (yy - S / 2) ** 2).astype(np.float32) / (S * .71); m = np.clip((q * 1.15 - d) * 9, 0, 1)[..., None]; gl = np.exp(-((q * 1.15 - d) * 9) ** 2)[..., None]; im = np.clip(im * (1 - m) + self.art * m + 150 * gl, 0, 255).astype(np.uint8)
            else: im = self.art.copy()
            f = cv2.addWeighted(f, 1 + .5 * min(1, max(0, q)), f, 0, 0)
        else:                                                                                   # frische Schnitte leuchten kurz nach
            for j in range(i, max(-1, i - 14), -1):
                a = 1 - (t - TS[j]) / .16
                if a <= 0: break
                ax, m = self.cuts[j]; w = 5 if DT[j] > .12 else 3; st = im[:, max(0, m - w):m + w] if ax == "v" else im[max(0, m - w):m + w]; st[:] = (st + (255 - st.astype(np.float32)) * .8 * a).astype(np.uint8)
        kick = math.exp(-u * 13) * min(1, DT[i] / .3) if not fin else 0; z = 1 + .012 * kick + (.035 * math.sin(math.pi * min(1, (t - TR) / .5)) if fin else 0)
        o = f[Y0:Y0 + S, X0:X0 + S]; o[:] = cv2.add(cv2.multiply(o, 255 - self.mask, scale=1 / 255), cv2.multiply(im, self.mask, scale=1 / 255))
        if z > 1.001: f = cv2.warpAffine(f, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 920 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        for j in np.nonzero((self.par_t <= t) & (self.par_t > t - 1.9))[0]:
            t0, x, y, vx, vy, c, life, sz = self.parts[j]; v = (t - t0) / life
            if v < 1: d = t - t0; cv2.circle(f, (int((x + vx * d) * 16), int((y + vy * d + 800 * d * d) * 16)), int(sz * (1 - .6 * v) * 16), c or (255, 250, 225), -1, cv2.LINE_AA, 4)
        if not fin:                                                                             # Messer: steckt im Schnitt, hebt ab und wandert zum naechsten
            ax, m = self.cuts[i]; nx = self.cuts[i + 1] if i + 1 < NC else self.cuts[i]; p = u / DT[i]; hub = min(1, DT[i] / .35); same = nx[0] == ax; up = C.ease_io(C.clamp((p - .25) / .45)) if DT[i] > .1 else 0
            down = C.clamp((p - .82) / .18) if DT[i] > .1 else 0; pos = m + (nx[1] - m) * (up if same else 0); li = 150 * hub * up * (1 - down ** 2); al = 1.0
            if not same and p > .55: ax, pos = nx; li = 150 * hub * (1 - C.clamp((p - .82) / .18) ** 2); al = C.clamp((p - .55) / .2)
            elif not same: al = C.clamp((.55 - p) / .15)
            kn = self.blade[ax]
            if ax == "v": K.blit(f, self.dark(kn), X0 + pos + 80 + li * .25, Y0 - 34 + kn.shape[0] / 2 + li * .2, .45 * al); K.blit(f, kn, X0 + pos + 65 - 0, Y0 - 50 + kn.shape[0] / 2 - li, al)
            else: K.blit(f, kn, X0 - 290 + kn.shape[1] / 2 - li, Y0 + pos + 65, al)
        px = (len(self.grid[k][0]) - 1) * (len(self.grid[k][1]) - 1)
        if not fin:
            K.put(f, "WHAT IS IT?", 150, Wt, 215, 9); K.put(f, f"Hint: {PX.CATEGORY[self.name]}", 74, Y, 352, 6)
            K.put(f, f"{k} CUT" + ("S" if k > 1 else ""), 84, Y, 1478, 7, 1, 1 + .10 * kick, 262); K.put(f, f"{px:,} PIXELS", 84, Wt, 1478, 7, 1, 1 + .10 * kick, 748)
        else:
            e = C.ease_out((t - TR - .3) / .35); nm = G.NAME.get(self.name, "A " + self.name.replace("_", " ").upper()); K.put(f, nm + "!", 150, (110, 255, 160), 250, 9, e, .7 + .3 * e, maxw=980); K.put(f, "How many cuts did you need?", 70, Wt, 1478, 6, C.clamp((t - TR - .6) * 4))
        return f

    def audio(self, path):
        A = K.Sound(self.dur, self.n); A.groove(0, TR, 122, .6); last = -1
        for i in range(NC):
            t = TS[i]; g = min(1, .45 + DT[i]); m = int(.07 * A.sr); q = np.arange(m) / m; A.add(t, np.diff(A.rg.normal(size=m), prepend=0) * np.exp(-q * 7) * .16 * g); A.thump(t, .34 * g, 90)
            if t - last > .09: A.bell(t, K.note(min(19, int(i ** .62))), .3, .13 * g); last = t
        A.thump(TR + .1, .6); A.fanfare(TR + .25); A.save(path)


def make(ep, out, preview=None):
    K.merke(ep) if "date" in ep else None
    if preview is None: K.render(Video(ep["n"]), out)
    c = PX.CATEGORY[PX.SCENES[ep["n"] % len(PX.SCENES)][0]].title()
    T = ["126 Cuts, 1 Picture – When Do You Know? 🔪", f"It's {c}… How Many Cuts Do You Need? 🔪", "The Knife Gets Faster And Faster 🔪", "1 Block To 4,096 Pixels – What Is It? 🧩", f"{c}: Guess It Before Cut 20 🔪", "Can You Guess It Before 100 Pixels? 👀",
         "Every Cut Makes It Clearer – Guess Now 🔪", f"Hint: It's {c}. Which One? 🤔", "Guess It Before The Knife Speeds Up 🔪", "How Many Pixels Do You Need? 🔍", f"{c} In 4,096 Pixels – Can You Tell? 🧩", "Comment The Cut Where You Knew It 👇"]
    return {"title": (T[(ep["n"] - 14 + ep.get("tshift", 0)) % len(T)] + " #shorts")[:100], "description": "One block, 126 cuts, 4,096 pixels. The knife gets faster and the picture gets clearer. After how many cuts did you know it? 👇\n\nOriginal artwork made by Pixel Cut.\n\n#shorts #satisfying #pixelart #guessthepicture",
            "tags": ["satisfying", "pixel art", "guess the picture", "pixel cut", "oddly satisfying"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(dauer=v.dur, motiv=v.name, schnitte=NC, bis=[round(TS[i], 1) for i in (2, 5, 13, 29, 61, 125)]))
