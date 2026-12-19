"""Pick A Country – langes Video im neuen Standard (19.12.2026, ~8 Min): 30 Flaggenkugeln, 6 Gruppen (Ring mit Luecke) -> 2 Halbfinals (Ring mit Drehkreuz) -> Final (2 Luecken, Ring schrumpft).
Ehrliche Physik (sim2d.c arena), gesucht wird nur ein Startwert mit gut verteilten Ausscheidungen. Zufall, keine politische Aussage."""
import math, random, sys
import cv2, numpy as np
import country as CO, glowkit as K, longkit as LK, country_glow as CG
from longkit import W, H, FPS
C = K.C; CX, CY, RG, R, TH = 600, 560, 455, 62, 18; KX = 1520
PAL = CG.PAL; GOLD, WH, RED, GREEN, MUT = (255, 215, 70), (255, 255, 255), (255, 96, 96), (100, 240, 150), (170, 184, 215)
INTRO, CARD, AFTER, LAST = 10.0, 4.2, 4.0, 17.0
KIND = {"group": dict(len=(33, 46), lives=3, gap=32, ng=1, sl=0, R1=RG, title="3 lives each  ·  fall out and lose one"), "semi": dict(len=(44, 62), lives=3, gap=30, ng=1, sl=205, R1=RG, title="3 lives  ·  now with the spinner"), "final": dict(len=(72, 100), lives=5, gap=29, ng=2, sl=0, R1=345, title="5 lives  ·  two gaps  ·  the ring shrinks")}


def sim(k, kind, adv, seed, s, quick):
    """ein Durchgang mit Startwert s; quick: nur fuer die Suche (bricht frueh ab)"""
    q = KIND[kind]; lo, hi = q["len"]; fr = int((hi + 6) * 30); nout = k - adv; r = random.Random(seed * 7919 + s); om = r.choice([-1, 1]) * r.uniform(.5, .8); g0 = q["gap"] * r.uniform(.85, 1.25); gap = K.arr([0] * (adv + 1) + [math.radians(g0 + 8 * (k - m) / max(1, nout - 1)) for m in range(adv + 1, k + 1)]); so = -math.copysign(r.uniform(.9, 1.3), om); a0 = r.uniform(0, math.tau); off = r.uniform(0, math.tau)
    p = K.arr([[320 * math.cos(off + math.tau * i / k), 320 * math.sin(off + math.tau * i / k)] for i in range(k)]).ravel(); w = [r.uniform(0, math.tau) for _ in range(k)]; v = K.arr([[560 * math.cos(x), 560 * math.sin(x)] for x in w]).ravel(); out = np.zeros(fr * k * 2 + 2 * fr); ev = np.zeros(6 * 9000); left = K.ctypes.c_int()
    m = K.lib().arena(k, K.D(R), K.D(RG - TH / 2), K.D(q["R1"] - TH / 2), K.D(hi), K.D(om), K.D(a0), q["ng"], K.ptr(gap), K.D(q["sl"]), K.D(so), adv, q["lives"], K.ctypes.c_uint(s + 1), K.ptr(p), K.ptr(v), fr, 14, K.D(90), K.D(570), K.ptr(out), K.ptr(ev), 9000, K.ctypes.byref(left), int(quick), K.D(hi))
    if left.value != adv: return None
    E = ev[:6 * m].reshape(-1, 6); O = E[E[:, 1] == 4]; T = O[:, 0]; dt = np.diff(T); V = E[(E[:, 1] == 2) | (E[:, 1] == 4)]
    if not lo < T[-1] < hi or dt.min() < 1.8: return None
    rest = [q["lives"] - int((V[:, 2] == i).sum()) for i in range(k)]; ve = np.diff(V[:, 0]); sc = dt.max() / T[-1] + .6 * abs(T[0] / T[-1] - .5) + ve.max() / 12 - .25 * (min(x for x in rest if x > 0) == 1) + .12 * (ve < .35).sum() / max(1, len(ve) / 8)
    return float(sc) if quick else (sc, om, a0, so, out, E, O)

def _block(a): k, kind, adv, seed, s0 = a; return [(q, s) for s in range(s0, s0 + BLOCK) if (q := sim(k, kind, adv, seed, s, True)) is not None]
BLOCK = 60

class Match:
    def __init__(self, teams, kind, label, adv, seed, pool):
        self.teams, self.kind, self.label, self.adv = teams, kind, label, adv; q = KIND[kind]; self.q = q; k = self.k = len(teams); fr = int((q["len"][1] + 6) * 30); best = None; s0 = 0
        while s0 < 20000 and not (best and s0 > 3500):           # blockweise auf beiden Kernen, Reihenfolge und Ergebnis wie nacheinander
            n = 60 if s0 < 3600 else 4
            for z in pool.map(_block, [(k, kind, adv, seed, s0 + i * BLOCK) for i in range(n)], 1):
                for x in z:
                    if x[1] > 3500 and best: continue
                    if best is None or x[0] < best[0]: best = x
            s0 += n * BLOCK
        if best is None: raise SystemExit(f"kein Verlauf {label}")
        best = sim(k, kind, adv, seed, best[1], False)
        self.sc, self.om, self.a0, self.so, out, self.E, O = best; self.X = out[:fr * k * 2].reshape(fr, k, 2); self.gap = out[fr * k * 2:fr * k * 2 + fr]; self.ring = out[fr * k * 2 + fr:]; self.out = [(float(e[0]), int(e[2])) for e in O]; self.end = float(O[-1, 0]); self.loss = [(float(e[0]), int(e[2])) for e in self.E if e[1] in (2, 4)]; self.away = [(float(e[0]), int(e[2])) for e in self.E if e[1] == 5]
        self.thru = [teams[i] for i in range(k) if i not in [j for _, j in self.out]]; self.rank = self.thru + [teams[i] for _, i in reversed(self.out)]


class Video:
    def __init__(self, seed, no=1):
        self.seed, self.no = seed, no; rng = random.Random(seed); teams = list(range(30)); rng.shuffle(teams); self.names = [f[0] for f in CO.FLAGS[:30]]; self.groups = [teams[i * 5:i * 5 + 5] for i in range(6)]; self.ms = []; self.t = INTRO; pool = LK.pool()
        def add(kind, label, tm, adv, sd):
            m = Match(tm, kind, label, adv, sd, pool); m.t0 = self.t; m.start = m.t0 + CARD; m.stop = m.start + m.end; m.t1 = m.stop + (AFTER if kind != "final" else 2.4); self.t = m.t1; self.ms.append(m); print(label, round(m.end, 1), [round(a, 1) for a, _ in m.out], "weiter", [self.names[i] for i in m.thru], flush=True); return m.thru
        q = [add("group", f"GROUP {'ABCDEF'[g]}", self.groups[g], 2, seed * 31 + g) for g in range(6)]
        f = add("semi", "SEMI-FINAL 1", [q[0][0], q[1][1], q[2][0], q[3][1], q[4][0], q[5][1]], 3, seed * 31 + 11) + add("semi", "SEMI-FINAL 2", [q[0][1], q[1][0], q[2][1], q[3][0], q[4][1], q[5][0]], 3, seed * 31 + 12)
        self.champ = add("final", "THE FINAL", f, 1, seed * 31 + 21)[0]; pool.terminate(); self.tend = self.t; self.dur = round(self.t + LAST); self.prep()

    def prep(self):
        self.tex = [CG.Video.clean(self, k, c) for _, k, c in CO.FLAGS[:30]]; self.hero = [K.sphere(cv2.resize(t, (420, 420), interpolation=cv2.INTER_AREA), 420) for t in self.tex]; z = lambda n: [cv2.resize(h, (n, n), interpolation=cv2.INTER_AREA) for h in self.hero]
        self.spr, self.mini, self.mid, self.tiny = z(2 * R), z(72), z(170), z(44); self.sh = K.shadow(R); self.pal = {k: PAL[(self.seed + i) % 4] for i, k in enumerate(("group", "semi", "final"))}; self.bgs = {}
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); self.dist = np.hypot(xx - CX, yy - CY)
        for k, (top, bot, c1, c2) in self.pal.items(): self.bgs[k] = LK.background(top, bot, CX / W, .52)
        rg = random.Random(self.seed); self.parts = {}
        for m in self.ms:
            P = []
            for t, a, i, x, y, v in m.E:
                if a in (2, 4):
                    cs = self.cols(m.teams[int(i)]); q0 = math.atan2(y, x)
                    for j in range(46): q = q0 + rg.uniform(-.7, .7); sp = rg.uniform(150, 900); P.append((t, x, y, sp * math.cos(q), sp * math.sin(q), cs[j % len(cs)], rg.uniform(.5, 1.1), 6))
                elif v > 620 or a == 3:
                    for _ in range(3): q = math.atan2(-y, -x) + rg.uniform(-1, 1); sp = rg.uniform(80, 300); P.append((t, x, y, sp * math.cos(q), sp * math.sin(q), self.pal[m.kind][2], .35, 3.5))
            for w in (0, .5, 1.0):
                x0, y0 = rg.uniform(-250, 250), rg.uniform(-350, -50)
                for j in range(70): q = rg.uniform(0, math.tau); sp = rg.uniform(150, 800); P.append((m.end + .15 + w, x0, y0, sp * math.cos(q), sp * math.sin(q), [WH, GOLD, self.pal[m.kind][2]][j % 3], rg.uniform(.7, 1.4), 6))
            self.parts[m.label] = sorted(P)
        fc = self.cols(self.champ) + [WH, GOLD]; self.conf = [(self.tend + w, rg.uniform(300, 1620), rg.uniform(150, 500), rg.uniform(-700, 700), rg.uniform(-700, 200), fc[j % len(fc)], rg.uniform(.9, 1.8), 8) for w in (0, .6, 1.3, 2.2, 3.4, 5) for j in range(110)]

    def cols(self, i): _, kind, cols = CO.FLAGS[i]; c = [(220, 30, 40), (30, 30, 30)] if kind == "img" else [tuple(x) for x in cols]; return [x if sum(x) > 150 else (90, 90, 100) for x in c]
    def seek(self, n): pass
    def put(self, f, s, size, col, cx, cy, st=6, a=1.0, sc=1.0, maxw=1000): K.put(f, s, size, col, cy, st, a, sc, cx, maxw)

    def intro(self, t):
        f = self.bgs["group"].copy(); tm = [x for g in self.groups for x in g]
        for j, i in enumerate(tm):
            e = C.ease_out(min(1, .45 + max(0, t - .02 * j) * 2.2)); x, y = 150 + (j % 10) * 180, 372 + (j // 10) * 172 + 5 * math.sin(t * 2.4 + j); K.blit(f, self.sh, x + 9, y + 15, .8); K.blit(f, self.spr[i], x, y, 1, .84 * e); self.put(f, self.names[i], 24, WH, x, y + 72, 3, C.clamp((t - .6) * 3), maxw=158)
        self.put(f, "30 COUNTRIES. ONLY 1 SURVIVES.", 112, GOLD, W / 2, 130, 8, maxw=1800); self.put(f, "9 battles  ·  fall out of the ring and lose a life", 54, WH, W / 2, 245, 5, maxw=1800); self.put(f, "PICK YOUR COUNTRY NOW!", 108, WH, W / 2, 925, 8, C.clamp((t - 1.2) * 3), 1 + .025 * math.sin(t * 7), maxw=1800)
        if t > 5: self.put(f, f"Group A starts in {max(1, math.ceil(INTRO - t))}", 48, MUT, W / 2, 1022, 4)
        return f

    def card(self, m, t):
        f = self.bgs[m.kind].copy(); e = C.ease_out(min(1, t / .35)); k = m.k; gap = 320 if k < 6 else 290; self.put(f, m.label, 190, GOLD, W / 2, 210, 9, e, .8 + .2 * e, maxw=1700); self.put(f, m.q["title"], 64, self.pal[m.kind][2], W / 2, 350, 5, e, maxw=1700)
        for j, i in enumerate(m.teams):
            q = C.ease_out(C.clamp((t - .2 - j * .1) / .35)); x = W / 2 + (j - (k - 1) / 2) * gap
            if q > 0: K.blit(f, self.mid[i], x, 570 + 8 * math.sin(t * 3 + j), q, .6 + .4 * q); self.put(f, self.names[i], 38, WH, x, 700, 4, q, maxw=gap - 24)
        self.put(f, "Last one inside is the champion" if m.kind == "final" else f"The last {m.adv} inside go through", 64, WH, W / 2, 850, 5, C.clamp((t - .7) * 3), maxw=1700); self.put(f, "Is your country here?" if m.kind == "group" else "Who do you pick now?", 56, GOLD, W / 2, 950, 5, C.clamp((t - 1.3) * 3)); return f

    def battle(self, m, t):
        fi = min(len(m.X) - 2, int(t * 30)); u = min(1, t * 30 - fi); X = m.X[fi] * (1 - u) + m.X[fi + 1] * u; jp = np.hypot(*(m.X[fi + 1] - m.X[fi]).T) > 120; X[jp] = m.X[fi][jp]; gp = m.gap[fi]; Rg = m.ring[fi] + TH / 2; gone = {i: a for a, i in m.out if t >= a}; hurt = {}
        for a, i in m.loss:
            if t >= a: hurt[i] = a
        for a, i in m.away:
            if t >= a and i in hurt and hurt[i] < a: del hurt[i]
        left = m.k - len(gone); won = t >= m.end; c1, c2 = self.pal[m.kind][2:]; f = self.bgs[m.kind].copy(); F = 16; SH = 4; ng = m.q["ng"]
        P = lambda x, y: (int(round((CX + x) * F)), int(round((CY + y) * F))); g = np.zeros((H // 4, W // 4, 3), np.uint8); G = lambda x, y: (int((CX + x) / 4), int((CY + y) / 4)); kick = sum((1 if gone.get(i) == a else .5) * math.exp(-(t - a) * 8) for a, i in m.loss if 0 <= t - a < .6)
        cv2.circle(f, (CX, CY), int(Rg), K.ints(K.mix(f[CY, CX].astype(float), c1, .10)), -1, cv2.LINE_AA); a = m.a0 + m.om * t; col = K.mix(K.mix(c1, c2, .5 + .5 * math.sin(t * .8)), WH, min(.7, .5 * kick)); arcs = []
        for s in range(ng): b0 = a + math.tau * s / ng; arcs.append((b0 + (gp if gp > .03 else 0), b0 + math.tau / ng, b0))
        if gp > .06:
            for _, _, b0 in arcs:
                aa = np.linspace(b0, b0 + gp, 24)
                for z in range(9): r0, r1 = Rg - 14 + z * 12, Rg - 1 + z * 12; po = np.concatenate([np.stack([CX + r0 * np.cos(aa), CY + r0 * np.sin(aa)], 1), np.stack([CX + r1 * np.cos(aa[::-1]), CY + r1 * np.sin(aa[::-1])], 1)]); cv2.fillPoly(g, [(po / 4).round().astype(np.int32)], K.ints(v * (.40 + .08 * math.sin(t * 8)) * (1 - z / 9) ** 1.6 for v in (255, 50, 60)))
        pl = lambda r, A, B: (lambda an: np.stack([(CX + r * np.cos(an)) * F, (CY + r * np.sin(an)) * F], 1).round().astype(np.int32))(np.linspace(A, B, 200))
        for A, B, _ in arcs: cv2.polylines(g, [pl(Rg, A, B) // 64], False, K.ints(col), 7, cv2.LINE_AA)
        for i in range(m.k):
            if i in hurt: continue
            tr = m.X[max(0, fi - 9, int(max([a for a, j in m.away if j == i and a <= t], default=0) * 30) + 1):fi + 1, i]; c = self.cols(m.teams[i])[0]
            for j in range(1, len(tr)): w = j / len(tr); cv2.line(g, G(*tr[j - 1]), G(*tr[j]), K.ints(v * .38 * w for v in c), max(1, int(20 * w)), cv2.LINE_AA)
        if m.q["sl"]:
            for s in range(3): w = m.so * t + math.tau * s / 3; e = (m.q["sl"] * math.cos(w), m.q["sl"] * math.sin(w)); cv2.line(g, G(0, 0), G(*e), K.ints(v * .6 for v in c2), 6, cv2.LINE_AA)
        g = g[:, :345]; L = f[:, :1380]; cv2.add(L, cv2.resize(cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), 2.4), .6, cv2.GaussianBlur(g, (0, 0), 11), 1 + .5 * min(1, kick), 0), (1380, H)), dst=L); rr = Rg + 5 * min(1, kick)
        for A, B, b0 in arcs:
            cv2.polylines(f, [pl(rr, A, B)], False, K.ints(K.mix(col, (0, 0, 0), .35)), TH + 6, cv2.LINE_AA, SH); cv2.polylines(f, [pl(rr, A, B)], False, K.ints(col), TH - 2, cv2.LINE_AA, SH); cv2.polylines(f, [pl(rr + 3, A, B)], False, K.ints(K.mix(col, WH, .75)), 4, cv2.LINE_AA, SH)
            if gp > .06:
                for e in (b0, b0 + gp): cv2.circle(f, P(rr * math.cos(e), rr * math.sin(e)), 17 * F, (255, 70, 80), -1, cv2.LINE_AA, SH); cv2.circle(f, P(rr * math.cos(e), rr * math.sin(e)), 8 * F, (255, 225, 225), -1, cv2.LINE_AA, SH)
        if m.q["sl"]:
            for s in range(3): w = m.so * t + math.tau * s / 3; e = P(m.q["sl"] * math.cos(w), m.q["sl"] * math.sin(w)); cv2.line(f, P(0, 0), e, K.ints(K.mix(c2, (0, 0, 0), .35)), 24, cv2.LINE_AA, SH); cv2.line(f, P(0, 0), e, K.ints(K.mix(c2, WH, .4)), 11, cv2.LINE_AA, SH)
            cv2.circle(f, (CX, CY), 24, K.ints(K.mix(c2, WH, .75)), -1, cv2.LINE_AA)
        for t0, x, y, vx, vy, c, life, sz in self.parts[m.label]:
            if t0 > t: break
            uu = (t - t0) / life
            if uu < 1: d = t - t0; q = (x + vx * d, y + vy * d + 320 * d * d); cv2.circle(f, P(*q), int(sz * (1 - .6 * uu) * F), K.ints(K.mix(c, WH, .25)), -1, cv2.LINE_AA, SH)
        for i in range(m.k):
            if i not in hurt: K.blit(f, self.sh, CX + X[i, 0] + 9, CY + X[i, 1] + 15)
        for i in range(m.k):
            if CY + X[i, 1] < H + 90 and CX + X[i, 0] < 1190 and (i not in hurt or t - hurt[i] < .88 or (i in gone and t - gone[i] < 3)):
                K.blit(f, self.spr[m.teams[i]], CX + X[i, 0], CY + X[i, 1])
                if i not in hurt and (won or t < 3.5): self.put(f, self.names[m.teams[i]], 26, WH, CX + X[i, 0], CY + X[i, 1] + R + 18, 4, 1 if won else C.clamp((3.5 - t) * 3), maxw=200)
        self.side(f, m, t, gone, left, won); return f

    def side(self, f, m, t, gone, left, won):
        K.panel(f, 1140, 40, 1880, 1040, 40, .42); self.put(f, m.label, 78, GOLD, KX - 10, 100, 5, maxw=680); lo = max(gone.values(), default=-9); d = t - lo
        if won: s, c = ("CHAMPION!" if m.kind == "final" else "BOTH GO THROUGH!" if m.adv == 2 else "ALL 3 GO THROUGH!"), GREEN
        elif d < 1.6: s, c = f"{self.names[m.teams[next(i for i, a in gone.items() if a == lo)]]} IS OUT!", RED
        elif (ls := max([(a, i) for a, i in m.loss if a <= t], default=(-9, 0)))[0] > t - .9: s, c, d = f"{self.names[m.teams[ls[1]]]} −1 LIFE", (255, 170, 90), t - ls[0]
        elif left == m.adv + 1: s, c = ("FINAL 2!" if m.kind == "final" else "ONE MORE HAS TO GO!"), GOLD
        else: s, c = f"{left} LEFT", WH
        self.put(f, s, 78, c, KX - 10, 200, 6, 1, 1 + (.22 * math.exp(-d * 9) if d < 1 else 0) + (.02 * math.sin(t * 9) if left == m.adv + 1 and not won else 0), maxw=670)
        order = [i for i in range(m.k) if i not in gone] + [i for _, i in reversed(m.out) if i in gone]; n = len(order); h = 92 if m.k < 6 else 88; y = 266
        for r, i in enumerate(order):
            tm = m.teams[i]; dead = i in gone; K.panel(f, 1170, y, 1850, y + h - 10, 22, .62 if not dead else .85); K.blit(f, self.mini[tm], 1222, y + h / 2 - 5, .35 if dead else 1); LK.left(f, self.names[tm], 44, MUT if dead else WH, 1278, y + h / 2 - 5, 3, .6 if dead else 1, 360)
            if dead: LK.right(f, f"OUT · {m.adv + 1 + [j for _, j in reversed(m.out)].index(i)}TH" if m.adv + 1 + [j for _, j in reversed(m.out)].index(i) > 3 else f"OUT · {'2ND' if m.adv + [j for _, j in reversed(m.out)].index(i) == 1 else '3RD'}", 36, RED, 1828, y + h / 2 - 5)
            elif not won:
                for z in range(m.q["lives"]): self.heart(f, 1826 - 38 * z - 10, y + h / 2 - 6, 15, z < m.q["lives"] - sum(1 for a, j in m.loss if j == i and a <= t))
            if won and not dead: LK.right(f, "WINNER" if m.kind == "final" else "THROUGH", 38, GREEN, 1828, y + h / 2 - 5)
            y += h
        done = [q for q in self.ms if q.kind == m.kind and q is not m and q.t0 < m.t0]
        if m.kind == "group" and done:
            LK.left(f, "ALREADY THROUGH", 32, GREEN, 1176, 764, 3); j = 0
            for q in done:
                for tm in q.thru: x, yy = 1176 + (j % 2) * 340, 812 + (j // 2) * 46; K.blit(f, self.tiny[tm], x + 22, yy, 1, .9); LK.left(f, self.names[tm], 28, WH, x + 54, yy, 3, 1, 270); j += 1
        elif m.kind != "group":
            txt = ["Watch the spinner:", "it throws everyone around"] if m.kind == "semi" else ["Two exits now –", "and the ring gets smaller"]
            for j, s in enumerate(txt): self.put(f, s, 46, MUT, KX - 10, 870 + j * 58, 4, maxw=680)

    def heart(self, f, x, y, r, on):
        a = np.linspace(0, math.tau, 36); p = np.stack([x + r * np.sin(a) ** 3, y - r * (.8125 * np.cos(a) - .3125 * np.cos(2 * a) - .125 * np.cos(3 * a) - .0625 * np.cos(4 * a))], 1); cv2.fillPoly(f, [(p * 16).round().astype(np.int32)], (255, 70, 92) if on else (70, 72, 96), cv2.LINE_AA, 4)

    def end(self, t):
        f = self.bgs["final"].copy(); e = C.ease_out(min(1, t / .6)); F = 16
        for t0, x, y, vx, vy, c, life, sz in self.conf:
            q = (t + self.tend - t0) / life
            if 0 <= q < 1: d = q * life; cv2.circle(f, (int((x + vx * d) * F), int((y + vy * d + 500 * d * d) * F)), int(sz * (1 - .5 * q) * F), K.ints(c), -1, cv2.LINE_AA, 4)
        K.blit(f, self.hero[self.champ], 470, 560 + 10 * math.sin(t * 2.2), e, .6 + .45 * e); self.put(f, "WORLD FLAG CHAMPION", 76, GOLD, 470, 170, 6, e, maxw=860); self.put(f, self.names[self.champ], 150, WH, 470, 275, 8, e, maxw=860)
        self.put(f, "FINAL RANKING", 66, GOLD, 1400, 130, 5, C.clamp((t - 1) * 3))
        for r, tm in enumerate(self.ms[-1].rank):
            a = C.clamp((t - 1.4 - .25 * r) * 3)
            if a > 0: y = 190 + r * 100; K.panel(f, 1010, y, 1800, y + 88, 24, 1 - .42 * a); self.put(f, str(r + 1), 56, GOLD if r == 0 else WH, 1058, y + 44, 4, a); K.blit(f, self.mini[tm], 1140, y + 44, a); LK.left(f, self.names[tm], 50, WH, 1200, y + 44, 4, a, 560)
        self.put(f, "Where did YOUR country finish? Comment it!", 70, WH, W / 2, 900, 6, C.clamp((t - 3.5) * 3), 1 + .012 * math.sin(t * 5), maxw=1800); self.put(f, "Random simulation, just for fun  ·  new flag battles every day", 40, MUT, W / 2, 990, 4, C.clamp((t - 4.5) * 3), maxw=1800); return f

    def frame(self, t):
        if t < INTRO: return self.intro(t)
        for m in self.ms:
            if t < m.start: return self.card(m, t - m.t0)
            if t < m.t1: return self.battle(m, t - m.start)
        return self.end(t - self.tend)

    def audio(self, path):
        S = LK.sound(self.dur, self.seed); TR = [1, 1.122, .891, 1.189, 1, 1.122, .944, 1.06, 1.189]; S.groove(0, INTRO, 108, .8)
        for z in range(6): S.bell(.1 + z * .12, K.note(z), .8, .14, (z - 2.5) / 4)
        for q, m in enumerate(self.ms):
            for z in range(4): S.bell(m.t0 + .05 + z * .09, K.note(z * 2 + 2), .9, .17, (z - 1.5) / 3)
            S.thump(m.t0 + .05, .5); S.groove(m.start, m.stop, {"group": 112 + q * 2, "semi": 126, "final": 134}[m.kind], .75, TR[q]); o = 0
            for t, a, i, x, y, v in m.E:
                if t > m.end + 2.5: break
                g = min(1, v / 900); pan = .7 * x / RG - .15; tt = m.start + t
                if a == 0: S.bell(tt, K.note(int(i) % 5 + o) * TR[q], .4, .03 + .08 * g, pan)
                elif a == 1: S.bell(tt, K.note(int(i) % 5 + 5 + o) * TR[q], .16, .02 + .05 * g, pan, .5)
                elif a == 3: S.bell(tt, K.note(int(i) % 5, 196) * TR[q], .3, .05 + .07 * g, pan, .6)
                elif a == 2: S.down(tt, .13); S.thump(tt, .25, 80)
                elif a == 5: S.bell(tt, K.note(7 + o) * TR[q], .3, .08, pan)
                else: o += 1; S.down(tt, .24); S.thump(tt, .55); S.bell(tt + .02, K.note(o + 2) * TR[q], .7, .16, pan)
            S.thump(m.stop + .05, .6); S.fanfare(m.stop + .1)
        S.fanfare(self.tend + .1); S.groove(self.tend + .8, self.dur - .8, 108, .7); LK.save(S, path)

    def thumbnail(self, out):
        f = self.bgs["final"].copy(); cx, cy = 1330, 540; cv2.circle(f, (cx, cy), 455, K.ints(self.pal["final"][2]), 26, cv2.LINE_AA); f = cv2.addWeighted(f, 1, cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4)), (0, 0), 10), (W, H)), .6, 0); big = [cv2.resize(h, (230, 230), interpolation=cv2.INTER_AREA) for h in self.hero]; tm = [x for g in self.groups for x in g]
        for j in range(8): a = math.tau * j / 8; K.blit(f, big[tm[j]], cx + 320 * math.cos(a), cy + 320 * math.sin(a))
        K.blit(f, self.hero[tm[9]], cx, cy, 1, .7); self.put(f, "30 FLAGS", 210, WH, 430, 400, 12, maxw=780); self.put(f, "1 SURVIVES", 180, GOLD, 430, 620, 12, maxw=780); cv2.imwrite(out, cv2.resize(f, (1280, 720), interpolation=cv2.INTER_AREA)[..., ::-1])


TITLES = ["30 Countries, 9 Battles, 1 Champion – World Flag Championship", "Which Country Wins The Flag Championship? 30 Enter, 1 Survives", "World Flag Championship: Can Your Country Survive The Groups?", "30 Flags Fight For One Title – Pick Your Country", "From Group Stage To Final: The Full Flag Championship", "Your Country vs The World – Full Flag Tournament"]

def meta(v):
    ts = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"; ch = "\n".join(f"{ts(m.t0)} {m.label.title()}" for m in v.ms)
    d = ("30 countries in a spinning ring with a gap. Fall out and you lose a life – no lives left and you're gone. The last two in each group go through to the semi-finals, then only six reach the final. Pick your country and comment where it finished!\n\n"
         f"0:00 Pick your country\n{ch}\n{ts(v.tend)} Champion & final ranking\n\nCountries: " + ", ".join(sorted(n.title() for n in v.names)) + ".\n\nRandom computer simulation just for fun – no political meaning. Made by Pick A Country.\n\n#countryballs #flags #simulation")
    return {"title": TITLES[(v.no - 1) % len(TITLES)] + (f" #{v.no}" if v.no > len(TITLES) else ""), "description": d, "tags": ["country battle", "countryballs", "flag battle", "flag tournament", "pick a country", "simulation"], "kids": "no", "winner": v.names[v.champ]}

def render(out, seed, no=1): v = Video(seed, no); LK.render(v, out); v.thumbnail(out.replace(".mp4", "_thumb.png")); return v

if __name__ == "__main__":
    v = Video(int(sys.argv[2]), 1); print("Dauer", v.dur, "Sieger", v.names[v.champ])
    if len(sys.argv) > 3:
        for t in [float(x) for x in sys.argv[3].split(",")]: cv2.imwrite(f"{sys.argv[1]}_{t:06.1f}.png", v.frame(t)[..., ::-1])
        v.thumbnail(sys.argv[1] + "_thumb.png"); import time; a = time.time(); [v.frame(60 + i / 30) for i in range(60)]; print("ms/Bild", (time.time() - a) / 60 * 1000)
    else: LK.render(v, sys.argv[1])
