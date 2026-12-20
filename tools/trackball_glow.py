"""Track The Ball – neuer Stil (Probe 19.12.2026): plastische Becher auf spiegelndem Tisch, echte Tiefe beim Tauschen. Gleiche Spielregeln wie trackball.py."""
import math, random
import cv2, numpy as np
import glowkit as K, trackball as TB
from glowkit import W, H, FPS, C
BY = 1195
#        Hintergrund oben/unten, Becher, Band, Akzent
PAL = [((52, 18, 92), (8, 5, 24), (150, 60, 255), (255, 205, 90), (120, 230, 255)), ((12, 50, 98), (4, 8, 26), (20, 130, 255), (255, 215, 110), (255, 220, 80)),
       ((92, 20, 42), (18, 5, 16), (240, 50, 80), (255, 220, 140), (255, 220, 80)), ((8, 76, 70), (3, 14, 20), (0, 190, 150), (255, 225, 130), (255, 235, 110)),
       ((120, 62, 8), (26, 12, 4), (255, 150, 30), (255, 250, 230), (255, 240, 140)), ((24, 84, 30), (5, 18, 8), (70, 200, 60), (255, 240, 150), (190, 255, 120)),
       ((110, 20, 90), (24, 5, 22), (255, 80, 190), (255, 230, 200), (255, 190, 240)), ((58, 66, 84), (12, 14, 22), (205, 215, 235), (230, 60, 70), (130, 220, 255))]


def cup(w, col, band):
    """Umgedrehter Becher als beleuchteter Kegelstumpf (RGBA); Fuss bei Zeile h - e"""
    s = 2; w2 = w * s; h = int(w * 1.28) * s; rt, rb = w2 * .345, w2 * .485; e_t, e_b = rt * .26, rb * .30; HH = int(h + e_t + e_b + 8); yy, xx = np.mgrid[0:HH, 0:w2].astype(np.float32); xx -= w2 / 2 - .5
    u = (yy - e_t - 4) / h; r = rt + (rb - rt) * np.clip(u, 0, 1); nx = np.clip(xx / r, -1, 1); sag = np.sqrt(1 - nx * nx); yb = e_t + 4 + h + sag * e_b; yt = e_t + 4 + sag * e_t * .0
    v = np.clip((yy - sag * (e_t + (e_b - e_t) * np.clip(u, 0, 1)) - e_t - 4) / h, -.2, 1.2)          # Hoehe entlang der Wand
    body = (np.abs(xx) <= r) & (yy <= yb) & (yy >= e_t + 4)
    c = np.array(col, np.float32); g = np.array(band, np.float32)
    dif = .34 + .66 * np.clip(.75 * sag - .45 * nx, 0, 1); spec = np.exp(-((nx + .48) / .10) ** 2) * .85 + np.exp(-((nx - .66) / .05) ** 2) * .42 + np.exp(-((nx + .78) / .04) ** 2) * .25
    isb = ((v > .12) & (v < .20)) | ((v > .84) & (v < .95)); o = np.where(isb[..., None], g, c) * dif[..., None] * (1.12 - .3 * np.clip(v, 0, 1))[..., None]; o += 255 * (spec * np.where(isb, 1.0, .72))[..., None]; groove = (np.abs(v - .12) < .008) | (np.abs(v - .20) < .008) | (np.abs(v - .84) < .008); o *= np.where(groove, .55, 1)[..., None]
    rim = np.exp(-((1 - np.abs(nx)) / .05)) * .5; o += np.array((150, 190, 255), np.float32) * rim[..., None]
    d = (xx / rt) ** 2 + ((yy - e_t - 4) / e_t) ** 2; top = d <= 1; q = np.clip(1 - d, 0, 1); tc = c * (.95 + .25 * (xx / rt * -.6 - (yy - e_t - 4) / e_t * .5))[..., None] + 255 * (np.exp(-(((xx / rt + .3) / .5) ** 2 + (((yy - e_t - 4) / e_t + .35) / .35) ** 2)) * .35)[..., None]; tc = np.where((d > .80)[..., None], g * 1.02, tc)
    o = np.where(top[..., None], tc, o); a = (body | top).astype(np.float32) * 255; im = np.dstack([np.clip(o, 0, 255), a]).astype(np.float32); im[..., :3] *= im[..., 3:] / 255; im = cv2.resize(im, (w, HH // s), interpolation=cv2.INTER_AREA); al = np.maximum(im[..., 3:], 1) / 255; im[..., :3] = np.clip(im[..., :3] / al, 0, 255)
    return im.astype(np.uint8), int((e_t + 4 + h) / s)


class Video(TB.Video):
    def __init__(self, n):
        TB.Video.__init__(self, n); top, bot, self.cc, self.bd, self.ac = PAL[K.farbe(n, len(PAL))]; bg = K.background(top, bot, .5).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / 590) ** 2 + ((yy - BY - 10) / 215) ** 2); tab = np.clip((1 - d) * 60, 0, 1)[..., None]; c = np.array(self.cc, np.float32); surf = c * .16 + c * .30 * np.exp(-d[..., None] ** 2 * 1.6) + np.array(bot, np.float32) * .8; bg = bg * (1 - tab) + surf * tab
        rim = np.exp(-(np.abs(d - 1) * 130) ** 1.3)[..., None] + .45 * np.exp(-(np.abs(d - 1) * 16))[..., None]; bg += (np.array(self.ac, np.float32) * .75) * rim * np.clip((yy - BY + 260) / 300, .15, 1)[..., None]
        for x0 in (W * .22, W * .78): be = np.exp(-((xx - (x0 + (W / 2 - x0) * (yy / BY))) / (40 + yy * .13)) ** 2) * np.clip(1 - yy / (BY + 60), 0, 1) ** .6; bg += c * .20 * be[..., None]      # Scheinwerfer
        self.bgi = np.clip(bg + np.random.default_rng(2).uniform(-1, 1, (H, W, 1)), 0, 255).astype(np.uint8); self.cups = {}
        for L in self.levels:
            w = {3: 290, 4: 238, 5: 196}[L["nc"]]; im, foot = cup(w, self.cc, self.bd); rf = im[:foot + 8][::-1].copy().astype(np.float32); hh = rf.shape[0]; rf[..., 3] *= (np.clip(1 - np.arange(hh) / (hh * .62), 0, 1) ** 1.4 * .34)[:, None]; rf = cv2.GaussianBlur(rf, (0, 0), 2.2).astype(np.uint8); L["im"], L["foot"], L["rf"], L["w"] = im, foot, rf, w
            L["sh"] = cv2.resize(K.shadow(60, .7), (int(w * 1.75), int(w * .62))); sp = (W - 70) / L["nc"]; L["xs"] = [W / 2 + (i - (L["nc"] - 1) / 2) * sp for i in range(L["nc"])]
        self.ballim = K.sphere(np.full((200, 200, 3), (255, 40, 50), np.uint8), 200); self.ballim = cv2.resize(self.ballim, (104, 104), interpolation=cv2.INTER_AREA); rg = random.Random(n); self.parts = []
        for L in self.levels:
            for j in range(90): a = rg.uniform(0, math.tau); sp = rg.uniform(150, 800); self.parts.append((L["t_reveal"] + .12, L["xs"][L["final"]], BY - 60, sp * math.cos(a), sp * math.sin(a) - 250, [self.ac, (255, 255, 255), (255, 70, 80)][j % 3], rg.uniform(.6, 1.2)))

    def pos3(self, L, t):
        """Becher laufen auf Ellipsen: einer vorne vorbei (groesser, tiefer), einer hinten"""
        nc, xs = L["nc"], L["xs"]; cur = list(range(nc)); k = 0
        if t >= L["t_shuffle"]: k = min(len(L["swaps"]), int((t - L["t_shuffle"]) / L["dt"]))
        for a, b in L["swaps"][:k]: ca, cb = cur.index(a), cur.index(b); cur[ca], cur[cb] = b, a
        p = {c: (xs[cur[c]], 0.0) for c in range(nc)}
        if t >= L["t_shuffle"] and k < len(L["swaps"]):
            u = C.ease_io(((t - L["t_shuffle"]) % L["dt"]) / L["dt"]); a, b = L["swaps"][k]; ca, cb = cur.index(a), cur.index(b); z = min(1.0, .62 + abs(a - b) * .13)
            for c, s0, s1, sg in ((ca, a, b, 1), (cb, b, a, -1)): m, h = (xs[s0] + xs[s1]) / 2, (xs[s0] - xs[s1]) / 2; p[c] = (m + h * math.cos(math.pi * u), sg * z * math.sin(math.pi * u))
        return p

    def frame(self, t):
        L = next((l for l in self.levels if t < l["end"]), self.levels[-1]); li = self.levels.index(L); nc = L["nc"]; f = self.bgi.copy(); P = self.pos3(L, t); Wt = (255, 255, 255); G = (90, 240, 140); bc = L["slot0"]
        lift = (1.0 if t < L["start"] + .5 else 1 - C.ease_io((t - L["start"] - .5) / .42)) if t < L["t_shuffle"] else C.ease_out((t - L["t_reveal"]) / .3) if t >= L["t_reveal"] else 0.0
        order = sorted(P, key=lambda c: P[c][1]); geo = {c: (P[c][0] + (W / 2 - P[c][0]) * (-.05 * P[c][1]), BY + 62 * P[c][1], 1 + .13 * P[c][1]) for c in P}
        if lift > 0: bx = geo[bc][0]; g = np.zeros((H // 8, W // 8, 3), np.uint8); cv2.circle(g, (int(bx / 8), (BY - 40) // 8), 13, K.ints(v * lift * .8 for v in (255, 60, 60)), -1); f = cv2.add(f, cv2.resize(cv2.GaussianBlur(g, (0, 0), 9), (W, H)))
        for c in order: x, y, s = geo[c]; up = lift * 190 if c == bc else 0; K.blit(f, L["sh"], x + 6, y + 4, 1 - .5 * up / 190, s); K.blit(f, L["rf"], x, y + L["rf"].shape[0] * s / 2 - 10 * s + up * .5, 1 - .8 * up / 190, s)
        for c in order:
            x, y, s = geo[c]; up = lift * 190 if c == bc else 0
            if c == bc and lift > 0: K.blit(f, self.ballim, x, y - 46 * s + 8 - (10 * abs(math.sin((t - L["t_reveal"]) * 7)) if t >= L["t_reveal"] else 0))
            K.blit(f, L["im"], x, y + (L["im"].shape[0] / 2 - L["foot"]) * s - up, 1, s)
        for t0, x, y, vx, vy, c, life in self.parts:
            q = (t - t0) / life
            if 0 <= q < 1: dt = t - t0; cv2.circle(f, (int((x + vx * dt) * 16), int((y + vy * dt + 700 * dt * dt) * 16)), int(9 * (1 - .6 * q) * 16), c, -1, cv2.LINE_AA, 4)
        # Kopf: Level + drei Punkte
        e = min(1, (t - L["start"]) / .25) if li else 1; K.put(f, f"LEVEL {li + 1}", 150, self.ac, 262, 8, 1, 1.25 - .25 * e)
        for i in range(3): x = W // 2 + (i - 1) * 84; cv2.circle(f, (x, 370), 20, self.ac if i <= li else (90, 90, 120), -1, cv2.LINE_AA)
        if t < L["t_shuffle"]: K.put(f, "WATCH THE BALL" if li == 0 else f"{nc} CUPS NOW!", 100, Wt, 500, 7)
        elif t < L["t_guess"]: K.put(f, ["FOLLOW IT!", "FASTER!", "INSANE SPEED!"][li], 92, [Wt, (255, 220, 80), (255, 90, 90)][li], 500, 7, 1, 1 + .03 * math.sin(t * 12))
        elif t < L["t_reveal"]:
            p = (t - L["t_guess"]) / TB.GUESS; K.put(f, "WHICH CUP?", 130, Wt, 500, 8, 1, 1 + .03 * math.sin(t * 11)); cv2.line(f, (200, 605), (880, 605), (60, 60, 85), 26, cv2.LINE_AA); cv2.line(f, (200, 605), (200 + int(680 * (1 - p)), 605), self.ac if p < .6 else (255, 80, 80), 26, cv2.LINE_AA)
        elif t < self.levels[-1]["end"]: q = C.ease_out((t - L["t_reveal"]) / .3); K.put(f, f"CUP {L['final'] + 1}!", 170, G, 500, 9, q, .7 + .3 * q)
        if t >= L["t_guess"]:
            for s in range(nc): x = int(L["xs"][s]); good = t >= L["t_reveal"] and s == L["final"]; cv2.circle(f, (x, BY + 150), 60, G if good else (14, 12, 30), -1, cv2.LINE_AA); cv2.circle(f, (x, BY + 150), 60, Wt, 6, cv2.LINE_AA); K.put(f, str(s + 1), 78, (10, 30, 16) if good else Wt, BY + 150, 0, 1, 1, x)
        if t >= self.levels[-1]["end"]: q = C.ease_out((t - self.levels[-1]["end"]) / .3); K.put(f, "YOUR SCORE?", 130, Wt, 480, 8, q, .8 + .2 * q); K.put(f, "1/3   2/3   3/3", 104, self.ac, 605, 7, q)
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n); sr = S.sr
        for li, L in enumerate(self.levels):
            S.bell(L["start"] + .9, K.note(2, 130), .35, .25); S.thump(L["start"] + .9, .35, 80)
            for k, (a, b) in enumerate(L["swaps"]):
                d = L["dt"]; m = int(d * sr); q = np.arange(m) / m; nz = S.rg.normal(size=m); nz = np.convolve(nz, np.ones(14) / 14, "same"); pan = ((a + b) / 2 / (L["nc"] - 1) - .5) * 1.2; S.add(L["t_shuffle"] + k * d, nz * np.sin(math.pi * q) ** 2 * .34, pan); S.bell(L["t_shuffle"] + (k + .92) * d, K.note(k % 5 + li * 2, 196), .16, .13, pan, .5)
            S.groove(L["t_shuffle"], L["t_guess"], [112, 138, 168][li], .8)
            for k in range(4): S.bell(L["t_guess"] + k * TB.GUESS / 4, 880 if k < 3 else 1175, .14, .12)
            for m, z in enumerate((0, 2, 4, 5 + li)): S.bell(L["t_reveal"] + .06 + m * .06, K.note(z + 5), .9, .2, (m - 1.5) / 3)
            S.thump(L["t_reveal"] + .06, .5)
        S.save(path)


def make(ep, out, preview=None):
    K.merke(ep)
    if preview is None: K.render(Video(ep["n"]), out)
    m = TB.make(ep, "/tmp/_meta_only", preview=[]); return m


if __name__ == "__main__": K.cli(Video, lambda v: dict(dauer=v.dur, loesung=[l["final"] + 1 for l in v.levels]))
