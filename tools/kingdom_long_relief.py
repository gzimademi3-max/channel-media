"""Pick A Kingdom – langes Video im neuen Standard (19.12.2026, ~8:20): 12 Reiche, gleicher Start, Relief-Insel, fliessende Grenzen, 6 Kapitel, Verlaufsgrafik.
Regeln sind fuer alle Reiche gleich; gesucht wird nur ein Startwert mit spannendem Verlauf."""
import math, random, sys
import cv2, numpy as np
import glowkit as GK, longkit as LK, kingdom_relief as KR
from kingdom import SYL1, SYL2
from longkit import W, H, FPS
C = GK.C; K = 12; G, PX = 160, 6; MS = G * PX; MX, MY = 70, 66; PX0, PX1 = 1110, 1890
CN = ["Red", "Blue", "Green", "Yellow", "Purple", "Orange", "Teal", "Pink", "White", "Brown", "Navy", "Lime"]
COL = [(232, 58, 68), (60, 140, 255), (44, 184, 92), (250, 208, 48), (164, 84, 240), (250, 136, 36), (40, 206, 206), (250, 110, 186), (232, 236, 242), (146, 92, 54), (44, 62, 168), (186, 244, 84)]
HOOK, PICK, CH = 5.0, 15.0, 78.0; NAMES = ["LAND GRAB", "FIRST WARS", "OLD RIVALS", "THE GREAT COLLAPSE", "KINGDOMS FALL", "THE LAST WAR"]; YEARS = [0, 150, 300, 500, 700, 850, 1000]
TEND = PICK + 6 * CH; DUR = TEND + 17; SIM = int(6 * CH * FPS); WH, GOLD, MUT, RED = (255, 255, 255), (255, 214, 84), (172, 186, 216), (255, 110, 104)
EV = {"PLAGUE": (.38, .75), "CIVIL WAR": (.45, .8), "GOLDEN AGE": (1.8, 1.15), "GREAT GENERAL": (2.1, 1.3)}; GAP = 8; FLOW = 22    # alle 8 Bilder ein Feldzug, der ueber 22 Bilder fliesst

def year(fi):
    u = min(5.99999, max(0, fi / (CH * FPS))); i = int(u); return YEARS[i] + (YEARS[i + 1] - YEARS[i]) * (u - i) if fi < SIM else 1000


def start(isl, rng):
    X, Y = isl.xs, isl.ys; P = [int(rng.integers(isl.n))]
    for _ in range(K - 1): d = np.min([(X - X[p]) ** 2 + (Y - Y[p]) ** 2 for p in P], 0); P.append(int(np.argmax(d * rng.uniform(.75, 1, isl.n))))
    w = np.zeros(K); nz = np.stack([KR.vnoise(rng, 14)[Y, X] for _ in range(K)], 1) * 260; d = np.stack([(X - X[p]) ** 2 + (Y - Y[p]) ** 2 for p in P], 1) + nz
    for i in range(420): own = np.argmin(d + w, 1); c = np.bincount(own, minlength=K); w += (c - isl.n / K) * (.8 if i < 260 else .22)
    return own.astype(np.int8)


def simulate(isl, seed, rec=False):
    rng = np.random.default_rng(seed); own = start(isl, rng); own0 = own.copy(); cnt = np.bincount(own, minlength=K).astype(float); X, Y = isl.xs.astype(np.float32), isl.ys.astype(np.float32); nz = [KR.vnoise(rng, 26)[isl.ys, isl.xs] * 120 for _ in range(8)]
    N = SIM // GAP; hist = np.zeros((N + 1, K), np.float32); hist[0] = cnt; mood = np.ones((K, 2)); until = np.zeros(K); evs, dead, moves = [], [], []; evt = sorted([rng.uniform(a, a + .03) for a in (.07, .13, .20, .27, .34, .41, .47, .58, .65, .72, .79, .86, .92)] + [rng.uniform(.52, .55)])
    for f in range(1, N + 1):
        pr = f / N
        if evt and pr >= evt[0]:
            e = evt.pop(0); al = np.nonzero(cnt > 0)[0]
            if .515 < e < .555: k = int(np.argmax(cnt)); kind = ["PLAGUE", "CIVIL WAR"][int(rng.integers(2))]      # grosser Zusammenbruch trifft immer den Fuehrenden
            else: k = int(rng.choice(al)); kind = list(EV)[int(rng.integers(4))]
            mood[k] = EV[kind]; until[k] = f + (75 if .515 < e < .555 else 52); evs.append((f * GAP, kind, k))
        mood[until < f] = 1; a, b = own[isl.ea], own[isl.eb]; q = np.nonzero(a != b)[0]
        if not len(q): hist[f] = cnt; continue
        s = (np.maximum(cnt, 1) / (isl.n / K)) ** (-.75 + .75 * pr) * mood[:, 0]; pa, pb = s[a[q]], s[b[q]]; cs = np.cumsum(np.concatenate([pa, pb])); j = min(int(np.searchsorted(cs, rng.random() * cs[-1])), 2 * len(q) - 1); i = q[j % len(q)]; src, tgt = (isl.ea[i], isl.eb[i]) if j < len(q) else (isl.eb[i], isl.ea[i]); at, df = int(own[src]), int(own[tgt])
        m = int((30 + 95 * pr ** 1.2) * rng.uniform(.6, 1.5) * mood[at, 1]); cand = np.nonzero(own == df)[0]; d = (X[cand] - X[tgt]) ** 2 + (Y[cand] - Y[tgt]) ** 2 + nz[int(rng.integers(8))][cand]
        pick = cand[np.argsort(d)] if len(cand) <= m * 1.25 else (lambda z: z[np.argsort(d[np.isin(cand, z)])] if 0 else z)(cand[np.argsort(d)[:m]]); own[pick] = at; cnt[at] += len(pick); cnt[df] -= len(pick)
        if rec: moves.append((f * GAP, pick, at))
        if cnt[df] <= 0: dead.append((f * GAP, df, at))
        hist[f] = cnt
    pc = hist / isl.n * 100; raw = pc.argmax(1); lead = []; cur = int(raw[4])
    for f in range(5, N - 12):
        k = int(raw[f])
        if k != cur and (raw[f:f + 12] == k).all(): lead.append((f * GAP, k)); cur = k
    return dict(pc=pc, evs=evs, dead=dead, lead=lead, win=int(raw[-1]), seed=seed, own0=own0, moves=moves)


def score(s):
    p = np.sort(s["pc"], 1)[:, ::-1]; N = len(p) - 1; D, L = s["dead"], s["lead"]; gl = p[-1, 0] - p[-1, 1]
    if not 5 <= len(D) <= 9 or D[0][0] < SIM * .22 or len(L) < 4 or not 3 <= gl <= 30: return None
    last = L[-1][0] / SIM; early = sum(d[0] < SIM * .5 for d in D)
    if last < .72: return None
    return 8 * last + .5 * min(len(L), 12) + .7 * len({k for _, k in L}) - .12 * (p[int(N * .85), 0] - p[int(N * .85), 1]) - .4 * max(0, early - 4) + .15 * (100 / K - s["pc"][:int(N * .7), s["win"]].min())


def _try(a): s = simulate(ISL(a[0]), a[1]); return score(s), s["seed"]

def island(seed): return next(q for q in (KR.Island(seed % 9973 + 301 + 10007 * z) for z in range(60)) if q.ys.min() > 4 and q.xs.min() > 4 and q.ys.max() < G - 5 and q.xs.max() < G - 5 and (q.ys <= q.ys.min() + 1).sum() < 34 and (q.xs <= q.xs.min() + 1).sum() < 34 and (q.ys >= q.ys.max() - 1).sum() < 34 and (q.xs >= q.xs.max() - 1).sum() < 34)
_isl = {}
def ISL(seed):
    if seed not in _isl: _isl[seed] = island(seed)
    return _isl[seed]

class Video:
    def __init__(self, seed):
        self.seed = seed; isl = ISL(seed); self.isl = isl; best = None
        pool = LK.pool()
        for i, (q, sd) in enumerate(pool.imap(_try, [(seed, seed * 1009 + i) for i in range(700)], 5)):     # auf beiden Kernen, Reihenfolge bleibt
            if q is not None and (best is None or q > best[0]): best = (q, sd)
            if best and i >= 260: break
        pool.terminate()
        if not best: raise SystemExit("kein passender Verlauf")
        s = self.s = simulate(isl, best[1], True); print("Punkte", round(best[0], 2), "Versuche", i + 1, flush=True); rg = random.Random(seed); ix = list(range(K)); rg.shuffle(ix); self.cn = [CN[i] for i in ix]; self.col = [COL[i] for i in ix]; nm = []
        while len(nm) < K:
            w = rg.choice(SYL1) + rg.choice(SYL2)
            if w not in nm and len(w) <= 8 and w[:3] not in [q[:3] for q in nm]: nm.append(w)
        self.nm = [x.upper() for x in nm]
        # fliessende Feldzuege: jede Zelle bekommt ihr Umschlagbild, nie vor dem vorigen Umschlag derselben Zelle
        last = np.zeros(isl.n, int); F, CE, TO = [], [], []
        for f, cells, to in s["moves"]: t = np.minimum(SIM, np.maximum(f + (np.arange(len(cells)) * FLOW // max(1, len(cells))), last[cells] + 1)); last[cells] = t; F.append(t); CE.append(cells); TO.append(np.full(len(cells), to))
        F, CE, TO = map(np.concatenate, (F, CE, TO)); o = np.argsort(F, kind="stable"); self.F, self.CE, self.TO = F[o], CE[o], TO[o]; self.ptr = np.searchsorted(self.F, np.arange(SIM + 2))
        own = s["own0"].copy(); P = np.zeros((SIM + 1, K), np.int32); cnt = np.bincount(own, minlength=K); P[0] = cnt
        for f in range(1, SIM + 1):
            a, b = self.ptr[f], self.ptr[f + 1]
            if b > a: c, t = self.CE[a:b], self.TO[a:b]; cnt = cnt - np.bincount(own[c], minlength=K) + np.bincount(t, minlength=K); own[c] = t
            P[f] = cnt
        self.pc = P / isl.n * 100; self.win = int(self.pc[-1].argmax()); self.dead = {}
        for k in range(K):
            z = np.nonzero(P[:, k] == 0)[0]
            if len(z): self.dead[k] = int(z[0])
        # Rangfolge traege
        self.rk = np.zeros((SIM + 1, K), np.int8); cur = list(np.argsort(-self.pc[0], kind="stable"))
        for f in range(SIM + 1):
            q = self.pc[f]
            for _ in range(3):
                for j in range(K - 1):
                    a, b = cur[j], cur[j + 1]
                    if q[b] > q[a] + (.35 if q[a] > 0 else 0): cur[j], cur[j + 1] = b, a
            self.rk[f, cur] = np.arange(K)
        self.rk[-1, np.argsort(-self.pc[-1])] = np.arange(K); yr = np.array([year(f) for f in range(SIM + 1)]); ld = self.pc.argmax(1); dy = np.diff(yr, append=1000); self.ly = [float(dy[ld == k].sum()) for k in range(K)]; self.mx = [(self.pc[:, k].max(), yr[self.pc[:, k].argmax()]) for k in range(K)]; self.look(); self.seek(0)

    def look(self):
        n = self.seed; s0, s1, sh = KR.SEA[n % 4]; L = self.isl.land.astype(np.float32); up = lambda a: cv2.resize(a, (MS, MS), interpolation=cv2.INTER_CUBIC); lm = up(cv2.GaussianBlur(L, (0, 0), .9)); self.mask = np.clip((lm - .5) * 9 + .5, 0, 1)[..., None]; bg = LK.background(s0, s1, .32, .5).astype(np.float32); big = np.zeros((H, W), np.float32); big[MY:MY + MS, MX:MX + MS] = lm
        for sg, a in ((70, .30), (34, .34), (15, .42)): q = np.clip(cv2.GaussianBlur(big, (0, 0), sg) * 1.25, 0, 1)[..., None] * a; bg = bg * (1 - q) + np.array(sh, np.float32) * q
        ring = np.clip(cv2.GaussianBlur(cv2.dilate(big, np.ones((15, 15))), (0, 0), 1.6), 0, 1)[..., None]; bg = bg * (1 - ring) + np.array((240, 222, 176), np.float32) * ring; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); wv = (np.sin(yy / 13 + 5 * np.sin(xx / 170) + 3 * np.sin(xx / 61 + yy / 200)) > .965).astype(np.float32)[..., None] * (1 - np.clip(cv2.GaussianBlur(big, (0, 0), 6) * 4, 0, 1)[..., None]); f = np.clip(bg + 9 * wv, 0, 255).astype(np.uint8); GK.panel(f, PX0 - 20, 24, PX1 + 10, H - 24, 36, .40); self.bg = f
        el = up(cv2.GaussianBlur(self.isl.e.astype(np.float32), (0, 0), 1.6)); rng = np.random.default_rng(n); el = el + .05 * cv2.GaussianBlur(up(cv2.resize(rng.random((90, 90)).astype(np.float32), (G, G))), (0, 0), 5); g = -(cv2.Sobel(el, cv2.CV_32F, 1, 0, ksize=5) + cv2.Sobel(el, cv2.CV_32F, 0, 1, ksize=5)); g /= np.percentile(np.abs(g), 97); dist = cv2.distanceTransform((lm > .5).astype(np.uint8), cv2.DIST_L2, 5); self.shade = np.clip(1 + .17 * np.clip(g, -1.4, 1.4) - .20 * np.exp(-dist / 7), .62, 1.25)[..., None]
        self.sea = self.bg[MY:MY + MS, MX:MX + MS].astype(np.float32); rg = random.Random(n); cs = [self.col[self.win], (255, 226, 120), WH]; self.conf = [(w, rg.uniform(200, 1700), rg.uniform(250, 700), rg.uniform(-600, 600), rg.uniform(-900, -100), cs[j % 3], rg.uniform(1, 2), 8) for w in (.2, 1, 2, 3.2) for j in range(110)]
        # Verlaufsgrafik (gestapelte Flaechen) einmal fertig zeichnen
        self.gx, self.gy, self.gw, self.gh = PX0 + 10, 896, PX1 - PX0 - 30, 128; cum = np.cumsum(self.pc, 1); im = np.zeros((self.gh, self.gw, 3), np.uint8); ys = (np.arange(self.gh) + .5) / self.gh * 100
        for x in range(self.gw): f = self.y2f(1000 * x / (self.gw - 1)); im[:, x] = np.array(self.col, np.uint8)[np.minimum(K - 1, np.searchsorted(cum[f], ys))]
        self.chart = im

    def y2f(self, y): i = min(5, int(np.searchsorted(YEARS, y, "right")) - 1); return min(SIM, int((i + (y - YEARS[i]) / (YEARS[i + 1] - YEARS[i])) * CH * FPS))

    # ---- Karte: nur geaenderte Bereiche neu rechnen
    def setmap(self, fi):
        own = self.s["own0"].copy(); b = self.ptr[min(SIM, fi) + 1]; own[self.CE[:b]] = self.TO[:b]; self.own = own; self.fi = fi; self.g = np.full((G, G), -1, np.int8); self.g[self.isl.land] = own; self.rgb = np.zeros((MS, MS, 3), np.uint8); self.paint(0, G, 0, G); self.flash = np.zeros((G, G), np.float32)

    def paint(self, y0, y1, x0, x1):
        M = 5; a0, a1, b0, b1 = max(0, y0 - M), min(G, y1 + M), max(0, x0 - M), min(G, x1 + M); A0, A1, B0, B1 = max(0, a0 - M), min(G, a1 + M), max(0, b0 - M), min(G, b1 + M); sub = self.g[A0:A1, B0:B1]; ks = [k for k in np.unique(sub) if k >= 0]
        if not ks: return
        S = np.stack([cv2.resize(cv2.GaussianBlur((sub == k).astype(np.float32), (0, 0), 1.1), None, fx=PX, fy=PX, interpolation=cv2.INTER_LINEAR) for k in ks], 2); lab = np.array(ks, np.uint8)[S.argmax(2)]; k3 = np.ones((3, 3), np.uint8); ed = (cv2.dilate(lab, k3) != cv2.erode(lab, k3)).astype(np.float32); ea = np.clip(cv2.GaussianBlur(ed, (0, 0), 1.1) * 1.25, 0, .85)[..., None]
        sl = (slice((a0 - A0) * PX, (a1 - A0) * PX), slice((b0 - B0) * PX, (b1 - B0) * PX)); t = (slice(a0 * PX, a1 * PX), slice(b0 * PX, b1 * PX)); c = np.array(self.col, np.float32)[lab[sl]] * self.shade[t]; e = ea[sl]; c = c * (1 - e) + np.array((22, 22, 34), np.float32) * e; m = self.mask[t]; self.rgb[t] = np.clip(self.sea[t] * (1 - m) + np.clip(c, 0, 255) * m, 0, 255).astype(np.uint8)

    def step(self, fi):
        if fi < self.fi or fi > self.fi + 5: self.setmap(fi); return
        a, b = self.ptr[self.fi + 1], self.ptr[fi + 1]; self.flash *= .90 ** (fi - self.fi); self.fi = fi
        if b > a:
            c = self.CE[a:b]; self.own[c] = self.TO[a:b]; y, x = self.isl.ys[c], self.isl.xs[c]; self.g[y, x] = self.TO[a:b]; self.flash[y, x] = 1; n, lab = cv2.connectedComponents(cv2.dilate((self.flash > .999).astype(np.uint8), np.ones((9, 9), np.uint8))); ids = lab[y, x]
            for q in np.unique(ids): z = ids == q; self.paint(y[z].min(), y[z].max() + 1, x[z].min(), x[z].max() + 1)

    def seek(self, n):
        self.pos, self.yp = {}, None; t = max(0, n / FPS - 1.2); self.setmap(self.simf(t))
        for i in range(max(0, n - 36), n): self.frame(i / FPS)

    def simf(self, t): return self.y2f(560) if t < HOOK else 0 if t < PICK else min(SIM, int((t - PICK) * FPS))
    def put(self, f, s, size, col, cx, cy, st=6, a=1.0, sc=1.0, maxw=1000): GK.put(f, s, size, col, cy, st, a, sc, cx, maxw)
    def crown(self, f, x, y, r): KR.Video.crown(self, f, x, y, r)

    def frame(self, t):
        fi = self.simf(t); self.step(fi); f = self.bg.copy(); m = f[MY:MY + MS, MX:MX + MS]; m[:] = self.rgb; pc = self.pc[fi]; cx = MX + MS / 2; won = t >= TEND; run = PICK <= t < TEND; yr = year(fi) if fi < SIM else 1000
        if self.flash.max() > .05: fl = cv2.resize((self.flash * 105).astype(np.uint8), (MS, MS), interpolation=cv2.INTER_LINEAR); m[:] = cv2.add(m, cv2.merge([fl] * 3))
        if t >= HOOK and not won: self.labels(f, pc, fi)
        self.side(f, t, fi, pc, yr)
        if t < HOOK:
            self.put(f, "YEAR 560", 120, WH, cx, 110, 8, maxw=900); e = C.ease_out(min(1, .6 + t * 2)); self.put(f, "12 KINGDOMS AT WAR.", 84, WH, cx, 470, 8, e, e, maxw=930); self.put(f, "ONLY ONE CAN WIN.", 92, GOLD, cx, 575, 8, C.clamp((t - .9) * 4), maxw=930); self.put(f, "Back to year 0…", 62, WH, cx, 690, 6, C.clamp((t - 2.8) * 4))
        elif t < PICK:
            u = t - HOOK; self.put(f, "PICK YOUR COLOR!", 118, WH, cx, 110, 8, 1, 1 + .025 * math.sin(t * 7), maxw=940); self.put(f, "All 12 start exactly the same size", 50, GOLD, cx, 1010, 6, C.clamp((u - .8) * 3)); n = max(1, math.ceil(PICK - t))
            if n <= 3: self.put(f, str(n), 330, GOLD, cx, 540, 12, .95, 1 + .25 * ((PICK - t) % 1))
        elif run: self.news(f, t, fi, yr, cx)
        else: self.end(f, t - TEND)
        return f

    def labels(self, f, pc, fi):
        rk = self.rk[fi]; used = []
        for k in np.argsort(rk):
            if pc[k] < 3.2: continue
            m = (self.g == k).astype(np.uint8); m[0] = m[-1] = 0; d = cv2.GaussianBlur(cv2.distanceTransform(m, cv2.DIST_L2, 3), (0, 0), 3); cy, cx = np.unravel_index(int(d.argmax()), d.shape); q = self.pos.setdefault(k, [cx, cy]); q[0] += (cx - q[0]) * .06; q[1] += (cy - q[1]) * .06; x, y = MX + q[0] * PX, MY + q[1] * PX; z = int(C.clamp((pc[k] - 3) / 30) * 34 + 26) // 4 * 4; w = GK.text(self.nm[k], z, WH, 4).shape[1] / 2; x = min(max(x, 34 + w), MX + MS + 14 - w)
            if any(abs(x - a) < (w + b) * .86 and abs(y - c) < (z + e) * .62 for a, c, b, e in used): continue
            used.append((x, y, w, z)); self.put(f, self.nm[k], z, WH, x, y, 4)
            if rk[k] == 0: self.crown(f, x, y - z * .95, z * .5)

    def side(self, f, t, fi, pc, yr):
        x0, x1 = PX0 + 10, PX1 - 20; self.put(f, "RANKING" if t < PICK else f"YEAR {int(yr)}", 92, GOLD if t < PICK else WH, (x0 + x1) / 2, 88, 6, maxw=740); cv2.line(f, (x0 + 8, 148), (x1 - 8, 148), (70, 78, 110), 12, cv2.LINE_AA)
        if t >= PICK: cv2.line(f, (x0 + 8, 148), (x0 + 8 + int((x1 - x0 - 16) * yr / 1000), 148), GOLD, 12, cv2.LINE_AA)
        tg = self.rk[fi].astype(float); self.yp = tg.copy() if self.yp is None else self.yp + (tg - self.yp) * .16; mx = max(18, pc.max())
        for k in np.argsort(-self.yp):
            y = int(172 + self.yp[k] * 57); out = pc[k] <= 0; cv2.rectangle(f, (x0, y), (x1, y + 50), (13, 17, 30), -1); w = int((x1 - x0) * .99 * pc[k] / mx)
            if w > 30: R = f[y:y + 50, x0:x0 + w]; GK.tint(R, .35, self.col[k], .55)
            a = .35 if out else 1; cv2.rectangle(f, (x0 + 10, y + 9), (x0 + 42, y + 41), GK.ints(GK.mix((20, 22, 36), self.col[k], a)), -1, cv2.LINE_AA); cv2.rectangle(f, (x0 + 10, y + 9), (x0 + 42, y + 41), (235, 238, 250) if not out else (90, 92, 110), 2, cv2.LINE_AA)
            s = self.nm[k]; LK.left(f, s, 36, WH, x0 + 58, y + 25, 4, a, 300); LK.left(f, self.cn[k], 28, (214, 222, 240), x0 + 300, y + 25, 3, a, 200); LK.right(f, "OUT" if out else f"{pc[k]:.0f}%", 38, RED if out else WH, x1 - 14, y + 25, 4)
        # Verlauf
        LK.left(f, "LAND OVER TIME", 24, MUT, x0 + 4, 874, 2); gx, gy, gw, gh = self.gx, self.gy, self.gw, self.gh; f[gy:gy + gh, gx:gx + gw] = (26, 30, 48)
        if t >= PICK: n = max(2, int(gw * yr / 1000)); f[gy:gy + gh, gx:gx + n] = self.chart[:, :n]; cv2.line(f, (gx + n, gy - 4), (gx + n, gy + gh + 4), WH, 3, cv2.LINE_AA)

    def news(self, f, t, fi, yr, cx):
        u = t - PICK; c = int(u // CH); lt = u - c * CH; msg = None
        LK.left(f, f"CHAPTER {c + 1}/6  ·  {NAMES[c]}", 38, WH, 40, 40, 4, 1, 900)
        for a, k in self.s["lead"]:
            if 0 <= fi - a < 84: msg = (fi - a, f"NEW LEADER: {self.nm[k]}", k, 0)
        for a, kind, k in self.s["evs"]:
            if 0 <= fi - a < 130: msg = (fi - a, f"{kind} IN {self.nm[k]}" if kind != "GREAT GENERAL" else f"{self.nm[k]} HAS A GREAT GENERAL", k, 0)
        for k, a in self.dead.items():
            if 0 <= fi - a < 105: msg = (fi - a, f"{self.nm[k]} IS OUT!", k, 1)
        if lt < 3.4:
            e = C.ease_out(min(1, lt / .35)) * C.clamp((3.4 - lt) / .4); self.band(f, 420, 640, .62 * e); self.put(f, f"CHAPTER {c + 1}", 56, GOLD, cx, 462, 5, e); self.put(f, NAMES[c], 104, WH, cx, 540, 8, e, 1.12 - .12 * C.ease_out(min(1, lt / .4)), maxw=920); self.put(f, f"Years {YEARS[c]} – {YEARS[c + 1]}", 46, MUT, cx, 612, 4, e)
        elif msg:
            a, s, k, o = msg; n = 105 if o else 110; e = C.ease_out(min(1, a / 9)); col = GK.mix(self.col[k], WH, .35) if not o else RED; self.band(f, 962, 1052, .72 * e); self.put(f, s, 66, GK.ints(col), cx, 1008, 6, e, 1.2 - .2 * e, maxw=930)
            if o and a < 10: f[MY:MY + MS, MX:MX + MS] = cv2.add(f[MY:MY + MS, MX:MX + MS], np.full((MS, MS, 3), int(60 * (1 - a / 10)), np.uint8))
        elif c in (2, 4) and 38 < lt < 45: self.band(f, 962, 1052, .72); self.put(f, "Is your color still alive? Comment it!", 56, GOLD, cx, 1008, 5, 1, 1 + .012 * math.sin(t * 6), maxw=920)
        elif u > 6 * CH - 12: self.put(f, f"{max(1, math.ceil(6 * CH - u))}", 150, GOLD, cx, 985, 9, 1, 1 + .18 * ((6 * CH - u) % 1))

    def band(self, f, y0, y1, a): R = f[y0:y1, 30:MX + MS + 20]; GK.tint(R, 1 - a, (10, 12, 24), a)

    def end(self, f, t):
        w = self.win; cx = MX + MS / 2; e = C.ease_out(min(1, t / .4)); self.band(f, 300, 830, .80 * e); self.crown(f, cx, 366, 58 * e + 1)
        for t0, x, y, vx, vy, c, life, sz in self.conf:
            d = t - t0
            if 0 <= d < life: cv2.circle(f, (int(x + vx * d), int(y + vy * d + 500 * d * d)), int(sz * (1 - .5 * d / life)), GK.ints(c), -1, cv2.LINE_AA)
        self.put(f, f"{self.nm[w]} WINS!", 132, GK.ints(GK.mix(self.col[w], WH, .25)), cx, 480, 9, e, .7 + .3 * e, maxw=920); self.put(f, f"{self.cn[w]}  ·  {self.pc[-1][w]:.0f}% of the island", 58, WH, cx, 580, 5, e); b = max(range(K), key=lambda k: self.mx[k][0]); l = max(range(K), key=lambda k: self.ly[k])
        for j, s in enumerate((f"Biggest empire: {self.nm[b]}, {self.mx[b][0]:.0f}% in year {int(self.mx[b][1])}", f"Longest on top: {self.nm[l]}, {self.ly[l]:.0f} years", f"Lead changes: {len(self.s['lead'])}   ·   Kingdoms fallen: {len(self.dead)}")): self.put(f, s, 42, MUT, cx, 660 + j * 56, 4, C.clamp((t - 1.6 - .5 * j) * 3), maxw=930)
        self.put(f, "Did your color win? Comment it!", 62, GOLD, cx, 985, 6, C.clamp((t - 4) * 3), 1 + .012 * math.sin(t * 5), maxw=940)

    def audio(self, path):
        S = LK.sound(DUR, self.seed); n = GK.note; S.groove(0, PICK, 92, .6)
        for q in range(6): t0 = PICK + q * CH; S.groove(t0 + .2, t0 + CH - .5, [92, 98, 104, 100, 112, 124][q], [.5, .55, .6, .6, .65, .75][q], [1, .891, 1.122, .944, 1, 1.189][q]); [S.bell(t0 + z * .1, n(z * 2), 1.2, .18, (z - 1.5) / 3) for z in range(4)]; S.thump(t0, .6)
        gr = np.diff(self.pc[::FPS // 2], axis=0)                              # wer gerade am meisten erobert, spielt seine Note
        for j, g in enumerate(gr):
            k = int(g.argmax())
            if g[k] > .12: S.bell(PICK + j / 2, n(k % 10, 220), .5, .035 + min(.06, g[k] * .05), (k - 5.5) / 7, .6)
        for a, k in self.s["lead"]: [S.bell(PICK + a / FPS + z * .08, n(k % 5 + z * 2 + 2), .8, .15) for z in range(3)]
        for a, kind, k in self.s["evs"]: [S.bell(PICK + a / FPS + z * .1, x, 1.0, .13) for z, x in enumerate((440, 587.3, 880) if kind in ("GOLDEN AGE", "GREAT GENERAL") else (440, 415.3, 311.1))]
        for k, a in self.dead.items(): S.down(PICK + a / FPS, .26); S.thump(PICK + a / FPS, .6)
        for z in range(10): S.bell(TEND - 10 + z, 660, .15, .10)
        S.thump(TEND, .8); S.fanfare(TEND); S.groove(TEND + 1.2, DUR - 1, 92, .5); LK.save(S, path)

    dur = DUR
    def thumbnail(self, out):
        self.setmap(self.y2f(430)); f = self.bg.copy(); f[:] = cv2.addWeighted(LK.background((20, 40, 80), (6, 10, 24)), 1, f, 0, 0); m = cv2.resize(self.rgb, (1080, 1080)); a = cv2.resize(cv2.dilate(self.mask[..., 0], np.ones((13, 13))), (1080, 1080))[..., None]; R = f[:, 840:1920]; R[:] = (R * (1 - a) + m * a).astype(np.uint8)
        self.put(f, "PICK 1", 270, WH, 430, 350, 14, maxw=800); self.put(f, "1,000 YEARS", 150, GOLD, 430, 570, 11, maxw=800)
        for i in range(K): x = 70 + (i % 6) * 122; y = 700 + (i // 6) * 122; cv2.rectangle(f, (x, y), (x + 100, y + 100), self.col[i], -1); cv2.rectangle(f, (x, y), (x + 100, y + 100), WH, 5, cv2.LINE_AA)
        cv2.imwrite(out, cv2.resize(f, (1280, 720), interpolation=cv2.INTER_AREA)[..., ::-1])


def meta(v):
    ts = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"; ch = "\n".join(f"{ts(PICK + i * CH)} Years {YEARS[i]}–{YEARS[i + 1]}: {NAMES[i].title()}" for i in range(6))
    d = ("12 fictional kingdoms start with exactly the same amount of land on one island. 1,000 years of wars, plagues and golden ages decide who owns it in year 1000.\nPick your color before the war starts and comment it! Did your kingdom survive?\n\n"
         f"0:00 Pick your color\n{ch}\n{ts(TEND)} The winner & stats\n\nAll kingdoms, names and events are fictional – a random computer simulation made by Pick A Kingdom. New kingdom wars every day.\n\n#mapsimulation #pickacolor #simulation")
    return {"title": "12 Kingdoms, 1 Island, 1,000 Years – Pick Your Color", "description": d, "tags": ["kingdom simulation", "map simulation", "pick a color", "1000 years", "fantasy map", "simulation"], "kids": "no", "winner": f"{v.nm[v.win]} ({v.cn[v.win]})"}

def render(out, seed): v = Video(seed); LK.render(v, out); v.thumbnail(out.replace(".mp4", "_thumb.png")); return v

if __name__ == "__main__": LK.render(Video(int(sys.argv[2])), sys.argv[1])
