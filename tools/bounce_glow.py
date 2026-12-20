"""The Bounce Lab – Leucht-Stil (Probe 19.12.2026), Modus "escape".
Ehrliche Physik: Der Ball kommt NUR durch die Lücke weiter. Es wird ein Startwert gesucht, bei dem die Spannung stimmt (kein Tricksen im Ablauf)."""
import glowkit as GKF
import math, os, random, subprocess, sys, wave
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
W, H, FPS, DUR = 1080, 1920, 30, 20.0
CX, CY, RMAX, RMIN, BR, TH = 540, 925, 462, 118, 17, 13
SUB = 10; DT = 1 / (FPS * SUB); T0 = .25
# (Hintergrund oben, unten, Ring innen, Ring mitte, Ring aussen) RGB
PAL = [((26, 8, 30), (8, 4, 14), (255, 236, 130), (255, 96, 70), (214, 40, 190)),     # Glut
       ((4, 24, 26), (3, 8, 14), (230, 255, 150), (40, 225, 160), (20, 130, 235)),     # Lagune
       ((30, 18, 4), (10, 6, 4), (255, 255, 235), (255, 190, 50), (240, 80, 30)),      # Gold
       ((14, 10, 40), (5, 4, 16), (255, 190, 235), (165, 110, 255), (60, 190, 255)),
       ((70, 12, 34), (18, 4, 14), (255, 220, 240), (255, 70, 130), (255, 150, 60)), ((8, 40, 96), (3, 8, 30), (220, 250, 255), (60, 200, 255), (90, 110, 255)),
       ((20, 62, 20), (4, 16, 8), (250, 255, 170), (130, 230, 60), (20, 190, 120)), ((74, 40, 8), (20, 10, 4), (255, 250, 200), (255, 140, 40), (255, 70, 90))]   # Violett
SCALE = [261.63, 293.66, 329.63, 392.0, 440.0]   # C-Dur-Pentatonik, steigt mit jedem Ring
note = lambda i: SCALE[i % 5] * 2 ** (i // 5)


def simulate(seed, k):
    r = random.Random(seed); rad = [RMIN + (RMAX - RMIN) * i / (k - 1) for i in range(k)]
    gap = [math.radians(r.uniform(64, 76) - 14 * i / (k - 1)) for i in range(k)]; a0 = [r.uniform(0, math.tau) for _ in range(k)]
    om = [(1 if i % 2 else -1) * r.uniform(.7, 1.35) for i in range(k)]
    x = y = 0.0; a = r.uniform(0, math.tau); vx, vy = 700 * math.cos(a), 700 * math.sin(a); g = 620.0; cur = 0
    path, fine, hits, brk = [], [], [], []; t = 0.0
    for f in range(int(DUR * FPS)):
        path.append((x, y, cur)); fine.append((x, y))
        for q_ in range(SUB):
            if q_ and q_ % 3 == 0: fine.append((x, y))
            t += DT
            if t < T0: continue
            vy += g * DT; x += vx * DT; y += vy * DT; d = math.hypot(x, y)
            if cur < k and d + BR >= rad[cur] - TH / 2:
                th = math.atan2(y, x) % math.tau; rel = (th - a0[cur] - om[cur] * t) % math.tau; m = math.asin(min(1, BR / max(d, 1))) * .75
                if m < rel < gap[cur] - m:
                    if d - BR > rad[cur] + TH / 2: brk.append((t, cur, x, y)); cur += 1
                else:
                    nx, ny = x / d, y / d; vn = vx * nx + vy * ny
                    if vn > 0:
                        vx -= 2 * vn * nx; vy -= 2 * vn * ny; tv = -vx * ny + vy * nx; kick = .42 * (om[cur] * 520 - .25 * tv); vx += -ny * kick; vy += nx * kick; sp = math.hypot(vx, vy); want = 1050 + 22 * cur; q = min(1.35, max(.8, want / sp))
                        vx *= q; vy *= q; hits.append((t, cur, x, y, min(1, vn / 900)))
                    lim = rad[cur] - TH / 2 - BR; x, y = nx * lim, ny * lim
    return dict(fine=fine, rad=rad, gap=gap, a0=a0, om=om, path=path, hits=hits, brk=brk, k=k)


def score(s):
    b = [q[0] for q in s["brk"]]
    if len(b) < s["k"]: return None
    waits = np.diff([T0] + b)
    if not 15.6 < b[-1] < 17.7 or waits.max() > 4.2 or b[0] > 1.6 or not 1.6 < waits[-1] < 4.0: return None
    an = np.array([math.atan2(h[3], h[2]) for h in s["hits"]]); spread = abs(np.mean(np.exp(1j * an))) + abs(np.mean(np.exp(2j * an)))   # Aufpralle rundum verteilt
    return float(1.2 * spread + np.std(waits[:-1]) + abs(waits[-1] - 2.6) * .4 + max(0, b[0] - .9))


def find(n, k):
    best = None
    for i in range(6000):
        s = simulate(n * 100003 + i, k); q = score(s)
        if q is not None and (best is None or q < best[0]): best = (q, i, s)
        if best and i > 1500: break
    if not best: raise SystemExit("kein passender Ablauf gefunden")
    return best[2]


def mixc(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


class Video:
    def __init__(self, n, k=None):
        k = k or rings(n); self.n = n; self.s = s = find(n, k); self.k = k; top, bot, c0, c1, c2 = PAL[GKF.farbe(n, len(PAL))]
        self.col = [mixc(c0, c1, 2 * u) if u < .5 else mixc(c1, c2, 2 * u - 1) for u in (i / (k - 1) for i in range(k))]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.clip(np.hypot(xx - CX, yy - CY) / 1150, 0, 1)[..., None]
        bg = np.array(top, np.float32) * (1 - d) + np.array(bot, np.float32) * d; bg += np.random.default_rng(1).uniform(-1.2, 1.2, (H, W, 1)); self.bg = np.clip(bg, 0, 255).astype(np.uint8)
        rg = random.Random(n); self.parts = []       # Funken + Ringsplitter: (t0, x, y, vx, vy, col, size, life)
        for t, c, x, y, v in s["hits"]:
            a = math.atan2(-y, -x)
            for _ in range(int(5 + 9 * v)): q = a + rg.uniform(-1.1, 1.1); sp = rg.uniform(120, 520) * (.5 + v); self.parts.append((t, x, y, sp * math.cos(q), sp * math.sin(q), self.col[min(c, k - 1)], rg.uniform(2, 4.5), rg.uniform(.25, .6)))
        self.sh = []                                  # gebogene Splitter
        for t, c, x, y in s["brk"]:
            g0 = s["a0"][c] + s["om"][c] * t + s["gap"][c]; arc = math.tau - s["gap"][c]; m = 9 + c
            for j in range(m):
                a = g0 + arc * (j + .5) / m; self.sh.append((t, s["rad"][c], a, arc / m * .78, rg.uniform(160, 420), rg.uniform(-1.6, 1.6), rg.uniform(.55, .95), self.col[c]))
        e = s["brk"][-1][0]                          # Finale: Leuchtstaub in allen Ringfarben
        for j in range(150): a = rg.uniform(0, math.tau); sp = rg.uniform(90, 900); self.parts.append((e + rg.uniform(0, .12), RMAX * .55 * math.cos(a), RMAX * .55 * math.sin(a), sp * math.cos(a), sp * math.sin(a) - 160, self.col[j % k], rg.uniform(3, 6), rg.uniform(1.2, 3.0)))
        for w in (1.0, 1.9, 2.7):
            x0, y0 = rg.uniform(-300, 300), rg.uniform(-520, -300)
            for j in range(46): a = rg.uniform(0, math.tau); sp = rg.uniform(120, 420); self.parts.append((e + w, x0, y0, sp * math.cos(a), sp * math.sin(a), self.col[int(w * 10 + j % 3) % k], 4, rg.uniform(.7, 1.3)))
        self.txt = {}

    def sprite(self, s, size, col, st=0, font=None):
        key = (s, size, col, st)
        if key not in self.txt: self.txt[key] = np.asarray(C.text_sprite(s, font or C.F_BLACK, size, col, st))
        return self.txt[key]

    def put(self, f, s, size, col, cy, st=0, a=1.0, sc=1.0, cx=W // 2):
        sp = self.sprite(s, size, col, st)
        if sc != 1: sp = cv2.resize(sp, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
        h, w = sp.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2); x0, y0 = max(0, x), max(0, y); sp = sp[y0 - y:H - y, x0 - x:W - x]; h, w = sp.shape[:2]
        al = sp[..., 3:].astype(np.float32) * (a / 255); R = f[y0:y0 + h, x0:x0 + w]; R[:] = (R * (1 - al) + sp[..., :3] * al).astype(np.uint8)

    def frame(self, t):
        s = self.s; fi = min(len(s["path"]) - 1, int(t * FPS)); bx, by, cur = s["path"][fi]; L = np.zeros((H * 2, W * 2, 3), np.uint8); SH = 4; F = 2 << SH   # 2x gezeichnet, dann verkleinert
        P = lambda x, y: (int(round((CX + x) * F)), int(round((CY + y) * F)))
        lasthit = {}
        for h in s["hits"]:
            if h[0] > t: break
            lasthit[h[1]] = h
        for i in range(cur, self.k):
            a = math.degrees(s["a0"][i] + s["om"][i] * t); gp = math.degrees(s["gap"][i]); fl = 0
            if i in lasthit: fl = math.exp(-(t - lasthit[i][0]) * 9)
            act = i == cur; col = mixc(self.col[i], (255, 255, 255), .75 * fl); dim = 1 if act else .74; col = tuple(v * dim for v in col); rr = s["rad"][i] + 7 * fl
            ang = np.radians(np.linspace(a + gp, a + 360, 260)); pl = np.stack([(CX + rr * np.cos(ang)) * F, (CY + rr * np.sin(ang)) * F], 1).round().astype(np.int32)
            cv2.polylines(L, [pl], False, col, 2 * (TH + (3 if act else 0)), cv2.LINE_AA, SH); cv2.polylines(L, [pl], False, mixc(col, (255, 255, 255), .5 if act else .22), 6, cv2.LINE_AA, SH)
        for t0, rad, a, w, sp, spin, life, col in self.sh:          # Splitter fliegen weg
            u = (t - t0) / life
            if 0 <= u < 1:
                dt = t - t0; r2 = rad + sp * dt * (1 - .35 * u); mx, my = r2 * math.cos(a), r2 * math.sin(a) + 420 * dt * dt; rot = a + spin * dt; q = np.linspace(-w / 2, w / 2, 8) * (1 - .6 * u) + rot
                pl = np.stack([(CX + mx + rad * (np.cos(q) - math.cos(rot))) * F, (CY + my + rad * (np.sin(q) - math.sin(rot))) * F], 1).round().astype(np.int32); cv2.polylines(L, [pl], False, tuple(v * (1 - u) for v in col), max(3, int(2 * TH * (1 - .5 * u))), cv2.LINE_AA, SH)
        bc = self.col[min(cur, self.k - 1)] if cur < self.k else (255, 255, 255)
        fj = 4 * fi; tr = s["fine"][max(0, fj - 48):fj + 1]; m = len(tr)  # Schweif
        if t < s["brk"][-1][0] + .6:
            for j in range(1, m):
                u = j / m; cv2.line(L, P(*tr[j - 1][:2]), P(*tr[j][:2]), tuple(v * (.08 + .8 * u * u) for v in bc), max(3, int(4 * BR * .95 * u ** .8)), cv2.LINE_AA, SH)
        for t0, x, y, vx, vy, col, sz, life in self.parts:
            u = (t - t0) / life
            if 0 <= u < 1:
                dt = t - t0; cv2.line(L, P(x + vx * dt * .9, y + vy * dt * .9 + 260 * dt * dt), P(x + vx * dt, y + vy * dt + 300 * dt * dt), tuple(v * (1 - u) for v in mixc(col, (255, 255, 255), .4)), max(2, int(sz * 2.8)), cv2.LINE_AA, SH)
        if abs(by) < 1400 and abs(bx) < 900: cv2.circle(L, P(bx, by), BR * F, tuple(int(v) for v in mixc(bc, (255, 255, 255), .55)), -1, cv2.LINE_AA, SH); cv2.circle(L, P(bx, by), int(BR * .62 * F), (255, 255, 255), -1, cv2.LINE_AA, SH)
        kick = 0.0; wave_ = None
        for tb, c, *_ in s["brk"]:
            if 0 <= t - tb < .5: kick = math.exp(-(t - tb) * 10) * (1.8 if c == self.k - 1 else 1); wave_ = (t - tb, c)
        if wave_ and wave_[0] < .45:
            u = wave_[0] / .45; cv2.circle(L, P(0, 0), int((s["rad"][wave_[1]] + 230 * u) * F), tuple(v * .55 * (1 - u) ** 2 for v in self.col[wave_[1]]), max(1, int(32 * (1 - u))), cv2.LINE_AA, SH)
        L = cv2.resize(L, (W, H), interpolation=cv2.INTER_AREA)
        sm = cv2.resize(L, (W // 4, H // 4), interpolation=cv2.INTER_AREA); g1 = cv2.GaussianBlur(sm, (0, 0), 3.2); g2 = cv2.GaussianBlur(sm, (0, 0), 15); gl = cv2.addWeighted(g1, .75, g2, 1.05 + .9 * min(1, kick), 0); f = cv2.add(self.bg, cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR)); f = cv2.add(f, L)
        z = 1 + .022 * min(1.6, kick); left = self.k - cur
        if left == 1: z += .035 * C.ease_io(C.clamp((t - s["brk"][-2][0]) / 1.2))
        if z > 1.0005: f = cv2.warpAffine(f, np.float32([[z, 0, CX * (1 - z)], [0, z, CY * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        W_ = (255, 255, 255); end = s["brk"][-1][0]; hot = tuple(int(v) for v in self.col[min(cur, self.k - 1)])
        if t < end:
            if left == 1: self.put(f, "LAST RING!", 118, hot, 262, 6, 1, 1 + .035 * math.sin(t * 11))
            else: self.put(f, "CAN 1 BALL ESCAPE", 82, W_, 215, 5); self.put(f, f"{self.k} RINGS?", 128, hot if t > .6 else tuple(int(v) for v in self.col[0]), 328, 6)
            tb = s["brk"][cur - 1][0] if cur else -9; self.put(f, "RINGS LEFT", 46, (235, 235, 245), 1448, 3); self.put(f, str(left), 150, hot, 1552, 6, 1, 1 + .45 * math.exp(-(t - tb) * 9))
        else:
            u = t - end; e = C.ease_out(min(1, u / .35)); self.put(f, "ESCAPED!", 190, tuple(int(v) for v in mixc(self.col[0], W_, .25)), 780, 8, e, .6 + .4 * e + .02 * math.sin(u * 7))
            if u > .55: self.put(f, f"{len(s['hits'])} BOUNCES", 92, W_, 950, 5, C.clamp((u - .55) * 4))
            if u > 1.15: self.put(f, "Was your guess right?", 62, (235, 235, 245), 1075, 4, C.clamp((u - 1.15) * 4))
        return f

    def audio(self, path, sr=44100):
        N = int(min(DUR, s0["brk"][-1][0] + 1.3) * sr) if (s0 := self.s) else 0; o = np.zeros((N + sr * 3, 2)); s = self.s; rg = np.random.default_rng(self.n)
        def add(t, w, pan=0.0):
            i = int(t * sr); o[i:i + len(w), 0] += w * math.cos((pan + 1) * math.pi / 4); o[i:i + len(w), 1] += w * math.sin((pan + 1) * math.pi / 4)
        def bell(f, d, v, hard=1.0):
            x = np.arange(int(d * sr)) / sr; return v * np.minimum(1, x / .002) * (np.sin(math.tau * f * x) * np.exp(-x * 5.5 / d) + .38 * hard * np.sin(math.tau * f * 3.93 * x) * np.exp(-x * 17 / d) + .14 * hard * np.sin(math.tau * f * 9.1 * x) * np.exp(-x * 36 / d))
        for j, (t, c, x, y, v) in enumerate(s["hits"]): add(t, bell(note(c + [0, 2, 1, 3][j % 4]), .55, .16 + .2 * v), .7 * x / RMAX)
        for t, c, x, y in s["brk"]:
            for m, z in enumerate((0, 2, 4)): add(t + m * .035, bell(note(c + 5 + z), .9, .2), (-.5, 0, .5)[m])
            q = np.arange(int(.28 * sr)) / sr; add(t, .5 * np.sin(math.tau * (52 * q + 9 * (1 - np.exp(-q * 22)))) * np.exp(-q * 13)); nz = rg.normal(size=int(.22 * sr)); nz = np.diff(nz, prepend=0); add(t, .05 * nz * np.exp(-np.arange(len(nz)) / sr * 20))
        e = s["brk"][-1][0]
        for m, z in enumerate((0, 3, 5, 8, 10, 13)): add(e + .1 + m * .075, bell(note(z), 2.2, .24), (m - 2.5) / 4)
        x = np.arange(N) / sr; pad = np.zeros(N)                                             # leiser Teppich, wird mit jedem Ring voller
        lev = np.interp(x, [0] + [b[0] for b in s["brk"]] + [DUR], [.25] + [.3 + .7 * (i + 1) / self.k for i in range(self.k)] + [0])
        for f in (65.4, 98.0, 130.8, 164.8, 196.0): pad += np.sin(math.tau * f * x + f) * (1 + .3 * np.sin(math.tau * .13 * x + f))
        o[:N] += (pad * lev * .018)[:, None]; o = o[:N]
        for d, g in ((.19, .2), (.31, .12)): k = int(d * sr); o[k:, 0] += g * o[:-k, 1]; o[k:, 1] += g * o[:-k, 0]   # Raum
        o = np.tanh(o * 1.5); o *= .93 / np.abs(o).max(); o[-int(.05 * sr):] *= np.linspace(1, 0, int(.05 * sr))[:, None]
        with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((o * 32767).astype(np.int16).tobytes())


def render(v, out):
    wav = out + ".wav"; v.audio(wav)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    D = min(DUR, v.s["brk"][-1][0] + 1.3)  # 20.12. Nutzer: harter Schnitt max ~1.3 s nach dem Ergebnis (Retention-Analyse)
    for i in range(int(D * FPS)): p.stdin.write(v.frame(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(out + ".tmp.mp4", out); os.remove(wav)


rings = lambda n: [12, 10, 14, 11, 13][n % 5]

def make(ep, out, preview=None):
    GKF.merke(ep)
    n = ep["n"]; k = rings(n)
    if preview is None: render(Video(n), out)
    T = [f"Can 1 Glowing Ball Escape {k} Rings? 🔥", f"{k} Neon Rings, 1 Way Out 🌀", f"Wait For The Last Ring… {k} To Break 😱", f"Will It Find All {k} Gaps? 🟡", f"How Many Bounces To Escape {k} Rings? 🔊", f"The Last Ring Is The Hardest – {k} To Go 😬",
         f"{k} Spinning Rings – Does It Get Out? 👀", f"Only Through The Gap: Can It Beat {k} Rings? 🌀", f"Guess The Bounces: 1 Ball vs {k} Rings 🔢", f"Escape The Glow – {k} Rings Left 🔥", f"Every Ring Plays A Higher Note 🔊 Can It Escape {k}?", f"Trapped In Neon: {k} Rings To Break 😮"]
    d = (f"One ball, {k} spinning rings, one gap in each – and it can only leave through the gap. How many bounces does it need? Guess in the comments 👇\n\nComputer physics simulation made by The Bounce Lab.\n\n#shorts #satisfying #oddlysatisfying #physics #simulation #bouncelab")
    return {"title": T[(n + ep.get("tshift", 0)) % len(T)] + " #shorts", "description": d, "tags": ["satisfying", "oddly satisfying", "physics simulation", "bouncing ball", "ball escape", "simulation"], "kids": "no"}


if __name__ == "__main__":
    v = Video(int(sys.argv[2])); b = [round(q[0], 1) for q in v.s["brk"]]; print("Ringe", b, "Aufpralle", len(v.s["hits"]))
    if len(sys.argv) > 3:
        for t in [float(x) for x in sys.argv[3].split(",")]: cv2.imwrite(f"{sys.argv[1]}_{t:05.2f}.png", v.frame(t)[..., ::-1])
    else: render(v, sys.argv[1])
