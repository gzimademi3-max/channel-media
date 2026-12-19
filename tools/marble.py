"""Pick A Marble: colored marbles race down a winding track. Pick a color, watch the race, winner screen."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import common as C

W, H, FPS = C.W, C.H, C.FPS
DUR, T_RACE, T_FINISH = 24.0, 0.6, 19.5
MARBLES = [("RED", (255, 71, 87)), ("GREEN", (46, 213, 115)), ("BLUE", (30, 144, 255)), ("YELLOW", (255, 205, 40)),
           ("PURPLE", (165, 94, 234)), ("ORANGE", (255, 127, 60)), ("PINK", (255, 120, 190)), ("CYAN", (0, 220, 230))]
THEMES = [((14, 16, 34), (36, 22, 70), (88, 92, 140)), ((8, 24, 18), (16, 60, 40), (90, 130, 100)),
          ((30, 14, 10), (70, 30, 20), (150, 100, 80)), ((10, 18, 32), (20, 50, 90), (110, 140, 190)),
          ((20, 20, 20), (45, 45, 45), (130, 130, 130))]
R = 42


def sprite(col):
    s = R * 2 + 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(R, 0, -1):
        k = i / R
        d.ellipse([s / 2 - i, s / 2 - i, s / 2 + i, s / 2 + i], fill=tuple(int(c * (0.55 + 0.45 * (1 - k))) for c in col) + (255,))
    d.ellipse([s / 2 - R * 0.55, s / 2 - R * 0.6, s / 2 - R * 0.05, s / 2 - R * 0.15], fill=(255, 255, 255, 170))
    return im


class Race:
    def __init__(self, n, seed=None):
        rng = random.Random(7000 + n if seed is None else seed); self.rng = rng
        self.long = n % 2 == 1
        self.Tf = 46.0 if self.long else T_FINISH
        self.dur = self.Tf + 4.5
        self.k = rng.choice([5, 6, 6])  # 13.12. (Fable): 5-6 marbles, easier to follow
        self.m = MARBLES[:self.k] if n % 2 == 0 else rng.sample(MARBLES, self.k)
        self.theme = THEMES[n % len(THEMES)]
        # winding track (world coords: x in [0,W], y grows downwards)
        L = 17000 if self.long else 9000
        ys = np.arange(0, L, 6.0)
        amp = 300 + 80 * np.sin(ys / 2300 + rng.random() * 6)
        xs = W / 2 + amp * np.sin(ys / rng.uniform(520, 760) + rng.random() * 6)
        seg = np.hypot(np.diff(xs), np.diff(ys)); s = np.concatenate([[0], np.cumsum(seg)])
        self.xs, self.ys, self.s = xs, ys, s; self.L = s[-1] - 200
        # obstacles along track
        self.zones = []
        for z in np.linspace(900, self.L - 900, rng.randint(6, 9)):
            self.zones.append((z + rng.uniform(-200, 200), rng.choice(["boost", "trap", "boost", "trap", "bump"])))
        # simulate progress
        dt = 1 / FPS
        k = self.k
        pos = np.zeros(k); v = np.array([rng.uniform(330, 360) for _ in range(k)])
        lane = np.linspace(-62, 62, k); rng.shuffle(lane); self.lane = lane
        self.hist = []; self.finish = [None] * k
        self.sfx = []; t = 0.0
        hit = set()
        self.out = {}  # marble index -> race time eliminated
        # 13.12. (Fable): first elimination early (~4 s), then mid-race
        cps = [0.2, 0.6] if k >= 6 else [0.2, 0.65]
        if self.long: cps = [0.15, 0.45, 0.75]
        alive = [True] * k
        while t < 120:
            if cps and pos.max() >= cps[0] * self.L:
                cps.pop(0)
                cand = [i for i in range(k) if alive[i] and self.finish[i] is None]
                if len(cand) > 2:
                    lo = min(cand, key=lambda i: pos[i]); alive[lo] = False; self.out[lo] = t; self.finish[lo] = 1e9
            mean = np.mean([pos[i] for i in range(k) if alive[i]])
            for i in range(k):
                if self.finish[i] is not None: continue
                if rng.random() < 0.04: v[i] += rng.uniform(-40, 40)
                v[i] += (mean - pos[i]) * 0.0009 * dt * FPS  # keep pack together
                v[i] = min(520, max(220, v[i]))
                for zi, (zs, kind) in enumerate(self.zones):
                    if (i, zi) not in hit and pos[i] >= zs:
                        hit.add((i, zi))
                        if kind == "boost": v[i] += rng.uniform(40, 120)
                        elif kind == "trap" and rng.random() < 0.55: v[i] *= rng.uniform(0.45, 0.7)
                        elif kind == "bump": v[i] += rng.uniform(-70, 70)
                pos[i] += v[i] * dt
                if pos[i] >= self.L:
                    pos[i] = self.L; self.finish[i] = t
            self.hist.append(pos.copy())
            t += dt
            if all(f is not None for f in self.finish): break
        self.lead_t = min(self.finish)
        # who led at 60% of the race (for comeback scoring)
        j = min(len(self.hist) - 1, int(0.6 * self.lead_t * FPS)); h = self.hist[j]
        self.mid_rank = sorted([i for i in range(k) if i not in self.out or self.out[i] > 0.6 * self.lead_t], key=lambda i: -h[i])
        self.order = sorted(range(k), key=lambda i: self.finish[i])

    def rt(self, t):
        return (t - T_RACE) / (self.Tf - T_RACE) * self.lead_t

    def at(self, t):
        """progress array at video time t (race time scaled so the winner crosses at self.Tf)."""
        if t < T_RACE: return np.zeros(self.k)
        rt = self.rt(t)
        i = min(len(self.hist) - 1, int(rt * FPS))
        return self.hist[i]

    def xy(self, p, lane):
        j = min(len(self.s) - 2, int(np.searchsorted(self.s, p)))
        x, y = self.xs[j], self.ys[j]
        dx, dy = self.xs[j + 1] - x, self.ys[j + 1] - y; dl = math.hypot(dx, dy) or 1
        return x - dy / dl * lane, y + dx / dl * lane


class Video:
    def __init__(self, n):
        self.n = n
        best = None
        for j in range(8):
            r = Race(n, None if j == 0 else 7000 + n + 104729 * j)
            win = r.order[0]
            score = (2 if win not in r.mid_rank[:2] else 0) + (1 if len(r.out) else 0)
            if best is None or score > best[0]: best = (score, r)
            if score >= 3: break
        self.r = best[1]
        th = self.r.theme
        bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg)
        for y in range(H):
            k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(th[0][i] + (th[1][i] - th[0][i]) * k) for i in range(3)))
        self.bg = bg.convert("RGBA")
        self.spr = [sprite(c) for _, c in self.r.m]
        self.cam = None
        self.sfx = []
        # sfx: winner crossing + boosts
        Tf = self.r.Tf
        self.sfx.append((Tf, 880, 1.0)); self.sfx.append((Tf + 0.12, 1318, 0.8))
        for i, ot in self.r.out.items():
            vt = T_RACE + ot / self.r.lead_t * (Tf - T_RACE); self.sfx.append((vt, 147, 1.0)); self.sfx.append((vt + 0.15, 110, 0.9))
        pass
        self.sfx.append((T_RACE, 990, 0.9))

    def frame(self, t):
        r = self.r
        p = r.at(min(t, r.Tf + 2.5)); rt_now = r.rt(t)
        outnow = {i for i, ot in r.out.items() if rt_now >= ot}
        live = [i for i in range(r.k) if i not in outnow]
        lead, last = p.max(), min(p[i] for i in live)
        ly, sy = r.xy(min(lead, r.L), 0)[1], r.xy(min(last, r.L), 0)[1]
        camy = (ly + sy) / 2 - H * 0.5
        camy = max(camy, ly - H * 0.82)
        camy = min(camy, sy - H * 0.30)
        camy = max(r.ys[0] - 900, camy)
        f = self.bg.copy(); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        # track
        m = (r.ys >= camy - 200) & (r.ys <= camy + H + 200)
        idx = np.nonzero(m)[0]
        if len(idx) > 1:
            col = r.theme[2] + (255,); hl = tuple(min(255, c + 40) for c in r.theme[2]) + (255,)
            for j in idx[::2]:
                x, y = float(r.xs[j]), float(r.ys[j] - camy)
                d.ellipse([x - 100, y - 100, x + 100, y + 100], fill=col)
            for j in idx[::2]:
                x, y = float(r.xs[j]), float(r.ys[j] - camy)
                d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=hl)
        # zones
        for zs, kind in r.zones:
            x, y = r.xy(zs, 0); y -= camy
            if -100 < y < H + 100:
                col = {"boost": (60, 230, 120, 200), "trap": (255, 70, 70, 200), "bump": (255, 200, 60, 200)}[kind]
                d.ellipse([x - 90, y - 26, x + 90, y + 26], fill=col)
                lab = {"boost": "BOOST", "trap": "TRAP", "bump": "BUMP"}[kind]
                d.text((x, y), lab, font=C.font(C.F_BLACK, 34), fill=(0, 0, 0, 230), anchor="mm")
        # finish line
        fx, fy = r.xy(r.L, 0); fy -= camy
        if -100 < fy < H + 100:
            for q in range(12):
                for row in range(2):
                    col = (255, 255, 255, 255) if (q + row) % 2 == 0 else (20, 20, 20, 255)
                    d.rectangle([fx - 120 + q * 20, fy - 20 + row * 20, fx - 100 + q * 20, fy + row * 20], fill=col)
        f.alpha_composite(ov)
        # marbles (draw leaders last)
        for i in np.argsort(p):
            if i in outnow: continue
            x, y = r.xy(p[i], r.lane[i]); y -= camy
            bob = 3 * math.sin(t * 9 + i)
            f.alpha_composite(self.spr[i], (int(x - R - 2), int(y - R - 2 + bob)))
        # HUD: ranking row
        rank = sorted(live, key=lambda i: -p[i]) + sorted(outnow, key=lambda i: -r.out[i])
        C.rrect(f, (40, 110, W - 40, 250), 30, fill=(0, 0, 0, 150))
        gap = (W - 120) / r.k
        small = [im.resize((64, 64), Image.BICUBIC) for im in self.spr]
        for j, i in enumerate(rank):
            cx = 80 + gap * (j + 0.5)
            if i in outnow:
                sm = small[i].copy(); sm.putalpha(sm.getchannel("A").point(lambda a: a // 3)); f.alpha_composite(sm, (int(cx - 32), 128))
                d2 = ImageDraw.Draw(f); d2.line([(cx - 26, 134), (cx + 26, 186)], fill=(255, 70, 70), width=7); d2.line([(cx + 26, 134), (cx - 26, 186)], fill=(255, 70, 70), width=7)
                d2.text((cx, 240), "OUT", font=C.font(C.F_BLACK, 24), fill=(255, 110, 110), anchor="ms")
            else:
                f.alpha_composite(small[i], (int(cx - 32), 128))
                d2 = ImageDraw.Draw(f); d2.text((cx, 240), str(j + 1), font=C.font(C.F_BLACK, 28), fill=(255, 255, 255), anchor="ms")
        # elimination banner
        for i, ot in r.out.items():
            age = rt_now - ot
            sec = age / max(1e-6, r.lead_t) * (r.Tf - T_RACE)
            if 0 <= sec < 1.6 and t < r.Tf:
                C.paste(f, C.text_sprite(f"LAST PLACE OUT: {r.m[i][0]}!", C.F_BLACK, 70, r.m[i][1], 5), W // 2, 330, alpha=C.clamp(sec / 0.15) * C.clamp((1.6 - sec) / 0.3), scale=1 + 0.15 * (1 - C.ease_out(sec / 0.3)), center=True)
            elif 1.6 <= sec < 2.8 and t < r.Tf:
                C.paste(f, C.text_sprite("YOUR PICK STILL IN?", C.F_BLACK, 64, (255, 220, 60), 5), W // 2, 330, alpha=C.clamp((sec - 1.6) / 0.2) * C.clamp((2.8 - sec) / 0.3), center=True)
        # intro
        if t < 2.6:  # hook: race already running, pick fast
            a = 1 - C.clamp((t - 2.1) / 0.5)
            C.paste(f, C.text_sprite("PICK A MARBLE!", C.F_BLACK, 104, (255, 255, 255), 5), W // 2, 420, alpha=a, scale=1 + 0.05 * math.sin(t * 8), center=True)
            C.paste(f, C.text_sprite("Last place gets eliminated!", C.F_BLACK, 62, (255, 220, 60), 5), W // 2, 540, alpha=a, center=True)
        # winner
        if t >= r.Tf:
            w = r.order[0]; name, col = r.m[w]
            k = C.ease_out((t - r.Tf) / 0.6)
            C.rrect(f, (80, 1300, W - 80, 1700), 50, fill=(0, 0, 0, int(190 * k)))
            big = self.spr[w].resize((150, 150), Image.BICUBIC)
            C.paste(f, big, W // 2, 1400, alpha=k, center=True)
            C.paste(f, C.text_sprite(f"{name} WINS!", C.F_BLACK, 110, col, 5), W // 2, 1550, alpha=k, scale=0.8 + 0.2 * k, center=True)
            if t > r.Tf + 1.5:
                C.paste(f, C.text_sprite("Did your marble win? Comment!", C.F_BOLD, 50, (255, 255, 255)), W // 2, 1645, alpha=C.clamp(t - r.Tf - 1.5), center=True)
        return f


def make(ep, out, preview=None):
    v = Video(ep["n"])
    C.render(v.frame, v.r.dur, out, ["playful", "tension", "epic"][ep["n"] % 3], ep["n"], preview, sfx=None if preview else v.sfx)
    k = v.r.k
    T = ["Pick A Marble – But There's A Twist 😳", f"{k} Marbles, Last Place Gets Eliminated 🏁", "Choose Your Marble – Can The Leader Hold On? 😱",
         f"Marble Race: Last Place Is OUT – Pick Yours! 🔴🔵", "Pick A Marble Before The Race Starts 🏁", "Will The Leader Hold On? Pick A Marble 😮",
         f"{k} Marbles, Traps & Eliminations – Who Survives? 🏁", "Marble Elimination Race – Pick Your Color! 🟡", "Can Your Marble Survive The Cut? 🏁",
         "Pick A Marble – The Ending Is Crazy 😱", "Marble Race: Only The Fast Survive 🔴",
         f"{k} Colors, 1 Finish Line – Pick Your Marble 🏁", "Last Place Is Out At Every Checkpoint – Pick One 🔴🔵", "Is Your Marble Still In? Elimination Race 🏁",
         f"Pick 1 Of {k} Marbles – Who Survives The Cuts? 😮", "Marble Race: Who Makes It To The Final? 🟡", "Your Color vs Traps & Boosts – Pick A Marble 🏁",
         "Marble Knockout Race – Pick Your Color 🔴", f"{k} Marbles Enter, 1 Wins – Pick Fast! 😱",
         "Which Marble Avoids Last Place? 🏁", "Don't Finish Last – Pick Your Marble 😬", "Guess The Winning Marble Before The Drop 👀",
         "Would Your Marble Survive The Traps? ⚠️", "Pick A Marble And Hope For A Boost 🚀", "Who Crosses The Line First? Choose A Color 🏁",
         "From Last To First? Pick A Marble 🤔", "Every Checkpoint Cuts One – Is It Yours? ✂️", "Pick A Color – The Track Decides 🎢",
         "Which Color Has The Luck Today? 🍀", "One Wrong Trap And It's Over – Pick A Marble 😱", "Trust Your Marble To The Finish? 🤞",
         "Choose Fast: The Marbles Are Already Rolling 🔴", "Is The First Leader Ever The Winner? Pick One 🏁", "Guess The Top 3 Of This Marble Race 🥇",
         "New Track, New Traps – Pick Your Color 🎢", "How Far Does Your Marble Get? 👀", "Marble Race: Can You Call The Winner? 🏆",
         "Pick Your Marble – No Changing Your Mind 😅", "Which Marble Would You Trust? 🔵", "The Slowest Marble Goes Home – Pick Yours 🏠",
         "Boost Or Trap? Your Marble's Fate 🎲", "Who Gets Cut Next? Marble Race 😮", "Watch Your Color, Not The Leader 👀"]
    title = T[(ep["n"] + ep.get("tshift", 0)) % len(T)] + " #shorts"
    desc = (f"{k} marbles, one winding track full of boosts and traps – and last place gets eliminated. Pick your color in the first 3 seconds – did your marble win? Comment your color! 👇\n\n"
            "All races are computer simulations made by Pick A Marble.\n\n#shorts #marblerace #marblerun #pickacolor #simulation")
    return {"title": title[:100], "description": desc, "tags": ["marble race", "marble run", "pick a color", "marble simulation", "satisfying", "race"], "kids": "no"}
