"""Pick A Kingdom – long video (1920x1080, ~9:30): 12 fictional kingdoms, 1 island, 1,000 years, chapters.

Usage: python3 tools/kingdom_long.py OUT.mp4 [--seed N] [--preview 3,95,400]   (thumbnail: OUT_thumb.png)
Fable-Gliederung 13.12.2026: Hook (Vorschau Jahr 990, Sieger verdeckt) -> Pick your color -> 6 Kapitel -> Sieger + Statistik.
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from kingdom import noise, SYL1, SYL2

W, H, FPS = 1920, 1080, 30
GW, GH, PX = 92, 62, 12            # map grid -> 1104 x 744 px
MX, MY = 70, 230
SEA1, SEA2, GOLD, WHITE, MUTED = (18, 52, 92), (30, 86, 140), (255, 198, 60), (250, 245, 235), (175, 185, 215)
COLS = [(231, 76, 60), (52, 152, 219), (46, 204, 113), (241, 196, 15), (155, 89, 182), (230, 126, 34),
        (26, 188, 156), (236, 112, 180), (149, 165, 166), (120, 72, 40), (0, 90, 200), (190, 255, 90)]
CNAMES = ["Red", "Blue", "Green", "Yellow", "Purple", "Orange", "Teal", "Pink", "Silver", "Brown", "Navy", "Lime"]
K = 12
STEPS = 2600                      # simulation steps for 1,000 years
FLIP, SNOW = 0.11, 0.7            # conquest rate, size advantage
PENTA = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3, 784.0, 880.0, 1046.5, 1174.7]

# timeline (seconds): (t_start, t_end, year_start, year_end, chapter title)
HOOK, PICK = 6.0, 30.0
CHAPTERS = [(30, 105, 0, 150, "LAND GRAB"), (105, 180, 150, 300, "FIRST WARS"), (180, 270, 300, 500, "ALLIANCES & RIVALS"),
            (270, 360, 500, 700, "THE GREAT COLLAPSE"), (360, 450, 700, 850, "FINAL FOUR?"), (450, 525, 850, 1000, "THE LAST WAR")]
T_END = 525.0
DUR = 570.0


class World:
    def __init__(self, seed):
        rng = np.random.default_rng(seed); self.rng = rng
        y, x = np.mgrid[0:GH, 0:GW].astype(np.float32)
        d = np.sqrt(((x / GW - 0.5) / 0.47) ** 2 + ((y / GH - 0.5) / 0.47) ** 2)
        self.land = (d + (noise(rng, GH, GW, 16) - 0.5) * 0.7) < 1.0
        ys, xs = np.where(self.land)
        pts = [int(rng.integers(len(xs)))]
        for _ in range(K - 1):
            dd = np.min([(xs - xs[p]) ** 2 + (ys - ys[p]) ** 2 for p in pts], axis=0)
            pts.append(int(np.argmax(dd * rng.uniform(0.8, 1.0, len(dd)))))
        dist = np.stack([(x - xs[p]) ** 2 + (y - ys[p]) ** 2 + noise(rng, GH, GW, 9) * 80 for p in pts])
        own = dist.argmin(0).astype(np.int16); own[~self.land] = -1
        names = []
        while len(names) < K:
            nm = SYL1[int(rng.integers(len(SYL1)))] + SYL2[int(rng.integers(len(SYL2)))]
            if nm not in names: names.append(nm)
        self.names = names
        self.str = rng.uniform(0.85, 1.15, K)
        self.states, self.events, self.years = self._simulate(own)
        self.nland = int(self.land.sum())
        self.sizes = np.array([[(s == i).sum() for i in range(K)] for s in self.states])

    def _simulate(self, own):
        rng = self.rng; states, events, years = [own.copy()], [], [0.0]
        strength = self.str.copy(); mood = np.ones(K); mood_t = np.zeros(K)
        ev_years = sorted(list(rng.uniform(60, 980, 9)) + [rng.uniform(520, 600)])  # one big event in the collapse chapter
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        for s in range(1, STEPS + 1):
            year = 1000 * s / STEPS
            sizes = np.array([(own == i).sum() for i in range(K)], np.float32)
            alive = [i for i in range(K) if sizes[i] > 0]
            if ev_years and year >= ev_years[0] and len(alive) > 1:
                ey = ev_years.pop(0)
                if 500 <= ey <= 620:   # the great collapse hits the current leader
                    tgt = int(np.argmax(sizes)); kind = ["PLAGUE", "CIVIL WAR"][int(rng.integers(2))]
                else:
                    tgt = alive[int(rng.integers(len(alive)))]
                    kind = ["PLAGUE", "GOLDEN AGE", "CIVIL WAR", "GREAT GENERAL", "REBELLION"][int(rng.integers(5))]
                mood[tgt] = {"PLAGUE": 0.4, "GOLDEN AGE": 1.8, "CIVIL WAR": 0.5, "GREAT GENERAL": 2.0, "REBELLION": 0.6}[kind]
                mood_t[tgt] = 140
                events.append((s, int(year), kind, tgt))
            mood_t -= 1; mood[mood_t <= 0] = 1.0
            power = strength * mood * (1 + SNOW * np.sqrt(sizes / max(1, sizes.max())))
            dy, dx = dirs[int(rng.integers(4))]
            nb = np.roll(np.roll(own, dy, 0), dx, 1)
            cand = (own >= 0) & (nb >= 0) & (nb != own)
            if cand.any():
                pa = power[np.clip(nb, 0, None)]; pd = power[np.clip(own, 0, None)]
                flip = cand & (rng.random(own.shape) < FLIP * pa / (pa + pd))
                own = np.where(flip, nb, own)
            states.append(own.copy()); years.append(year)
        return states, events, years

    def step_for_year(self, year):
        return int(round(min(1000, max(0, year)) / 1000 * STEPS))


def drama(w):
    sz = w.sizes; n = len(sz)
    lead = sz.argmax(1)
    changes = int((lead[1:] != lead[:-1]).sum())
    alive850 = int((sz[w.step_for_year(850)] > 0).sum()); alive_end = int((sz[-1] > 0).sum())
    top = np.sort(sz[-1])[::-1]; margin = (top[0] - top[1]) / w.nland
    late = len(set(lead[int(n * 0.7):]))
    return (min(changes, 12) + 3 * (late > 1) + 2 * (3 <= alive850 <= 6) + 2 * (alive_end >= 2) + 2 * (margin < 0.12)), -margin


class Video:
    def __init__(self, seed):
        best = None
        for j in range(8):
            w = World(seed + 7919 * j); sc = drama(w)
            if best is None or sc > best[0]: best = (sc, w)
        self.w = w = best[1]
        self.lead = w.sizes.argmax(1)
        self.pal = np.zeros((K + 1, 3), np.uint8); self.pal[0] = SEA2
        for i, c in enumerate(COLS): self.pal[i + 1] = c
        self.bg = Image.new("RGBA", (W, H), (10, 14, 28, 255))
        d = ImageDraw.Draw(self.bg)
        for yy in range(H):
            k = yy / H; d.line([(0, yy), (W, yy)], fill=(int(10 + 10 * k), int(14 + 14 * k), int(28 + 22 * k), 255))
        self.name_spr = [C.text_sprite(n, C.F_BOLD, 30, WHITE) for n in w.names]
        self.cname_spr = [C.text_sprite(c, C.F_MED, 22, MUTED) for c in CNAMES]
        self._map_cache = (None, None)
        # deaths: step where a kingdom reaches 0
        self.death = {}
        for i in range(K):
            z = np.nonzero(w.sizes[:, i] == 0)[0]
            if len(z): self.death[i] = int(z[0])
        self.winner = int(w.sizes[-1].argmax())
        self.max_share = [(w.sizes[:, i].max() / w.nland, int(w.years[int(w.sizes[:, i].argmax())])) for i in range(K)]
        self.lead_years = [int(round((self.lead == i).sum() / STEPS * 1000)) for i in range(K)]
        self.sfx = self._sfx()

    # ---- timeline
    def year_at(self, t):
        if t < HOOK: return 990.0
        if t < PICK: return 0.0
        for a, b, y0, y1, _ in CHAPTERS:
            if a <= t < b:
                u = (t - a) / (b - a)
                if y1 == 1000:  # slow motion over the last 20 years
                    split = 0.72
                    return y0 + (980 - y0) * (u / split) if u < split else 980 + 20 * (u - split) / (1 - split)
                return y0 + (y1 - y0) * u
        return 1000.0

    def chapter_at(self, t):
        for k, (a, b, y0, y1, nm) in enumerate(CHAPTERS):
            if a <= t < b: return k, a, y0, y1, nm
        return None

    def _sfx(self):
        ev = []; prev_lead = None
        for k, (a, b, y0, y1, nm) in enumerate(CHAPTERS):
            ev += [(a + 0.05, 523.3, 0.8), (a + 0.2, 659.3, 0.7), (a + 0.35, 784.0, 0.7)]
        t = PICK
        while t < T_END:
            s = self.w.step_for_year(self.year_at(t)); ld = int(self.lead[s])
            if prev_lead is not None and ld != prev_lead: ev.append((t, PENTA[ld], 0.8))
            prev_lead = ld; t += 0.5
        for i, st in self.death.items():
            yr = self.w.years[st]; tt = self.time_of_year(yr)
            if tt: ev.append((tt, 130.8, 0.9))
        ev += [(T_END + 0.3, 784, 1.0), (T_END + 0.45, 1046, 0.9), (T_END + 0.6, 1318, 0.8)]
        return ev

    def time_of_year(self, yr):
        for a, b, y0, y1, _ in CHAPTERS:
            if y0 <= yr < y1 or (y1 == 1000 and yr >= y0):
                if y1 == 1000:
                    split = 0.72
                    u = (yr - y0) / (980 - y0) * split if yr < 980 else split + (yr - 980) / 20 * (1 - split)
                else:
                    u = (yr - y0) / (y1 - y0)
                return a + u * (b - a)
        return None

    # ---- drawing
    def map_img(self, s):
        if self._map_cache[0] == s: return self._map_cache[1]
        own = self.w.states[s]
        rgb = self.pal[(own + 1).astype(np.uint8)]
        b = np.zeros(own.shape, bool)
        b[:-1] |= own[:-1] != own[1:]; b[:, :-1] |= own[:, :-1] != own[:, 1:]
        rgb = np.where((b & (own >= 0))[..., None], (rgb * 0.55).astype(np.uint8), rgb)
        im = Image.fromarray(rgb, "RGB").resize((GW * PX, GH * PX), Image.NEAREST).convert("RGBA")
        grid = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(grid)
        for x in range(0, im.width, PX): gd.line([(x, 0), (x, im.height)], fill=(0, 0, 0, 22))
        for y in range(0, im.height, PX): gd.line([(0, y), (im.width, y)], fill=(0, 0, 0, 22))
        im.alpha_composite(grid)
        self._map_cache = (s, im); return im

    def panel(self, fr, s, hide=False, alive_only=False):
        sz = self.w.sizes[s]; order = sorted(range(K), key=lambda i: (-sz[i], i))
        x0, y0, rh = 1250, 190, 64
        C.rrect(fr, [x0 - 30, y0 - 50, W - 40, y0 + K * rh + 10], 28, fill=(0, 0, 0, 120))
        C.paste(fr, C.text_sprite("RANKING", C.F_BLACK, 30, GOLD), x0 + 300, y0 - 22)
        mx = max(1, sz.max())
        for r, i in enumerate(order):
            y = y0 + 20 + r * rh; dead = sz[i] == 0
            a = 90 if dead else 255
            C.rrect(fr, [x0, y, x0 + 40, y + 40], 8, fill=COLS[i] + (a,), outline=(255, 255, 255, 180), width=3)
            if hide and r < 2:
                C.paste(fr, C.text_sprite("? ? ?", C.F_BOLD, 30, WHITE), x0 + 60, y + 20 - 16, center=False) if False else fr.alpha_composite(C.text_sprite("? ? ?", C.F_BOLD, 30, WHITE), (x0 + 58, y + 2))
            else:
                fr.alpha_composite(self.name_spr[i], (x0 + 58, y - 2)); fr.alpha_composite(self.cname_spr[i], (x0 + 60, y + 32))
            bw = int(260 * sz[i] / mx)
            C.rrect(fr, [x0 + 250, y + 10, x0 + 250 + 260, y + 30], 10, fill=(255, 255, 255, 30))
            if bw > 4: C.rrect(fr, [x0 + 250, y + 10, x0 + 250 + bw, y + 30], 10, fill=COLS[i] + (255,))
            txt = "OUT" if dead else f"{100 * sz[i] / self.w.nland:.0f}%"
            ps = C.text_sprite(txt, C.F_BOLD, 28, (255, 120, 110) if dead else (220, 228, 240))
            fr.alpha_composite(ps, (x0 + 610 - ps.width, y + 4))

    def frame(self, t):
        fr = self.bg.copy()
        year = self.year_at(t); s = self.w.step_for_year(year)
        C.rrect(fr, [MX - 18, MY - 18, MX + GW * PX + 18, MY + GH * PX + 18], 26, fill=SEA1 + (255,))
        fr.alpha_composite(self.map_img(s), (MX, MY))
        if t < HOOK:   # hook: year 990, two leaders almost level, names hidden
            self.panel(fr, s, hide=True)
            C.paste(fr, C.shadowed(C.text_sprite("YEAR 990", C.F_BLACK, 92, WHITE)), MX + GW * PX / 2, 110)
            k = C.ease_out(t / 0.4)
            C.paste(fr, C.shadowed(C.block_sprite("1,000 YEARS. 12 KINGDOMS. ONLY 1 WINS.", C.F_BLACK, 1100, 64, 40, GOLD, 1, stroke=4)), MX + GW * PX / 2, MY + GH * PX / 2, k)
            C.paste(fr, C.shadowed(C.text_sprite("But who? Let's go back to year 0…", C.F_BOLD, 46, WHITE)), MX + GW * PX / 2, MY + GH * PX / 2 + 90, C.clamp((t - 2.5) / 0.4))
            return fr
        if t < PICK:   # pick your color
            self.panel(fr, s)
            lt = t - HOOK
            C.paste(fr, C.shadowed(C.text_sprite("PICK YOUR COLOR", C.F_BLACK, 92, WHITE)), MX + GW * PX / 2, 110, 1, 1 + 0.03 * math.sin(t * 5))
            C.paste(fr, C.shadowed(C.block_sprite("Comment it now – biggest kingdom at year 1000 wins", C.F_BOLD, 1100, 40, 30, GOLD, 1)), MX + GW * PX / 2, 180)
            # 12 colour cards over the map, popping in one by one
            for i in range(K):
                p = C.ease_out((lt - 0.35 * i) / 0.4)
                if p <= 0: continue
                cx = MX + 110 + (i % 6) * 177; cy = MY + 200 + (i // 6) * 300
                C.rrect(fr, [cx - 75, cy - 95, cx + 75, cy + 95], 22, fill=(0, 0, 0, int(170 * p)), outline=COLS[i] + (int(255 * p),), width=6)
                C.rrect(fr, [cx - 45, cy - 70, cx + 45, cy + 20], 16, fill=COLS[i] + (int(255 * p),))
                C.paste(fr, C.text_sprite(CNAMES[i].upper(), C.F_BLACK, 30, WHITE), cx, cy + 55, p)
            if lt > 18:
                C.paste(fr, C.shadowed(C.text_sprite("Got your color? The war begins…", C.F_BLACK, 56, WHITE)), MX + GW * PX / 2, MY + GH * PX + 60, C.clamp((lt - 18) / 0.5))
            return fr
        # running simulation
        self.panel(fr, s)
        C.paste(fr, C.shadowed(C.text_sprite(f"YEAR {int(year)}", C.F_BLACK, 92, WHITE)), MX + 230, 110)
        C.rrect(fr, [MX + 480, 98, MX + GW * PX, 122], 12, fill=(255, 255, 255, 40))
        C.rrect(fr, [MX + 480, 98, MX + 480 + max(24, int((GW * PX - 480) * year / 1000)), 122], 12, fill=GOLD + (255,))
        ch = self.chapter_at(t)
        if ch:
            k_, a, y0, y1, nm = ch
            C.paste(fr, C.text_sprite(f"CHAPTER {k_ + 1}/6 · YEARS {y0}–{y1}: {nm}", C.F_BOLD, 30, MUTED), MX + 480 + (GW * PX - 480) / 2, 160)
            lt = t - a
            if lt < 3.2:   # chapter card
                al = C.clamp(lt / 0.3) * C.clamp((3.2 - lt) / 0.5)
                fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(120 * al))))
                C.paste(fr, C.shadowed(C.text_sprite(f"CHAPTER {k_ + 1}", C.F_BLACK, 60, GOLD)), W / 2, 420, al)
                C.paste(fr, C.shadowed(C.text_sprite(nm, C.F_BLACK, 120, WHITE)), W / 2, 530, al, 1 + 0.05 * (1 - C.ease_out(lt / 0.4)))
                C.paste(fr, C.shadowed(C.text_sprite(f"Years {y0}–{y1}", C.F_BOLD, 50, MUTED)), W / 2, 640, al)
            if k_ == 2 and 40 < lt < 48:   # mid check-in
                al = C.clamp((lt - 40) / 0.4) * C.clamp((48 - lt) / 0.5)
                C.paste(fr, C.shadowed(C.block_sprite("Is your color still alive? Comment ✅ or ❌", C.F_BLACK, 1000, 56, 40, WHITE, 1, stroke=4)), MX + GW * PX / 2, MY + GH * PX - 60, al)
        # events
        cur = None
        for (es, ey, kind, tgt) in self.w.events:
            if ey <= year < ey + 25: cur = (ey, kind, tgt)
        if cur:
            ey, kind, tgt = cur
            C.paste(fr, C.shadowed(C.block_sprite(f"Year {ey}: {kind} in {self.w.names[tgt]}", C.F_BLACK, 1060, 46, 34, COLS[tgt], 1, stroke=4)), MX + GW * PX / 2, MY + GH * PX + 52)
        # kingdom fallen
        for i, st in self.death.items():
            dy = year - self.w.years[st]
            if 0 <= dy < 12:
                al = C.clamp(dy / 1.5) * C.clamp((12 - dy) / 3)
                C.paste(fr, C.shadowed(C.block_sprite(f"KINGDOM FALLEN: {self.w.names[i].upper()} ({CNAMES[i]})", C.F_BLACK, 1060, 58, 40, COLS[i], 1, stroke=5)), MX + GW * PX / 2, MY + 60, al)
                break
        # lead change banner
        if s > 0 and t > PICK + 3:
            back = self.w.step_for_year(max(0, year - 8))
            if self.lead[back] != self.lead[s] and not cur:
                nl = int(self.lead[s])
                C.paste(fr, C.shadowed(C.text_sprite(f"NEW LEADER: {self.w.names[nl].upper()}!", C.F_BLACK, 54, COLS[nl], 4)), MX + GW * PX / 2, MY + GH * PX + 52)
        if T_END - 22 < t < T_END:
            C.paste(fr, C.shadowed(C.text_sprite("FINAL YEARS", C.F_BLACK, 48, (255, 110, 100))), MX + GW * PX - 150, MY + 40, 0.6 + 0.4 * abs(math.sin(t * 3)))
        if t >= T_END:   # winner + stats
            lt = t - T_END; w = self.winner
            fr.alpha_composite(Image.new("RGBA", (W, H), (6, 8, 18, int(232 * C.clamp(lt / 0.6)))))
            C.paste(fr, C.shadowed(C.text_sprite("YEAR 1000", C.F_BLACK, 80, WHITE)), W / 2, 170, C.ease_out(lt / 0.4))
            C.paste(fr, C.shadowed(C.text_sprite(f"{self.w.names[w].upper()} WINS", C.F_BLACK, 150, COLS[w], 6)), W / 2, 320, C.ease_out((lt - 0.5) / 0.4), 1 + 0.04 * math.sin(lt * 4))
            C.paste(fr, C.shadowed(C.text_sprite(f"({CNAMES[w]})", C.F_BOLD, 60, WHITE)), W / 2, 450, C.ease_out((lt - 0.9) / 0.4))
            big = max(range(K), key=lambda i: self.max_share[i][0]); lng = max(range(K), key=lambda i: self.lead_years[i])
            changes = int((self.lead[1:] != self.lead[:-1]).sum())
            stats = [f"Biggest empire ever: {self.w.names[big]} – {100 * self.max_share[big][0]:.0f}% of the island (year {self.max_share[big][1]})",
                     f"Longest in the lead: {self.w.names[lng]} – {self.lead_years[lng]} years",
                     f"Lead changes: {changes}   ·   Kingdoms fallen: {len(self.death)}"]
            for j, st in enumerate(stats):
                C.paste(fr, C.shadowed(C.text_sprite(st, C.F_BOLD, 40, WHITE)), W / 2, 580 + j * 70, C.ease_out((lt - 2.0 - 0.6 * j) / 0.4))
            C.paste(fr, C.shadowed(C.text_sprite("Did your color win? Comment it below!", C.F_BLACK, 60, GOLD)), W / 2, 850, C.ease_out((lt - 5) / 0.4))
            C.paste(fr, C.shadowed(C.text_sprite("New kingdom wars every day on @PickAKingdom", C.F_BOLD, 40, MUTED)), W / 2, 940, C.ease_out((lt - 6) / 0.4))
        C.paste(fr, C.text_sprite("Fictional kingdoms · random computer simulation", C.F_MED, 24, (150, 160, 190)), MX + GW * PX / 2, H - 28, 0.9)
        return fr

    def thumbnail(self, out):
        s = self.w.step_for_year(420)
        th = Image.new("RGBA", (1920, 1080), (12, 18, 36, 255))
        m = self.map_img(s).resize((int(GW * PX * 1.3), int(GH * PX * 1.3)), Image.NEAREST)
        th.alpha_composite(m, (1920 - m.width + 60, (1080 - m.height) // 2))
        sh = Image.new("RGBA", th.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
        for x in range(0, 1000): d.line([(x, 0), (x, 1080)], fill=(8, 12, 26, int(255 * C.clamp(1 - (x - 650) / 350))))
        th.alpha_composite(sh)
        C.paste(th, C.shadowed(C.text_sprite("PICK 1", C.F_BLACK, 235, WHITE, 8)), 460, 420)
        C.paste(th, C.shadowed(C.text_sprite("1,000 YEARS", C.F_BLACK, 112, GOLD, 6)), 460, 640)
        for i in range(K):
            C.rrect(th, [112 + i * 58, 790, 112 + i * 58 + 46, 836], 10, fill=COLS[i] + (255,), outline=(255, 255, 255, 230), width=3)
        th.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out)


def render(out, seed=2026, preview=None):
    v = Video(seed)
    if preview:
        for t in preview: v.frame(t).convert("RGB").save(f"{out}_{t:06.1f}.png")
        v.thumbnail(out.replace(".mp4", "") + "_thumb.png"); return v
    wav = out + ".wav"
    C.music(wav, DUR + 0.5, "epic", seed)
    C.add_sfx(wav, v.sfx)
    tmp = out + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "900k", "-maxrate", "1100k", "-bufsize", "2M",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    last = None; last_t = None
    for k in range(int(DUR * FPS)):
        t = k / FPS
        p.stdin.write(v.frame(t).convert("RGB").tobytes())
    p.stdin.close(); ok = p.wait() == 0
    os.remove(wav)
    if ok: os.replace(tmp, out)
    v.thumbnail(out.replace(".mp4", "") + "_thumb.png")
    return v


def meta(v):
    w = v.w
    ch = "\n".join(f"{int(a) // 60}:{int(a) % 60:02d} Years {y0}–{y1}: {nm.title()}" for a, b, y0, y1, nm in CHAPTERS)
    desc = ("12 fictional kingdoms. One island. 1,000 years of wars, plagues, golden ages and rebellions – and only the biggest kingdom at year 1000 wins.\n"
            "Pick your color in the first 30 seconds and comment it! Did your kingdom survive?\n\n"
            f"0:00 Pick your color\n{ch}\n{int(T_END) // 60}:{int(T_END) % 60:02d} The winner & stats\n\n"
            "All kingdoms, names and events are fictional – a random computer simulation made by Pick A Kingdom. New kingdom wars every day.\n\n"
            "#mapsimulation #pickacolor #simulation")
    return {"title": "12 Kingdoms, 1 Island, 1,000 Years – Pick Your Color", "description": desc,
            "tags": ["kingdom simulation", "map simulation", "pick a color", "1000 years", "fantasy map", "simulation", "kingdoms"], "kids": "no"}


if __name__ == "__main__":
    out = sys.argv[1]; seed = 2026; prev = None
    if "--seed" in sys.argv: seed = int(sys.argv[sys.argv.index("--seed") + 1])
    if "--preview" in sys.argv: prev = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]
    v = render(out, seed, prev)
    print("winner", v.w.names[v.winner], CNAMES[v.winner], "deaths", len(v.death), "changes", int((v.lead[1:] != v.lead[:-1]).sum()),
          "alive850", int((v.w.sizes[v.w.step_for_year(850)] > 0).sum()), "alive_end", int((v.w.sizes[-1] > 0).sum()))
    print(meta(v)["description"])
