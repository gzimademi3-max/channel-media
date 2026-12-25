"""Pick A Kingdom – Relief-Stil (Probe 19.12.2026).
Grundlage: Skript des Nutzers (generate_kingdoms.py, mit einer anderen KI erstellt): Relief-Insel, gleich grosser Start, Feldzuege, Suche nach spannendem Verlauf.
Neu: jede Folge andere Insel/Farben/Namen, weiche Grenzen, Ereignisse, Ausscheiden, grosse Schrift. Regeln sind fuer alle Reiche gleich."""
import math, os, random, subprocess, sys, wave
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import ctypes, glowkit as GK                 # 20.12.: schnelle C-Helfer (bitgleiches Ergebnis)
_L = GK._L
from kingdom import SYL1, SYL2
W, H, FPS, DUR = 1080, 1920, 30, 18.3  # 20.12. Nutzer: harter Schnitt max ~1.3 s nach dem Ergebnis (Retention-Analyse)
G, PX = 160, 6; MS = G * PX; MX, MY = 60, 590; SIM = int(17.0 * FPS); END = SIM / FPS; K = 6; OFF = 2.0  # 20.12. Nutzer: Video startet mitten in der Action (Simulationsjahr ~118), Overlays laufen in Videozeit
COLS = {"Red": (232, 62, 72), "Orange": (248, 140, 40), "Yellow": (246, 208, 52), "Green": (58, 196, 100), "Teal": (36, 200, 206), "Blue": (64, 122, 246), "Purple": (168, 88, 240), "Pink": (246, 104, 176), "White": (232, 236, 240)}
SETS = [["Red", "Blue", "Yellow", "Green", "Purple", "Orange"], ["Teal", "Pink", "Yellow", "Red", "Blue", "White"], ["Orange", "Purple", "Green", "White", "Blue", "Pink"], ["Red", "Teal", "Yellow", "Purple", "Orange", "Blue"]]
SEA = [((14, 46, 78), (6, 20, 40), (70, 196, 214)), ((10, 62, 66), (4, 24, 32), (104, 226, 196)), ((34, 34, 84), (12, 12, 36), (126, 160, 250)), ((16, 40, 56), (6, 14, 24), (120, 200, 230))]
EVENTS = {"PLAGUE": (.35, .75), "CIVIL WAR": (.45, .8), "GOLDEN AGE": (1.9, 1.15), "GREAT GENERAL": (2.2, 1.35)}   # Staerke, Groesse der Feldzuege


def vnoise(rng, n, size=G):
    return cv2.resize(rng.random((n, n)).astype(np.float32), (size, size), interpolation=cv2.INTER_CUBIC)


class Island:
    def __init__(self, seed):
        for a in range(60):
            rng = np.random.default_rng(seed * 101 + a); f = .5 * vnoise(rng, 6) + .27 * vnoise(rng, 12) + .15 * vnoise(rng, 24) + .08 * vnoise(rng, 44); y, x = np.mgrid[0:G, 0:G].astype(np.float32); c = (G - 1) / 2
            rx, ry = rng.uniform(.43, .49), rng.uniform(.43, .49); dx, dy = (x - c) / (G * rx), (y - c) / (G * ry); an = np.arctan2(dy, dx)
            wob = sum(rng.uniform(.03, .12) * np.cos(an * m + rng.uniform(0, 6.28)) for m in (2, 3, 5, 7)); e = f * .6 + (1 - np.clip(np.hypot(dx, dy) - wob, 0, 1.3)) * .78 - .16
            ed = np.minimum(np.minimum(x, G - 1 - x), np.minimum(y, G - 1 - y)); e -= np.clip((8 - ed) / 8, 0, 1) * .65; m = (e > .25).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
            land = lab == 1 + int(np.argmax(st[1:, 4])); land = cv2.morphologyEx(land.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
            if 9500 < land.sum() < 15500: break
        self.land, self.e = land, e; self.n = int(land.sum()); self.ys, self.xs = np.nonzero(land); idx = -np.ones((G, G), int); idx[land] = np.arange(self.n)
        a = land[:, :-1] & land[:, 1:]; b = land[:-1] & land[1:]; self.ea = np.concatenate([idx[:, :-1][a], idx[:-1][b]]); self.eb = np.concatenate([idx[:, 1:][a], idx[1:][b]])

    def start(self, rng):
        """Alle Reiche gleich gross: gewichtetes Voronoi, bis die Flaechen stimmen."""
        rot = rng.uniform(0, 6.283); P = []
        for k in range(K):
            a = rot + 6.283 * k / K; r = rng.uniform(34, 46); t = np.argmin((self.ys - 80 - r * math.sin(a)) ** 2 + (self.xs - 80 - r * math.cos(a)) ** 2); P.append((self.ys[t], self.xs[t]))
        w = np.zeros(K); nz = np.stack([vnoise(rng, 14)[self.ys, self.xs] for _ in range(K)], 1) * 520; d = np.ascontiguousarray(np.stack([(self.ys - p) ** 2 + (self.xs - q) ** 2 for p, q in P], 1) + nz, np.float64)
        own = np.zeros(self.n, np.int32); _L.voronoi(d.ctypes.data, self.n, K, w.ctypes.data, 260, own.ctypes.data)   # wie: 260x argmin(d+w), bincount, w += (c - n/K) * (.9 bzw. .3)
        return own.astype(np.int8)


def simulate(isl, seed, rec=False, quick=False):   # quick: abbrechen (None), sobald score() den Verlauf sicher verwirft
    rng = np.random.default_rng(seed); own = isl.start(rng); cnt = np.bincount(own, minlength=K).astype(float); X, Y = isl.xs.astype(np.float32), isl.ys.astype(np.float32)
    nz = [vnoise(rng, 26)[isl.ys, isl.xs] * 130 for _ in range(8)]; hist = np.zeros((SIM + 1, K), np.float32); hist[0] = cnt; snaps = [own.copy()] if rec else None; evs, dead = [], []
    evt = sorted(rng.uniform([2.6, 5.6, 8.8, 12.0], [4.4, 7.8, 11.0, 14.2])); mood = np.ones((K, 2)); until = np.zeros(K)
    for f in range(1, SIM + 1):
        t = f / FPS; pr = f / SIM
        if evt and t >= evt[0]:
            evt.pop(0); al = np.nonzero(cnt > 0)[0]; k = int(rng.choice(al)); kind = list(EVENTS)[int(rng.integers(4))]; mood[k] = EVENTS[kind]; until[k] = t + 2.4; evs.append((f, kind, k))
        mood[until < t] = 1
        for _ in range(1 if pr < .12 else 2 if pr < .6 else 3):
            a, b = own[isl.ea], own[isl.eb]; q = np.nonzero(a != b)[0]
            if not len(q): break
            s = (np.maximum(cnt, 1) / (isl.n / K)) ** (-.8 + .8 * pr) * mood[:, 0]; pa, pb = s[a[q]], s[b[q]]; cs = np.cumsum(np.concatenate([pa, pb])); j = int(np.searchsorted(cs, rng.random() * cs[-1])); j = min(j, 2 * len(q) - 1)
            i = q[j % len(q)]; src, tgt = (isl.ea[i], isl.eb[i]) if j < len(q) else (isl.eb[i], isl.ea[i]); at, df = int(own[src]), int(own[tgt])
            m = int((34 + 110 * pr ** 1.3) * rng.uniform(.6, 1.5) * mood[at, 1]); cand = np.nonzero(own == df)[0]
            if len(cand) <= m * 1.25: pick = cand
            else: d = (X[cand] - X[tgt]) ** 2 + (Y[cand] - Y[tgt]) ** 2 + nz[int(rng.integers(8))][cand]; pick = cand[np.argpartition(d, m)[:m]]
            own[pick] = at; cnt[at] += len(pick); cnt[df] -= len(pick)
            if cnt[df] <= 0: dead.append((f, df, at))
        if quick and dead and (dead[0][0] <= SIM * .3 or len(dead) > 4 or dead[-1][0] > SIM * .95): return None
        if quick and not dead and f >= SIM * .8: return None
        hist[f] = cnt
        if rec: snaps.append(own.copy())
    pc = hist / isl.n * 100; raw = np.argmax(pc, 1); lead = []; cur = int(raw[0])   # Fuehrung zaehlt erst, wenn sie 0.6 s haelt
    for f in range(1, SIM + 1):
        k = int(raw[f])
        if k != cur and f > 45 and f + 18 <= SIM and (raw[f:f + 18] == k).all(): lead.append((f, k)); cur = k
    return dict(pc=pc, lead=lead, evs=evs, dead=dead, win=int(raw[-1]), snaps=snaps, seed=seed)


def score(s):
    p = np.sort(s["pc"], 1)[:, ::-1]; gl = p[-1, 0] - p[-1, 1]; g85 = p[int(SIM * .85), 0] - p[int(SIM * .85), 1]; L, D = s["lead"], s["dead"]
    if not 3 <= len(L) <= 8 or not 2 <= len(D) <= 4 or not SIM * .3 < D[0][0] < SIM * .8 or D[-1][0] > SIM * .95 or not 8 <= gl <= 45 or p[-1, 0] > 72: return None
    last = L[-1][0] / SIM
    if not .62 < last < .94 or L[-1][1] != s["win"]: return None
    start = 100 / K; low = s["pc"][:int(SIM * .6), s["win"]].min(); sp = np.diff([0] + [x[0] for x in L])
    return 10 * last - .25 * g85 + .25 * (start - low) + .6 * len({k for _, k in L}) - 3 * (sp < 30).sum() + .5 * len(D)


def find(n):
    isl = Island(n + 11); best = None
    for i in range(900):
        s = simulate(isl, n * 100003 + i, quick=True); q = score(s) if s else None
        if q is not None and (best is None or q > best[0]): best = (q, s["seed"])
        if best and i >= 150: break
    if not best: raise SystemExit("kein passender Verlauf")
    return isl, simulate(isl, best[1], True), i + 1


class Video:
    def __init__(self, n):
        self.n = n; self.isl, self.s, self.tries = find(n); rg = random.Random(n); cn = SETS[n % 4][:]; rg.shuffle(cn); self.cn = cn; self.col = [COLS[c] for c in cn]; nm = []
        while len(nm) < K:
            w = rg.choice(SYL1) + rg.choice(SYL2)
            if w not in nm and len(w) <= 8 and w[:3] not in [q[:3] for q in nm]: nm.append(w)
        self.nm = nm; s0, s1, sh = SEA[n % 4]; L = self.isl.land.astype(np.float32); up = lambda a, i=cv2.INTER_CUBIC: cv2.resize(a, (MS, MS), interpolation=i)
        lm = up(cv2.GaussianBlur(L, (0, 0), .9)); self.mask = np.clip((lm - .5) * 9 + .5, 0, 1)[..., None]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.clip(np.hypot(xx - 540, (yy - 1070) * .8) / 1000, 0, 1)[..., None]
        bg = np.array(s0, np.float32) * (1 - d) + np.array(s1, np.float32) * d; big = np.zeros((H, W), np.float32); big[MY:MY + MS, MX:MX + MS] = lm
        for sg, a in ((70, .30), (34, .34), (15, .42)): bg = bg * (1 - (q := np.clip(cv2.GaussianBlur(big, (0, 0), sg) * 1.25, 0, 1)[..., None] * a)) + np.array(sh, np.float32) * q
        e = big * 1.0; ring = np.clip(cv2.GaussianBlur(cv2.dilate(e, np.ones((15, 15))), (0, 0), 1.6), 0, 1)[..., None]; bg = bg * (1 - ring) + np.array((240, 222, 176), np.float32) * ring   # Sandstrand
        wv = (np.sin(yy / 13 + 5 * np.sin(xx / 170) + 3 * np.sin(xx / 61 + yy / 200)) > .965).astype(np.float32)[..., None] * (1 - np.clip(cv2.GaussianBlur(big, (0, 0), 6) * 4, 0, 1)[..., None]); self.bg = np.clip(bg + 9 * wv, 0, 255).astype(np.uint8)
        el = up(cv2.GaussianBlur(self.isl.e.astype(np.float32), (0, 0), 1.6)); rng = np.random.default_rng(n); el = el + .05 * cv2.GaussianBlur(cv2.resize(rng.random((90, 90)).astype(np.float32), (MS, MS), interpolation=cv2.INTER_CUBIC), (0, 0), 5); gx, gy = cv2.Sobel(el, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(el, cv2.CV_32F, 0, 1, ksize=5)
        g = -(gx + gy); g /= np.percentile(np.abs(g), 97); dist = cv2.distanceTransform((lm > .5).astype(np.uint8), cv2.DIST_L2, 5); self.shade = np.clip(1 + .17 * np.clip(g, -1.4, 1.4) - .20 * np.exp(-dist / 7), .62, 1.25)[..., None]
        self.ranks = []; cur = list(range(K))        # Platztausch erst ab klarem Abstand -> kein Flackern
        for q in self.s["pc"]:
            for _ in range(K):
                for j in range(K - 1):
                    a, b = cur[j], cur[j + 1]
                    if q[b] > q[a] + (.9 if q[a] > 0 else 0): cur[j], cur[j + 1] = b, a
            self.ranks.append(cur[:])
        self.ranks[-1] = sorted(range(K), key=lambda k: -self.s["pc"][-1][k])
        self.flash = np.zeros((G, G), np.float32); self.prev = None; self.sp = {}; self.ypos = None; self.last = -1
        self.conf = [(540 + rg.uniform(-200, 200), 1000, rg.uniform(-560, 560), rg.uniform(-980, -240), rg.uniform(7, 15), rg.choice([self.col[self.s["win"]], (255, 226, 120), (255, 255, 255)]), rg.uniform(0, 6)) for _ in range(150)]

    def txt(self, f, s, size, col, x, y, st=4, a=1.0, sc=1.0, anchor="m", font=None):
        key = (s, size, col, st, font)
        if key not in self.sp: self.sp[key] = np.asarray(C.text_sprite(s, font or C.F_BLACK, size, col, st))
        sp = self.sp[key]
        if abs(sc - 1) > .004: sp = cv2.resize(sp, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
        h, w = sp.shape[:2]; x0 = int(x - (w / 2 if anchor == "m" else w if anchor == "r" else 0)); y0 = int(y - h / 2); X, Y = max(0, x0), max(0, y0); sp = sp[Y - y0:max(0, H - y0), X - x0:max(0, W - x0)]; h, w = sp.shape[:2]
        if h and w: R = f[Y:Y + h, X:X + w]; sp = np.ascontiguousarray(sp); _L.blit_rgba(R.ctypes.data, R.strides[0], sp.ctypes.data, sp.strides[0], h, w, a / 255)

    def box(self, f, x0, y0, x1, y1, r, col, a):
        key = ("box", y1 - y0, x1 - x0, r); m = self.sp.get(key)
        if m is None:
            m = np.zeros((y1 - y0, x1 - x0), np.uint8); h, w = m.shape; cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
            for cx, cy in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)): cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
            self.sp[key] = m
        R = f[y0:y1, x0:x1]; c = np.float32(col) if np.ndim(col) == 0 else np.array(col, np.float32); _L.box_rgb(R.ctypes.data, R.strides[0], m.ctypes.data, R.shape[0], R.shape[1], float(c[0]), float(c[1]), float(c[2]), a / 255)

    def mapimg(self, fi):
        own = self.s["snaps"][fi]; g = np.full((G, G), -1, np.int8); g[self.isl.land] = own; land = self.isl.land
        if self.prev is not None: self.flash *= .86; self.flash[(g != self.prev) & land] = 1
        self.prev = g; ext = cv2.dilate(land.astype(np.uint8), np.ones((5, 5))).astype(bool); L = [cv2.resize(cv2.GaussianBlur((g == k).astype(np.float32), (0, 0), 1.15), (MS, MS), interpolation=cv2.INTER_LINEAR) for k in range(K)]
        lab = np.empty((MS, MS), np.uint8); pp = (ctypes.c_void_p * K)(*[x.ctypes.data for x in L]); _L.argmax_k(pp, K, MS * MS, lab.ctypes.data)
        fl = cv2.resize(self.flash, (MS, MS), interpolation=cv2.INTER_LINEAR)
        ed = cv2.dilate(lab, np.ones((3, 3), np.uint8)) != cv2.erode(lab, np.ones((3, 3), np.uint8)); ea = cv2.GaussianBlur(ed.astype(np.float32), (0, 0), 1.1)
        return (lab, np.ascontiguousarray(fl, np.float32), np.ascontiguousarray(ea, np.float32)), g   # Farben und Einsetzen in C (karte), gleiche Rechnung wie frueher

    def frame(self, t):
        vt = t; t = t + OFF
        s = self.s; fi = min(SIM, int(round(t * FPS))); f = self.bg.copy(); (lab, fl, ea), g = self.mapimg(fi); R = f[MY:MY + MS, MX:MX + MS]
        if not hasattr(self, '_pal'): self._pal = np.ascontiguousarray(self.col, np.float32); self._sh = np.ascontiguousarray(self.shade[..., 0], np.float32); self._mk = np.ascontiguousarray(self.mask[..., 0], np.float32)
        _L.karte(R.ctypes.data, R.strides[0], MS, MS, lab.ctypes.data, self._pal.ctypes.data, self._sh.ctypes.data, fl.ctypes.data, ea.ctypes.data, self._mk.ctypes.data, 255, 252, 235, 22, 22, 34)
        pc = s["pc"][fi]; rank = self.ranks[fi]; yr = int(round(1000 * fi / SIM)); WH = (255, 255, 255); won = t >= END
        dark = tuple(int(v * .35) for v in SEA[self.n % 4][1])
        if vt < 2.1:
            a = 1 - C.clamp((vt - 1.8) / .3); self.txt(f, "PICK A COLOR!", 138, WH, 540, 148, 7, a, 1 + .03 * math.sin(t * 8)); self.txt(f, "Biggest kingdom in year 1000 wins", 50, (255, 214, 84), 540, 248, 4, a)
        if vt >= 1.8: self.txt(f, f"YEAR {yr}", 150, WH, 540, 160, 7, C.clamp((vt - 1.8) / .3))
        if HOOK and vt < 2.1:
            a = 1 - C.clamp((vt - 1.8) / .3); c = 3 - int(vt / .7)
            if c > 0: self.txt(f, str(c), 170 + int(40 * (1 - (vt % .7) / .7)), (255, 214, 84), 540, 420, 8, a)
        if vt >= 1.8: self.box(f, 140, 252, 940, 266, 7, WH, .22); self.box(f, 140, 252, 154 + int(786 * fi / SIM), 266, 7, (255, 214, 84), 1)
        # Rangliste 2 x 3, gross; Plaetze gleiten
        tgt = [rank.index(k) for k in range(K)]; self.ypos = [float(v) for v in tgt] if self.ypos is None else [p + (v - p) * .42 for p, v in zip(self.ypos, tgt)]
        for k in (sorted(range(K), key=lambda k: -self.ypos[k]) if not (HOOK and vt < 2.1) else []):
            p = self.ypos[k]; r = int(round(p)); x = 40 + (r // 3) * 506; y = 296 + int((p - 3 * (r // 3)) * 80) ; out = pc[k] <= 0; y = max(288, min(y, 296 + 160))
            self.box(f, x, y, x + 494, y + 70, 16, tuple(v + 8 for v in dark), 1); w = int(494 * min(1, pc[k] / max(45, pc.max())))
            if w > 34 and not out: self.box(f, x, y, x + w, y + 70, 16, self.col[k], .55)
            self.box(f, x + 12, y + 14, x + 54, y + 56, 10, self.col[k], .3 if out else 1); self.txt(f, self.nm[k], 44, WH, x + 68, y + 35, 3, .4 if out else 1, 1, "l", C.F_BOLD)
            self.txt(f, "OUT" if out else f"{pc[k]:.0f}%", 46, (255, 110, 104) if out else WH, x + 478, y + 35, 3, 1, 1, "r")
        # Namen auf der Karte, Krone beim Fuehrenden
        if not won and (vt > 1.9 or HOOK):
            for k in rank:
                if pc[k] < 7: continue
                if HOOK and vt < 2.1: z0 = 64
                else: z0 = None
                m = (g == k).astype(np.uint8); m[0] = m[-1] = 0; dt = cv2.distanceTransform(m, cv2.DIST_L2, 3); j = cv2.GaussianBlur(dt, (0, 0), 3); cy, cx = np.unravel_index(int(j.argmax()), j.shape); q = self.sp.setdefault(("pos", k), [cx, cy]); q[0] += (cx - q[0]) * .12; q[1] += (cy - q[1]) * .12
                x, y = MX + q[0] * PX, MY + q[1] * PX; z = z0 or int(C.clamp((pc[k] - 7) / 25) * 26 + 34) // 4 * 4; self.txt(f, self.nm[k].upper(), z, WH, min(max(x, 190), 890), y, 4)
                if k == rank[0]: self.crown(f, min(max(x, 190), 890), y - z * .95, z * .5)
        # Meldungen: Ausscheiden > Ereignis > Fuehrungswechsel
        msg = None
        for a, k in s["lead"]:
            if 0 <= fi - a < 36: msg = (fi - a, f"NEW LEADER: {self.nm[k].upper()}", k, None)
        for a, kind, k in s["evs"]:
            if 0 <= fi - a < 54: msg = (fi - a, f"{kind} IN {self.nm[k].upper()}", k, None)
        for a, k, by in s["dead"]:
            if 0 <= fi - a < 45: msg = (fi - a, f"{self.nm[k].upper()} IS OUT!", k, 1)
        if HOOK and vt < 2.1: msg = None
        if msg and not won:
            a, tx, k, o = msg; e = C.ease_out(min(1, a / 6)); sz = 66 if len(tx) < 22 else 54; self.box(f, 60, 556, 1020, 650, 24, dark, .86 * e); self.box(f, 60, 556, 76, 650, 8, self.col[k], e); self.txt(f, tx, sz, (255, 118, 108) if o else tuple(int(v) for v in np.array(self.col[k]) * .55 + 115), 540, 603, 5, e, 1.22 - .22 * e)
            if o and a < 8: f[:] = cv2.addWeighted(f, 1, np.full_like(f, 255), .22 * (1 - a / 8), 0)
        if won:
            u = t - END; w = s["win"]; e = C.ease_out(min(1, u / .35)); c = self.col[w]
            for x, y, vx, vy, z, cc, r in self.conf:
                px, py = x + vx * u, y + vy * u + 620 * u * u
                if 0 < px < W and 0 < py < H: cv2.fillPoly(f, [cv2.boxPoints(((px, py), (z, z * .6), (r + u * 5) * 57)).astype(np.int32)], cc, cv2.LINE_AA)
            self.box(f, 60, 860, 1020, 1240, 44, dark, .88 * e); self.crown(f, 540, 905, 52 * e + 1); self.txt(f, f"{self.nm[w].upper()} WINS!", (0, 0, 0, 0, 122, 122, 112, 98, 90)[len(self.nm[w])], tuple(int(v) for v in np.array(c) * .8 + 51), 540, 1020, 7, e, .7 + .3 * e); self.txt(f, f"{self.cn[w]} · {pc[w]:.0f}% of the island", 54, WH, 540, 1118, 4, e)
            if RUF:                                                                          # 25.12.2026 (Nutzer): Aufforderung am Schluss wieder da, die alten Shorts mit ihr brachten Abos
                if u > .3: self.txt(f, "COMMENT YOUR COLOR!", 60, (255, 214, 84), 540, 1194, 5, C.clamp((u - .3) * 5))
                if u > .45: self.box(f, 60, 1262, 1020, 1362, 34, dark, .88 * C.clamp((u - .45) * 5)); self.txt(f, "FOLLOW FOR THE NEXT WORLD", 58, WH, 540, 1312, 5, C.clamp((u - .45) * 5))
            elif u > .7: self.txt(f, "Did your color win?", 54, (255, 214, 84), 540, 1192, 4, C.clamp((u - .7) * 4))
        return f

    def crown(self, f, x, y, r):
        p = np.array([(-1, .55), (-1.05, -.45), (-.5, .05), (0, -.75), (.5, .05), (1.05, -.45), (1, .55)]) * r + (x, y); q = (p * 16).round().astype(np.int32); cv2.polylines(f, [q], True, (40, 26, 8), max(4, int(r * .28)), cv2.LINE_AA, 4); cv2.fillPoly(f, [q], (255, 208, 62), cv2.LINE_AA, 4)

    def audio(self, path, sr=44100):
        N = int(DUR * sr); o = np.zeros((N + 3 * sr, 2)); s = self.s; rg = np.random.default_rng(self.n); sc = [293.66, 349.23, 392.0, 440.0, 523.25, 587.33]
        def add(t, w, pan=0.0): i = int(t * sr); o[i:i + len(w), 0] += w * math.cos((pan + 1) * math.pi / 4); o[i:i + len(w), 1] += w * math.sin((pan + 1) * math.pi / 4)
        T = lambda d: np.arange(int(d * sr)) / sr
        pl = lambda f, d, v: (lambda x: v * np.minimum(1, x / .003) * (np.sin(math.tau * f * x) + .3 * np.sin(2 * math.tau * f * x) + .12 * np.sin(3 * math.tau * f * x)) * np.exp(-x * 6 / d))(T(d))
        def drum(v, f0=56): x = T(.34); return v * np.sin(math.tau * (f0 * x + 7 * (1 - np.exp(-x * 26)))) * np.exp(-x * 11)
        for i, (r, ch) in enumerate([(73.4, (146.8, 220, 293.7, 349.2)), (58.3, (116.5, 174.6, 233.1, 293.7)), (65.4, (130.8, 196, 261.6, 329.6)), (55, (110, 164.8, 220, 277.2))] * 2):
            t0 = i * 2.125; x = T(2.6); env = np.minimum(1, x / .25) * np.minimum(1, (2.6 - x) / .5)
            if t0 < END:
                for j, f in enumerate((r, *ch)): add(t0, (.034 + .003 * i) * env * (np.sin(math.tau * f * x) + .35 * np.sin(math.tau * 2.003 * f * x) + .15 * np.sin(math.tau * 3 * f * x)), (j - 2) / 4)
        b = 0.0; i = 0
        while b < END - .1: add(b, drum(.34 if i % 4 == 0 else .17 if i % 4 == 2 else .09, 50 if i % 4 == 0 else 72)); b += .53125 / (1 if b < 11 else 2); i += 1
        st = 0
        for f in range(6, SIM, 6):                                        # wer gerade am meisten erobert, spielt seine Note
            g = s["pc"][f] - s["pc"][f - 6]; k = int(g.argmax())
            if g[k] > .55 or f % 12 == 0: add(f / FPS, pl(sc[k] * (2 if f > SIM * .7 else 1), .35, .07 + min(.07, g[k] * .03)), (k - 2.5) / 3.5)
        for a, k in s["lead"]: [add(a / FPS + j * .07, pl(sc[k] * 2 * m, .6, .15), .2 * j - .2) for j, m in enumerate((1, 1.25, 1.5))]
        for a, kind, k in s["evs"]:
            good = kind in ("GOLDEN AGE", "GREAT GENERAL"); [add(a / FPS + j * .09, pl(f, .9, .16), 0) for j, f in enumerate((440, 587.3, 880) if good else (440, 415.3, 311.1))]
        for a, k, by in s["dead"]: add(a / FPS, drum(.75, 38)); n = rg.normal(size=int(.7 * sr)); n = np.convolve(n, np.ones(30) / 30, "same"); add(a / FPS, .5 * n * np.exp(-T(.7)[:len(n)] * 7)); add(a / FPS + .05, pl(146.8, 1.0, .2))
        for j, f in enumerate((293.7, 370, 440, 587.3, 740, 880, 1174.7)): add(END + j * .085, pl(f, 2.4, .2), (j - 3) / 5)
        for f in (73.4, 146.8, 220, 293.7, 370): x = T(2.9); add(END, .07 * np.minimum(1, x / .05) * np.exp(-x * .8) * np.sin(math.tau * f * x))
        add(END, drum(.8, 44)); o = o[:N]
        for d, g in ((.17, .16), (.29, .1)): q = int(d * sr); o[q:, 0] += g * o[:-q, 1]; o[q:, 1] += g * o[:-q, 0]
        o = np.tanh(o * 1.7); o *= .92 / np.abs(o).max(); o[-int(.2 * sr):] *= np.linspace(1, 0, int(.2 * sr))[:, None]
        with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((o * 32767).astype(np.int16).tobytes())


def encode(v, out):
    wav = out + ".wav"; v.audio(wav); p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(OFF), "-i", wav, "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for i in range(int((DUR - OFF) * FPS)): p.stdin.write(v.frame(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(out + ".tmp.mp4", out); os.remove(wav)


TITLES = ["6 Kingdoms, Equal Start – Pick A Color 🗺️", "Same Size, Same Chance – Which Color Wins? ⚔️", "Who Gets Wiped Out First? Pick A Color 😱", "Pick A Color – The Crown Keeps Moving 👑", "Can The Smallest Kingdom Come Back? 👀",
          "Plague, War, Golden Age – Does Your Color Survive? 🏰", "6 Colors, 1 New Island – Choose Fast 🏝️", "Who Wears The Crown In Year 1000? 👑", "Fair Start, Brutal Ending – Pick A Color ⚔️", "Your Color Gets 1/6 Of The Island – Enough? 🗺️",
          "One Great General Changes Everything ⚔️ Pick A Color", "Which Kingdom Falls, Which One Rises? 🏰", "Pick A Color And Watch The Crown 👑", "New Island, 6 Kingdoms – Who Takes It All? 🏝️", "Is Your Color Out Before Year 1000? 😬", "The Leader Is Never Safe – Pick A Color 👀",
          "Everyone Starts Equal. Who Ends On Top? 👑", "6 Equal Kingdoms Go To War – Pick Yours ⚔️", "How Long Does Your Kingdom Last? ⏳", "Last Minute Takeover? Pick A Color 🗺️", "Who Survives 1,000 Years? Pick A Color 🛡️", "One Plague Can End It All – Pick A Color 💀", "From 17% To The Whole Island? 🗺️", "Which Color Would You Bet On? 🤔", "Can Your Color Outlast The Others? ⚔️", "Golden Age Or Civil War? Pick A Color 🎲", "Guess The King Of Year 1000 👑", "Your Color Is Surrounded – Can It Win? 😬", "The Map Flips In The Last Seconds 😱", "Pick A Color Before Year 100 ⏳", "Which Border Breaks First? 🧱", "6 Colors. 1 Throne. 1,000 Years. 👑", "Does The Biggest Kingdom Always Win? 🤔", "Rise, Fall, Comeback – Pick A Color 🔥", "Only A Few Colors Make It To The End 😮", "Pick Your Banner – The War Starts Now 🚩", "Can Purple Do It? Pick Your Color 💜", "Which Kingdom Is Next To Fall? 👀", "History Repeats? New Island, New War 🏝️", "Choose A Side Before The First War ⚔️", "Every Century Changes The Map 🗺️", "Small Army, Big Luck? Pick A Color 🍀", "Who Rules After 1,000 Years Of War? 🏰", "Is Your Color A Winner Or A Memory? 😅", "Predict The Last Kingdom Standing 🏆"]

TITLES += ["Whose Borders Hold The Longest? 🛡️", "Equal Land On Day 1 – Then War ⚔️", "Pick A Kingdom, Keep It For 1,000 Years 👑", "Which Color Swallows The Island? 🌊", "One Plague Can Ruin Your Pick 💀", "The Quiet Kingdom In The Corner… 👀", "Who Wears The Crown In Year 1000? 👑", "Golden Age Or Civil War? Pick A Color 🎲", "Your Kingdom Has 5 Enemies – Good Luck ⚔️", "Land Grab: Which Color Grows Fastest? 📈", "Would Your Kingdom Last 1,000 Years? ⏳", "The Leader At Year 500 Isn't Safe 😬"]  # 20.12.: 4/Tag

HOOK = False  # 21.12.2026 Test erste Sekunde (Nutzer: weggewischt 52 %): ruhiges Bild, Namen auf der Karte, Countdown, Rangliste erst ab 2,1 s
RUF = False  # neuer Schluss ab 02.01.2027 (frühere Folgen bleiben bitgleich)
def make(ep, out, preview=None):
    global HOOK, RUF; HOOK = bool(ep.get("hook")); RUF = ep.get("date", "") >= "2027-01-02"
    if preview is None: encode(Video(ep["n"]), out)
    d = ("6 fictional kingdoms start with exactly the same amount of land. Wars, plagues and golden ages decide who owns the island in year 1000. Pick your color in the first 2 seconds – did it win? Comment your color! 👇\n\n"
         "All worlds and kingdoms are fictional and randomly simulated by Pick A Kingdom.\n\n#shorts #simulation #mapsimulation #kingdoms #pickacolor")
    return {"title": TITLES[(ep["n"] + ep.get("tshift", 0)) % len(TITLES)] + " #shorts", "description": d, "tags": ["kingdom simulation", "map simulation", "pick a color", "fantasy map", "1000 years", "simulation"], "kids": "no"}


if __name__ == "__main__":
    import time; t0 = time.time(); v = Video(int(sys.argv[2])); s = v.s; print("Suche", round(time.time() - t0), "s,", v.tries, "Verlaeufe; Start", s["pc"][0].round(1), "Ende", s["pc"][-1].round(1)); print("Fuehrung", [(round(a / FPS, 1), v.nm[k]) for a, k in s["lead"]], "Aus", [(round(a / FPS, 1), v.nm[k]) for a, k, _ in s["dead"]], "Ereignisse", [(round(a / FPS, 1), e, v.nm[k]) for a, e, k in s["evs"]], "Sieger", v.nm[s["win"]], v.cn[s["win"]])
    if len(sys.argv) > 3:
        T = [float(x) for x in sys.argv[3].split(",")]
        for i in range(int(max(T) * FPS) + 1):
            if any(0 <= i / FPS - x < 1 / FPS - 1e-9 for x in T) or any(0 < x - i / FPS < .5 for x in T): fr = v.frame(i / FPS)
            if any(0 <= i / FPS - x < 1 / FPS - 1e-9 for x in T): cv2.imwrite(f"{sys.argv[1]}_{i / FPS:05.2f}.png", fr[..., ::-1])
    else:
        encode(v, sys.argv[1])
    print("gesamt", round(time.time() - t0), "s")
