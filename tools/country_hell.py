"""Pick A Country – neuer Stil (Probe 19.12.2026): Flaggenkugeln im drehenden Ring mit Luecke. Wer hinausfaellt, ist draussen; der Letzte gewinnt.
Ehrliche Physik (sim2d.c); die Luecke waechst nach fester Regel, gesucht wird nur ein Startwert mit spannendem Verlauf. Zufall, keine politische Aussage."""
import math, random
import cv2, numpy as np
import hell, country as CO, glowkit as K, ctypes, subprocess
import os, tempfile
_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ring.c"); _so = os.path.join(tempfile.gettempdir(), f"ring_{int(os.path.getmtime(_src))}.so")
if not os.path.exists(_so): _t = f"{_so}.{os.getpid()}"; subprocess.run(["gcc", "-O2", "-ffp-contract=off", "-shared", "-fPIC", "-o", _t, _src, "-lm"], check=True); os.replace(_t, _so)
RL = ctypes.CDLL(_so)
from glowkit import W, H, FPS, C
CX, CY, RG, R, TH = 540, 965, 468, 67, 18; KN = 12; T_MAX = 24; SUB = 16; GRAV = 260.0; RMIN = 300; SR = 11.0
rgt = lambda t: max(RMIN, RG - SR * t)      # Ring schrumpft gleichmaessig, feste Regel
PAL = [((16, 40, 78), (5, 8, 22), (90, 190, 255), (120, 110, 255)), ((54, 18, 60), (12, 5, 20), (255, 110, 210), (150, 100, 255)), ((8, 52, 48), (3, 12, 16), (70, 240, 190), (60, 170, 255)), ((62, 34, 12), (16, 8, 6), (255, 190, 80), (255, 100, 80)), ((26, 66, 22), (6, 16, 6), (150, 235, 80), (40, 200, 140)), ((78, 14, 26), (20, 5, 9), (255, 90, 100), (255, 170, 70)), ((34, 24, 92), (9, 6, 26), (140, 130, 255), (90, 220, 255)), ((70, 58, 10), (18, 15, 4), (255, 230, 90), (255, 150, 50))]
SHORT = {"NETHERLANDS": "NETHERLANDS", "SWITZERLAND": "SWITZERLAND"}


class Battle:
    def __init__(self, n, ep=None):
        ser = CO.series_for(ep or {"n": n}); self.kn = KN = [12, 10, 14, 11, 13][n % 5]; pool = [f for f in CO.FLAGS if f[0] in CO.EUROPE] if ser[3] else CO.FLAGS; rng = random.Random(6100 + n); fl = rng.sample(pool, KN); ep = ep or {}; self.champ = None
        for key in ("champ", "guest"):
            if ep.get(key):
                g = next((f for f in CO.FLAGS if f[0] == ep[key]), None)
                if g is not None:
                    if g not in fl: fl[0 if key == "champ" else -1] = g
                    if key == "champ": self.champ = fl.index(g)
        self.ser = ser; self.f = fl; self.k = k = KN; om = rng.choice([-1, 1]) * rng.uniform(.75, .95); L = RL; fr = T_MAX * 30; best = None
        gap = K.arr([0, 0] + [math.radians(38 + 22 * (k - m) / (k - 2)) for m in range(2, k + 1)])       # feste Regel: je weniger uebrig, desto groesser
        for s in range(9000):
            r2 = random.Random(n * 10007 + s); a = [math.tau * i / 9 + .2 for i in range(9)] + [math.tau * i / (KN - 9) for i in range(KN - 9)]; rad = [325] * 9 + [150] * (KN - 9); ix = list(range(k)); r2.shuffle(ix); p = np.zeros((k, 2)); v = np.zeros((k, 2)); a0 = r2.uniform(0, math.tau)
            for q, i in enumerate(ix): p[i] = rad[q] * math.cos(a[q]), rad[q] * math.sin(a[q]); w = r2.uniform(0, math.tau); v[i] = 600 * math.cos(w), 600 * math.sin(w)
            p = K.arr(p).ravel(); v = K.arr(v).ravel(); p0, v0 = p.copy(), v.copy(); out = np.zeros(fr * k * 2 + fr); ev = np.zeros(6 * 6000); left = K.ctypes.c_int()
            m = L.country(k, K.D(R), K.D(RG - TH / 2), K.D(RMIN - TH / 2), K.D(SR), K.D(om), K.D(a0), K.ptr(gap), K.ptr(p), K.ptr(v), fr, SUB, K.D(GRAV), K.ptr(out), K.ptr(ev), 6000, K.ctypes.byref(left), 1 if best is None or best[0] >= 10 or ep.get("early") else 2)
            if left.value != 1: continue
            E = ev[:6 * m].reshape(-1, 6); O = E[E[:, 1] == 2]; T = O[:, 0]; dt = np.diff(T)
            if ep.get("early") and not (.45 < T[0] < 1.25 and T[1] < 2.6): continue      # Test «early» (21.12.): nur Startwert-Wahl, Ablauf bleibt ehrlich
            soft = not 15 < T[-1] < 18.5 or not (.45 if ep.get("early") else .8) < T[0] < 2.8 or dt.max() > 4.2 or not 2.0 < dt[-1] < 4.2
            if soft and (not 13 < T[-1] < 20 or dt[-1] < 1): continue
            sc = 10 * soft + dt.max() * .1 * soft + np.std(dt[:-1]) + (dt < .25).sum() * .45 + abs(dt[-1] - 2.9) * .4
            if best is None or sc < best[0]: best = (sc, a0, p0, v0)
        if best is None: raise SystemExit("kein passender Ablauf")
        sc, a0, p, v = best; out = np.zeros(fr * k * 2 + fr); ev = np.zeros(6 * 6000); left = K.ctypes.c_int()      # den gewaehlten Lauf vollstaendig rechnen (Suche bricht frueh ab, gleiches Ergebnis)
        m = L.country(k, K.D(R), K.D(RG - TH / 2), K.D(RMIN - TH / 2), K.D(SR), K.D(om), K.D(a0), K.ptr(gap), K.ptr(p), K.ptr(v), fr, SUB, K.D(GRAV), K.ptr(out), K.ptr(ev), 6000, K.ctypes.byref(left), 0)
        E = ev[:6 * m].reshape(-1, 6); best = (sc, a0, out, E, E[E[:, 1] == 2])
        self.score, self.a0, out, self.E, O = best; self.om = om; self.X = out[:fr * k * 2].reshape(fr, k, 2); self.gap = out[fr * k * 2:]; self.out = {int(e[2]): float(e[0]) for e in O}; self.end = float(O[-1, 0]); self.win = next(i for i in range(k) if i not in self.out); self.winner = self.win


_BC = {}
def battle(n, ep=None):
    """20.12.: Ablauf nur einmal rechnen (make und Video brauchen denselben; tshift aendert nur den Titel)"""
    import json; key = (n, json.dumps({k: v for k, v in (ep or {}).items() if k != "tshift"}, sort_keys=True, default=str))
    if key not in _BC: _BC.clear(); _BC[key] = Battle(n, ep)
    return _BC[key]


class Video:
    def __init__(self, n, ep=None):
        self.n = n; self.b = b = battle(n, ep); self.dur = round((b.end + 1.5) * FPS) / FPS; top, bot, self.c1, self.c2 = PAL[K.farbe(n, len(PAL))]; self.bg = K.background(top, bot, .5); self.tex = []
        for _, kind, cols in b.f: t = np.asarray(CO.flag_img(kind, cols, 420).convert("RGBA")); rgb = t[..., :3].copy(); rgb[t[..., 3] < 250] = 0; self.tex.append(self.clean(kind, cols))
        self.hero = [K.sphere(cv2.resize(t, (420, 420), interpolation=cv2.INTER_AREA), 420) for t in self.tex]; self.spr = [cv2.resize(h, (2 * R, 2 * R), interpolation=cv2.INTER_AREA) for h in self.hero]; self.mini = [cv2.resize(h, (74, 74), interpolation=cv2.INTER_AREA) for h in self.hero]; self.sh = K.shadow(R)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot(xx - CX, yy - CY); fl = np.clip((RG - d) / 3, 0, 1); lum = (.10 + .16 * (d / RG) ** 3) * fl; c = np.array(self.c1, np.float32); bg = self.bg.astype(np.float32) * (1 - .35 * fl[..., None]) + c * lum[..., None] * .8; self.bg = self.raum(); rg = random.Random(n); self.parts = []; gold = [(255, 255, 255), (255, 215, 80), self.c1]
        for t, a, i, x, y, v in b.E:
            if a == 2:
                cs = self.cols(int(i)); q0 = math.atan2(y, x)
                for j in range(46): q = q0 + rg.uniform(-.7, .7); sp = rg.uniform(150, 900); self.parts.append((t, x, y, sp * math.cos(q), sp * math.sin(q), cs[j % len(cs)], rg.uniform(.5, 1.1), 6))
            elif v > 520:
                for _ in range(4): q = math.atan2(-y, -x) + rg.uniform(-1, 1); sp = rg.uniform(80, 300); self.parts.append((t, x, y, sp * math.cos(q), sp * math.sin(q), self.c1, .35, 3.5))
        for w in (0, .5, 1.0, 1.6, 2.2):
            x0, y0 = rg.uniform(-320, 320), rg.uniform(-480, -120); cs = self.cols(b.win) + gold
            for j in range(80): q = rg.uniform(0, math.tau); sp = rg.uniform(150, 800); self.parts.append((b.end + .25 + w, x0, y0, sp * math.cos(q), sp * math.sin(q), cs[j % len(cs)], rg.uniform(.7, 1.4), 6))

    def raum(self):
        i = self.n % 4; b = hell.grund([(250, 243, 230), (232, 242, 250), (236, 246, 236), (250, 236, 236)][i], [(214, 194, 164), (166, 192, 216), (170, 200, 172), (216, 178, 178)][i], .5).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot(xx - CX, yy - CY); R = RG + 30
        b *= 1 - .45 * np.clip(1 - (np.hypot(xx - CX - 14, yy - CY - 28) - R) / 80, 0, 1)[..., None]; l = ((-(xx - CX) - (yy - CY)) / np.maximum(d, 1) / 1.414)[..., None]; m = np.clip(R + 12 - d, 0, 1)[..., None]; b = b * (1 - m) + np.float32((120, 100, 78)) * (1 + .5 * l) * m
        m = np.clip(R - 6 - d, 0, 1)[..., None]; fl = np.float32((30, 40, 72)) * (1.25 - .55 * (d / R)[..., None] ** 2); st = (np.sin(d / 38 * math.pi) > .93).astype(np.float32)[..., None]; fl = fl * (1 + .16 * st) * (1 - .4 * np.exp(-((d - R) / 34) ** 2)[..., None]); return np.clip(b * (1 - m) + fl * m, 0, 255).astype(np.uint8)

    def clean(self, kind, cols):
        """Flagge ohne den alten Rand und Glanz: in 8-facher Groesse zeichnen und das Innere nehmen"""
        t = np.asarray(CO.flag_img(kind, cols, 900).convert("RGB")).copy(); a = np.asarray(CO.flag_img(kind, cols, 900))[..., 3]
        yy, xx = np.mgrid[0:900, 0:900].astype(np.float32); u, v = xx - 449.5, yy - 449.5; d = np.hypot(u, v); k = np.minimum(1, 438 / np.maximum(d, 1))      # Rand nach innen klemmen
        t = cv2.remap(t, 449.5 + u * k, 449.5 + v * k, cv2.INTER_LINEAR); m = np.zeros((900, 900), np.float32); cv2.ellipse(m, (306, 225), (144, 117), 0, 0, 360, 1, -1); al = (m * 70 / 255)[..., None]
        return np.clip((t.astype(np.float32) - 255 * al) / (1 - al), 0, 255).astype(np.uint8)

    def cols(self, i):
        _, kind, cols = self.b.f[i]; c = [(220, 30, 40), (30, 30, 30)] if kind == "img" else [tuple(x) for x in cols]; return [x if sum(x) > 150 else (90, 90, 100) for x in c]

    def frame(self, t):
        b = self.b; RG = rgt(min(t, b.end)); q = t * 30; qi = min(len(b.X) - 2, int(q)); u = min(1, q - qi); X = b.X[qi] * (1 - u) + b.X[qi + 1] * u; gp = b.gap[qi]; gone = {i for i, o in b.out.items() if t >= o}; left = b.k - len(gone); f = self.bg.copy(); F = 16; SH = 4
        P = lambda x, y: (int(round((CX + x) * F)), int(round((CY + y) * F))); g = np.zeros((H // 4, W // 4, 3), np.uint8); G = lambda x, y: (int((CX + x) / 4), int((CY + y) / 4))
        kick = sum(math.exp(-(t - o) * 8) for o in b.out.values() if 0 <= t - o < .6); a = b.a0 + b.om * t; col = K.mix(K.mix(self.c1, self.c2, .5 + .5 * math.sin(t * .8)), (255, 255, 255), min(.7, .5 * kick)); won = t >= b.end
        if left == 2: col = K.mix((255, 66, 74), (255, 190, 190), min(.8, .5 * kick + .25 + .25 * math.sin(t * 9)))
        if not won or gp > .03:
            an = np.linspace(a + gp, a + math.tau, 280)
        else: an = np.linspace(0, math.tau, 280)
        pl = lambda r: np.stack([(CX + r * np.cos(an)) * F, (CY + r * np.sin(an)) * F], 1).round().astype(np.int32)
        if not won:                                              # Ausgang: roter Lichtkegel nach aussen
            aa = np.linspace(a, a + gp, 24)
            for z in range(9): r0, r1 = RG - 14 + z * 13, RG - 14 + (z + 1) * 13 + 1; po = np.concatenate([np.stack([CX + r0 * np.cos(aa), CY + r0 * np.sin(aa)], 1), np.stack([CX + r1 * np.cos(aa[::-1]), CY + r1 * np.sin(aa[::-1])], 1)]); cv2.fillPoly(g, [(po / 4).round().astype(np.int32)], K.ints(v * (.85 + .15 * math.sin(t * 8)) * (1 - z / 9) ** 1.6 for v in (255, 50, 60)))
        cv2.polylines(g, [(pl(RG) // 64)], False, K.ints(col), 7, cv2.LINE_AA)
        for i in range(b.k):
            if i in gone and t - b.out[i] > .7: continue
            tr = b.X[max(0, qi - 9):qi + 1, i]; c = self.cols(i)[0]
            for j in range(1, len(tr)): w = j / len(tr); cv2.line(g, G(*tr[j - 1]), G(*tr[j]), K.ints(v * .38 * w for v in c), max(1, int(20 * w)), cv2.LINE_AA)
        for t0, x, y, vx, vy, c, life, sz in self.parts:
            uu = (t - t0) / life
            if 0 <= uu < 1: dt = t - t0; cv2.circle(g, G(x + vx * dt, y + vy * dt + 320 * dt * dt), 2, K.ints(v * (1 - uu) for v in c), -1)
        f = cv2.add(f, cv2.resize(cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), 2.4), .6, cv2.GaussianBlur(g, (0, 0), 11), 1.0 + .5 * min(1, kick), 0), (W, H)))
        rr = RG + 5 * min(1, kick); cv2.polylines(f, [pl(rr)], False, K.ints(K.mix(col, (0, 0, 0), .35)), TH + 6, cv2.LINE_AA, SH); cv2.polylines(f, [pl(rr)], False, K.ints(col), TH - 2, cv2.LINE_AA, SH); cv2.polylines(f, [pl(rr + 3)], False, K.ints(K.mix(col, (255, 255, 255), .75)), 4, cv2.LINE_AA, SH)
        if not won:
            for e in (a, a + gp): cv2.circle(f, P(rr * math.cos(e), rr * math.sin(e)), 17 * F, (255, 70, 80), -1, cv2.LINE_AA, SH); cv2.circle(f, P(rr * math.cos(e), rr * math.sin(e)), 8 * F, (255, 225, 225), -1, cv2.LINE_AA, SH)
        for t0, x, y, vx, vy, c, life, sz in self.parts:
            uu = (t - t0) / life
            if 0 <= uu < 1: dt = t - t0; cv2.circle(f, P(x + vx * dt, y + vy * dt + 320 * dt * dt), int(sz * (1 - .6 * uu) * F), K.ints(K.mix(c, (255, 255, 255), .25)), -1, cv2.LINE_AA, SH)
        show = [i for i in range(b.k) if not (won and i == b.win)]
        for i in show:
            if i not in gone: K.blit(f, self.sh, CX + X[i, 0] + 9, CY + X[i, 1] + 15)
        for i in show:
            if CY + X[i, 1] < H + 90: K.blit(f, self.spr[i], CX + X[i, 0], CY + X[i, 1])
        if b.champ is not None and b.champ not in gone and not won: x, y = CX + X[b.champ, 0], CY + X[b.champ, 1]; cv2.circle(f, (int(x * F), int(y * F)), (R + 6) * F, (255, 215, 60), 6, cv2.LINE_AA, SH); K.put(f, "CHAMP", 32, (255, 215, 60), y - R - 22, 4, 1, 1, x)
        self.hud(f, t, gone, left, won, X); return f

    def hud(self, f, t, gone, left, won, X):
        b = self.b; Wt = (255, 255, 255); Y = (255, 225, 80); nm = b.f
        if not won:
            K.panel(f, 40, 120, W - 40, 226, 40, .38); pw = (W - 110) / b.k
            for i in range(b.k):
                x = 55 + pw * (i + .5); K.blit(f, self.mini[i], x, 173, .22 if i in gone else 1, min(1, 12 / b.k))
                if i in gone: cv2.line(f, (int(x - 24), 149), (int(x + 24), 197), (255, 60, 70), 8, cv2.LINE_AA); cv2.line(f, (int(x + 24), 149), (int(x - 24), 197), (255, 60, 70), 8, cv2.LINE_AA)
            lo = max([o for o in b.out.values() if o <= t], default=-9); d = t - lo
            if t < 1.9 and d > 5: K.put(f, "PICK A COUNTRY!", 112, Wt, 318, 8, 1, 1 + .025 * math.sin(t * 9)); K.put(f, "Last one inside wins", 66, Y, 418, 6)
            elif d < 1.0: i = next(i for i, o in b.out.items() if o == lo); K.put(f, f"{nm[i][0]} OUT!", 110, (255, 96, 96), 345, 8, 1, 1 + .06 * math.exp(-d * 12), maxw=960)
            elif left == 2: p = [i for i in range(b.k) if i not in gone]; K.put(f, "FINAL 2", 132, Y, 345, 8, 1, 1 + .03 * math.sin(t * 10))
            else: K.put(f, f"{left} LEFT", 132, Wt, 345, 8)
        else:
            d = t - b.end; e = C.ease_io(min(1, d / .55)); w = b.win; x, y = CX + X[w, 0], CY + X[w, 1]; sc = (2 * R / 420) * (1 - e) + 1.0 * e
            K.blit(f, self.hero[w], x * (1 - e) + CX * e, y * (1 - e) + (CY - 60) * e + (8 * math.sin(d * 3) if e == 1 else 0), 1, sc); K.put(f, f"{nm[w][0]}", 160, Wt, 275, 9, C.clamp(d * 4), maxw=980); K.put(f, "WINS!", 130, Y, 418, 9, C.clamp((d - .15) * 4), 1 + .02 * math.sin(d * 8))
            if d > 1.0: K.put(f, "Did you pick it?", 78, Wt, 1310, 6, C.clamp((d - 1.0) * 4))

    def audio(self, path):
        b = self.b; S = K.Sound(self.dur, self.n); S.groove(0, b.end, 124, .9); o = 0
        for t, a, i, x, y, v in b.E:
            if t > b.end + 1.2: continue
            g = min(1, v / 900); pan = .7 * x / RG
            if a == 0: S.bell(t, K.note(int(i) % 5 + min(6, o // 2)), .4, .03 + .09 * g, pan)
            elif a == 1: S.bell(t, K.note(int(i) % 5 + 5 + min(6, o // 2)), .16, .02 + .06 * g, pan, .5)
            else: o += 1; S.down(t, .24); S.thump(t, .55); S.bell(t + .02, K.note(o + 2), .7, .16, pan)
        S.thump(b.end + .05, .7); S.fanfare(b.end + .1); S.save(path)




WIN = {}   # (Datum, Mittag) -> Sieger, innerhalb eines Laufs

def champion(ep):
    """Sieger der gestrigen Folge derselben Serie: aus dem Log ("winner") (wird beim Produzieren gespeichert; nie neu berechnen, das ergab falsche Sieger)"""
    if "date" not in ep or ep.get("slot3"): return None
    import datetime as dt, json, os
    prev = (dt.date.fromisoformat(ep["date"][:10]) - dt.timedelta(days=1)).isoformat(); s2 = bool(ep.get("slot2"))
    if (prev, s2) in WIN: return WIN[(prev, s2)]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for fn in ("media/manifest.json", "log/scheduled.json"):
        try: rows = json.load(open(os.path.join(root, fn)))
        except FileNotFoundError: continue
        for e in rows:
            if e.get("channel") == "country" and e["date"].startswith(prev) and 10 <= int(e["date"][11:13]) and (int(e["date"][11:13]) < 15) == s2 and e.get("winner"): return e["winner"]
    return None


def make(ep, out, preview=None):
    K.merke(ep)
    n = ep["n"]; ep = ep if "champ" in ep else dict(ep, champ=champion(ep)); b = battle(n, ep); ser, sert, part, _ = b.ser; order = [x[0] for x in b.f]; win = order[b.win]
    if preview is None: K.render(Video(n, ep), out)
    if not ep.get("slot3") and "date" in ep: WIN[(ep["date"][:10], bool(ep.get("slot2")))] = win
    em = "".join(CO.emoji(x) for x in sorted(order, key=lambda x: (x != "SWITZERLAND", order.index(x)))[:3]); names = ", ".join(x.title() for x in order)
    if ep.get("slot3") or not part:
        T = [f"Last Country Inside The Ring Wins 🏆 {em}", f"{b.k} Countries, 1 Gap – Who Stays In? {em}", f"Don't Fall Out! Pick Your Country {em}", f"Which Country Survives The Ring? {em}", f"Pick A Flag Before The First One Falls {em}", f"The Gap Gets Bigger… Who's Left? {em}",
             f"Is Your Country The Last One Inside? {em}", f"{b.k} Flags, 1 Way Out – Pick Yours {em}", f"Guess The Last Flag In The Ring {em}", f"Who Falls Out First? {em}", f"Your Country vs {b.k - 1} Others In The Ring {em}", f"Pick A Country – Final 2 Is Intense {em}",
             f"One Gap, No Mercy – Pick Your Country {em}", f"Which Flag Leaves The Ring First? {em}", f"{b.k} Flags Go In, 1 Stays {em}", f"Can Your Country Dodge The Gap? {em}", f"Pick Your Flag Before The Ring Spins {em}", f"Your Flag Has One Job: Stay Inside {em}", f"The Gap Is Coming For Your Country {em}",
             f"{b.k} Countries Fight For One Spot {em}", f"How Long Does Your Flag Survive? {em}", f"Bumped Out Or Still In? Pick A Flag {em}", f"Would Your Country Make The Final 2? {em}", f"Pick A Country, Then Watch The Gap {em}", f"Every Bounce Could Be The Last {em}", f"Flag Battle: Only One Stays In {em}",
             f"Who Gets Pushed Out Next? {em}", f"Choose A Flag – The Ring Decides {em}", f"Is Your Flag Lucky Today? {em}", f"{b.k} Countries, 1 Spinning Ring {em}", f"Comment Your Flag Before It Falls {em}", f"Which Of These {b.k} Flags Wins? {em}"]; nx = "Only the last one inside the ring wins."
    else:
        T = [f"{sert} Part {part}: {b.k} Flags, 1 Gap {em}", f"{sert} – Part {part} {em} Who Stays In?"]; nx = f"{sert} – Part {part}. The winner returns in Part {part + 1} tomorrow."
        if b.champ is not None: cn = order[b.champ].title(); T = [f"Can {cn} Defend The Title? {sert} Part {part} {em}", f"{sert} Part {part}: {cn} Returns As Champion {em}"]
    d = f"{b.k} countries in a spinning ring with one gap. Fall out and you're gone. {nx} Pick your country in the first 2 seconds and comment where it finished! 👇\n\nIn this battle: {names}.\n\nRandom computer simulation just for fun – no political meaning. Made by Pick A Country.\n\n#shorts #countryballs #flags #battleroyale #simulation"
    return {"title": (T[(n + ep.get("tshift", 0)) % len(T)] + " #shorts")[:100], "description": d, "tags": ["country battle", "countryballs", "flag battle", "pick a country", "battle royale", "simulation"], "kids": "no", "winner": win}


if __name__ == "__main__": K.cli(Video, lambda v: dict(sieger=v.b.f[v.b.win][0], dauer=v.dur, raus=[round(o, 1) for o in sorted(v.b.out.values())], punkte=round(v.b.score, 2)))
