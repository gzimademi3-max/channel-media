"""The Bounce Lab – A/B «viele Ringe» (Viral Radar 20.12.2026, Variante «rings»). Kanalprinzip bleibt: 1 Ball, Ringe, kommt er raus?
Regel: Alle Ringe rücken langsam zusammen, jeder Aufprall zerbricht einen Ring, silberne Ringe brauchen HARD Treffer. Zerbricht der Ball den letzten, ist er frei;
wird es zu eng, ist er gefangen. Nichts wird nachgeholfen: je nach Startwert endet es frei oder gefangen (etwa 60:40, entscheidet sich am letzten Ring)."""
import math, random, sys
import cv2, numpy as np
import bounce_glow as B
import glowkit as K
from glowkit import W, H, FPS, C
CX, CY, BR, GAP, TH, VIEW = 540, 925, 17, 17.0, 8, 500   # GAP = Abstand der Ringe, VIEW = sichtbarer Radius
SUB, T0, LIM, TRAP, HARD = 24, .2, 36.0, 46, 5                  # TRAP: innerster Ring kleiner -> gefangen
NUM = [137, 119, 143, 127, 133, 121, 147, 129, 139, 123, 141, 131]
number = lambda n: NUM[n % len(NUM)] + 2 * (n // len(NUM) % 4)
DT = 1 / (FPS * SUB)
V0, V1 = 46, 2.40                                        # Ringe rücken immer schneller zusammen: V0 + V1 * t (px/s)
shift = lambda t: V0 * t + V1 / 2 * t * t


def simulate(seed, k):
    r = random.Random(seed); r0 = r.uniform(175, 215); om = [(1 if i % 2 else -1) * r.uniform(.7, 1.5) for i in range(k)]; need = [1] * k; i = r.randrange(7, 11)
    while i < k - 4: need[i] = HARD; i += r.randrange(6, 17)
    need[k - 1] = HARD; dmg = 0
    a = r.uniform(0, math.tau); x = y = 0.0; vx, vy = 900 * math.cos(a), 900 * math.sin(a); cur = 0; t = 0.0
    path, hits, inner = [], [], []; trap = None; n = int(LIM * FPS)
    for f in range(n):
        path.append((x, y, cur)); inner.append(r0 + cur * GAP - shift(max(0, t - T0)))
        for _ in range(SUB):
            t += DT
            if t < T0: continue
            if trap: continue
            vy += 620 * DT; x += vx * DT; y += vy * DT
            if cur >= k: continue
            R = r0 + cur * GAP - shift(t - T0); d = math.hypot(x, y)
            if R < TRAP: trap = t; continue
            lim = R - TH / 2 - BR
            if d >= lim:
                nx, ny = x / max(d, 1e-6), y / max(d, 1e-6); vn = vx * nx + vy * ny
                x, y = nx * lim, ny * lim
                if vn > 0:
                    vx -= 2 * vn * nx; vy -= 2 * vn * ny; tv = -vx * ny + vy * nx; kick = .42 * (om[cur] * 420 - .25 * tv); vx += -ny * kick; vy += nx * kick
                    sp = math.hypot(vx, vy); q = 1 + .22 * ((760 + 1.0 * cur) / max(sp, 1) - 1); vx *= q; vy *= q
                    dmg += 1; br = dmg >= need[cur]; hits.append((t, cur, nx * R, ny * R, min(1, vn / 1100), br))
                    if br: cur += 1; dmg = 0
        if cur >= k and t - hits[-1][0] > 4 or trap and t - trap > 4: break
    return dict(path=path, hits=hits, inner=inner, trap=trap, k=k, r0=r0, free=cur >= k, need=need)


def find(n, k):
    """Aus 40 Startwerten der mit den am besten rundum verteilten Aufprallen. Der Ausgang (frei/gefangen) spielt bei der Auswahl keine Rolle."""
    best = None
    for i in range(40):
        s = simulate(n * 100003 + i, k)
        if not (s["free"] or s["trap"]): continue
        an = np.array([math.atan2(h[3], h[2]) for h in s["hits"]]); q = abs(np.mean(np.exp(1j * an))) + abs(np.mean(np.exp(2j * an)))
        if best is None or q < best[0]: best = (q, s)
    if not best: raise SystemExit("kein passender Ablauf gefunden")
    return best[1]


class Video(B.Video):
    def __init__(self, n, k=None):
        self.n = n; k = k or number(n)
        self.s = s = find(n, k)
        self.k = k; self.end = s["trap"] or s["hits"][-1][0]; self.dur = round((self.end + 2.9) * FPS) / FPS
        top, bot, c0, c1, c2 = B.PAL[K.farbe(n + 2, len(B.PAL))]; cyc = [K.mix(c1, c0, .25), c1, c2, K.mix(c1, c2, .5)]
        self.col = [K.mix(cyc[int(i / 12) % 4], cyc[(int(i / 12) + 1) % 4], i / 12 % 1) for i in range(k)]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.clip(np.hypot(xx - CX, yy - CY) / 1150, 0, 1)[..., None]
        bg = np.array(top, np.float32) * (1 - d) + np.array(bot, np.float32) * d; bg += np.random.default_rng(1).uniform(-1.2, 1.2, (H, W, 1)); self.bg = np.clip(bg, 0, 255).astype(np.uint8)
        rg = random.Random(n); self.parts = []; self.sh = []; self.txt = {}
        for t, c, x, y, v, br in s["hits"]:
            R = math.hypot(x, y); a0 = math.atan2(y, x)
            for j in range(9 if br else 0): a = a0 + math.tau * j / 9 + rg.uniform(-.2, .2); self.sh.append((t, R, a, rg.uniform(.25, .5), rg.uniform(40, 150), rg.uniform(-1.4, 1.4), rg.uniform(.22, .42), self.rc(c)))
            for _ in range(7): q = a0 + math.pi + rg.uniform(-1.1, 1.1); sp = rg.uniform(160, 560); self.parts.append((t, x, y, sp * math.cos(q), sp * math.sin(q), self.rc(c), rg.uniform(2, 4), rg.uniform(.2, .42)))
        if s["free"]:
            for j in range(170): a = rg.uniform(0, math.tau); sp = rg.uniform(120, 1000); self.parts.append((self.end + rg.uniform(0, .12), 150 * math.cos(a), 150 * math.sin(a), sp * math.cos(a), sp * math.sin(a) - 160, self.col[j % k], rg.uniform(3, 6), rg.uniform(1.1, 2.6)))

    def rc(self, i): return (236, 242, 255) if self.s["need"][i] > 1 else self.col[i]      # Silber = mehrere Treffer

    def frame(self, t):
        s = self.s; fi = min(len(s["path"]) - 1, int(t * FPS)); bx, by, cur = s["path"][fi]; F, SH = 2 << 4, 4; L = np.zeros((H * 2, W * 2, 3), np.uint8); k = self.k
        P = lambda x, y: (int(round((CX + x) * F)), int(round((CY + y) * F)))
        tt = min(t, s["trap"]) if s["trap"] else t; inn = s["inner"][min(fi, len(s["inner"]) - 1)] if cur < k else 0; hs = [h for h in s["hits"] if h[0] <= t]; last = hs[-1] if hs else None; todo = s["need"][cur] - sum(h[1] == cur for h in hs[-HARD:]) if cur < k else 0; fl = math.exp(-(t - last[0]) * 14) if last else 0
        if cur < k:
            if s["trap"] and t >= s["trap"]: inn = TRAP
            for i in range(cur, k):
                R = inn + (i - cur) * GAP
                if R > VIEW + 26: break
                a = C.clamp((VIEW + 26 - R) / 70); act = i == cur; hard = s["need"][i] > 1; dim = (1 if act else .74 if hard else .46 + .1 * ((i - cur) % 2)) * a; col = tuple(v * dim for v in K.mix(self.rc(i), (255, 255, 255), .55 * fl if act else 0))
                cv2.circle(L, P(0, 0), int(R * F), col, 2 * (TH + 5 if act and hard else TH + 3 if act or hard else TH - 1), cv2.LINE_AA, SH)
                if act: cv2.circle(L, P(0, 0), int(R * F), K.ints(K.mix(col, (255, 255, 255), .6)), 5, cv2.LINE_AA, SH)
        for t0, R, a, w, sp, spin, life, col in self.sh:
            u = (t - t0) / life
            if 0 <= u < 1:
                dt = t - t0; r2 = R + sp * dt; q = np.linspace(-w / 2, w / 2, 7) * (1 - .6 * u) + a + spin * dt
                pl = np.stack([(CX + r2 * np.cos(q)) * F, (CY + r2 * np.sin(q) + 300 * dt * dt) * F], 1).round().astype(np.int32); cv2.polylines(L, [pl], False, tuple(v * (1 - u) for v in K.mix(col, (255, 255, 255), .35)), max(2, int(2 * TH * (1 - .5 * u))), cv2.LINE_AA, SH)
        bc = self.col[min(cur, k - 1)]; tr = s["path"][max(0, fi - 9):fi + 1]; m = len(tr)
        for j in range(1, m): u = j / m; cv2.line(L, P(*tr[j - 1][:2]), P(*tr[j][:2]), tuple(v * (.08 + .7 * u * u) for v in bc), max(3, int(4 * BR * .9 * u ** .8)), cv2.LINE_AA, SH)
        for t0, x, y, vx, vy, col, sz, life in self.parts:
            u = (t - t0) / life
            if 0 <= u < 1: dt = t - t0; cv2.line(L, P(x + vx * dt * .9, y + vy * dt * .9 + 260 * dt * dt), P(x + vx * dt, y + vy * dt + 300 * dt * dt), tuple(v * (1 - u) for v in K.mix(col, (255, 255, 255), .4)), max(2, int(sz * 2.8)), cv2.LINE_AA, SH)
        if abs(by) < 1400 and abs(bx) < 900: cv2.circle(L, P(bx, by), BR * F, K.ints(K.mix(bc, (255, 255, 255), .55)), -1, cv2.LINE_AA, SH); cv2.circle(L, P(bx, by), int(BR * .62 * F), (255, 255, 255), -1, cv2.LINE_AA, SH)
        L = cv2.resize(L, (W, H), interpolation=cv2.INTER_AREA); sm = cv2.resize(L, (W // 4, H // 4), interpolation=cv2.INTER_AREA); g1 = cv2.GaussianBlur(sm, (0, 0), 3); g2 = cv2.GaussianBlur(sm, (0, 0), 15)
        f = cv2.add(cv2.add(self.bg, cv2.resize(cv2.addWeighted(g1, .7, g2, .8 + .3 * fl, 0), (W, H))), L); Wt = (255, 255, 255); left = k - cur; hot = K.ints(K.mix(self.col[min(cur, k - 1)], Wt, .15)); silver = cur < k and s["need"][cur] > 1
        if t < self.end:
            if left == 1: self.put(f, "LAST RING!", 150, (255, 90, 90), 232, 8, 1, 1 + .04 * math.sin(t * 20)); self.put(f, f"{todo} MORE HIT" + "S" * (todo != 1), 84, Wt, 358, 6)
            elif silver: self.put(f, f"SILVER: {todo} HIT" + "S" * (todo != 1), 112, (236, 242, 255), 268, 7, 1, 1 + .06 * fl)
            else: self.put(f, "CAN 1 BALL BREAK", 84, Wt, 215, 5); self.put(f, f"{k} RINGS?", 132, hot, 330, 7)
            self.put(f, "RINGS LEFT", 46, (235, 235, 245), 1472, 3); self.put(f, str(left), 160, hot, 1580, 7, 1, 1 + .14 * fl)
        else:
            u = t - self.end; e = C.ease_out(min(1, u / .3)); ok = s["free"]
            self.put(f, "IT'S OUT!" if ok else "TRAPPED!", 176, (120, 255, 165) if ok else (255, 80, 80), 268, 8, e, .6 + .4 * e)
            if u > .5: self.put(f, f"ALL {k} RINGS BROKEN" if ok else f"{todo} HIT{'S' * (todo != 1)} SHORT!" if left == 1 else f"{left} RINGS LEFT", 80, Wt, 1500, 6, C.clamp((u - .5) * 4))
            if u > 1.1: self.put(f, "Was your guess right?", 62, (235, 235, 245), 1602, 4, C.clamp((u - 1.1) * 4))
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n); k = self.k; e = self.end; prev = -1
        for j, (t, c, x, y, v, br) in enumerate(self.s["hits"]):
            soft = .6 if t - prev < .07 else 1; prev = t
            if self.s["need"][c] > 1: S.bell(t, 1568 if br else 1175, .5 if br else .22, .13 * soft, .5 * x / 460); S.thump(t, .3 if br else .16, 80)
            S.bell(t, B.note(int(c / k * 9) + [0, 2, 1, 3, 2, 4][j % 6]), .38, (.10 + .08 * v) * soft, .7 * x / 460)
            if c % 10 == 9: S.thump(t, .32, 62)
        S.thump(e, .6)
        if self.s["free"]: S.fanfare(e + .08)
        else:
            for m, z in enumerate((4, 2, 1, 0)): S.bell(e + .12 + m * .16, B.note(z) / 2, .9, .2)
        S.save(path)


def make(ep, out, preview=None):
    K.merke(ep)
    n = ep["n"]; k = number(n)
    if preview is None: K.render(Video(n), out, 25)   # viele feine Linien: sonst über 20 MB
    T = [f"Can 1 Ball Break {k} Rings? 😳", f"{k} Rings, 1 Ball – Does It Get Out? 🌀", f"{k} Rings Are Closing In On 1 Ball 😬", f"{k} Rings To Break, And The Last One Is Silver 🔊", f"1 Ball vs {k} Closing Rings 🟡",
         f"Out Or Trapped? {k} Rings, 1 Ball 🤔", f"{k} Rings… And It Keeps Getting Tighter 😱", f"Will It Smash All {k} Rings In Time? 🔥"]
    d = (f"{k} rings are closing in. Every hit breaks one, but silver rings take five hits. Does the ball get out, or does it end up trapped? Guess before the end 👇\n\nComputer physics simulation made by The Bounce Lab.\n\n#shorts #satisfying #oddlysatisfying #physics #simulation #bouncelab")
    return {"title": T[(n + ep.get("tshift", 0)) % len(T)] + " #shorts", "description": d, "tags": ["satisfying", "oddly satisfying", "physics simulation", "bouncing ball", "ball escape", "simulation"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(dauer=v.dur, ringe=v.k, frei=v.s["free"], zerbrochen=sum(h[5] for h in v.s["hits"]), ende=round(v.end, 1), engste=round(min(v.s["inner"][:int(v.end * FPS)]), 0), weiteste=round(max(v.s["inner"][:int(v.end * FPS)]), 0)))
