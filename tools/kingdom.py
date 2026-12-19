"""Pick A Kingdom: fictional pixel-map kingdoms fight for 1,000 years."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import common as C
from common import W, H

SEA1, SEA2, GOLD, WHITE = (18,52,92), (30,86,140), (255,198,60), (250,245,235)
COLS = [(231,76,60),(52,152,219),(46,204,113),(241,196,15),(155,89,182),(230,126,34),(26,188,156),(236,112,180)]
CNAMES = ["Red","Blue","Green","Yellow","Purple","Orange","Teal","Pink"]
SYL1 = ["Val","Kor","Mir","Ash","Dra","Eld","Thar","Bel","Ost","Zan","Ryn","Gal","Mor","Sil","Hav","Cael"]
SYL2 = ["oria","heim","dor","mark","vale","garde","mere","wyn","thas","oss","aria","holt","fell","rion"]
GW, GH, PX = 54, 70, 16
MX, MY = (W - GW * PX) // 2, 420
DUR, T_PICK, T0, T1 = 20.0, 2.0, 0.0, 17.0  # 13.12. (Fable): 24 -> 20 s, pick phase stays 2 s
PENTA = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3]

def noise(rng, h, w, scale, octv=4):
    out = np.zeros((h, w), np.float32); amp = 1.0
    for _ in range(octv):
        g = rng.random((max(2, int(h / scale) + 2), max(2, int(w / scale) + 2))).astype(np.float32)
        out += np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 * amp
        amp *= 0.5; scale /= 2
    return out / out.max()

class World:
    def __init__(self, idx, seed=None):
        rng = np.random.default_rng(5000 + idx if seed is None else seed); self.rng = rng
        k = int(rng.integers(5, 9)); self.k = k
        y, x = np.mgrid[0:GH, 0:GW].astype(np.float32)
        d = np.sqrt(((x / GW - 0.5) / 0.46) ** 2 + ((y / GH - 0.5) / 0.46) ** 2)
        self.land = (d + (noise(rng, GH, GW, 14) - 0.5) * 0.8) < 1.0
        ys, xs = np.where(self.land)
        # spread seeds: farthest-point sampling
        pts = [int(rng.integers(len(xs)))]
        for _ in range(k - 1):
            dd = np.min([(xs - xs[p]) ** 2 + (ys - ys[p]) ** 2 for p in pts], axis=0)
            pts.append(int(np.argmax(dd * rng.uniform(0.7, 1.0, len(dd)))))
        dist = np.stack([(x - xs[p]) ** 2 + (y - ys[p]) ** 2 + noise(rng, GH, GW, 8) * 60 for p in pts])
        own = dist.argmin(0).astype(np.int16); own[~self.land] = -1
        names = set()
        while len(names) < k: names.add(SYL1[int(rng.integers(len(SYL1)))] + SYL2[int(rng.integers(len(SYL2)))])
        self.names = list(names); order = rng.permutation(len(COLS))[:k]
        self.cols = [COLS[i] for i in order]; self.cnames = [CNAMES[i] for i in order]
        self.str = rng.uniform(0.8, 1.2, k)
        self.states, self.events, self.years = self._simulate(own)

    def _simulate(self, own):
        rng = self.rng; states, events, years = [], [], []
        steps = int((T1 - T0) * C.FPS); year = 0.0; per = 1000 / steps
        strength = self.str.copy(); mood = np.ones(self.k); mood_t = np.zeros(self.k)
        ev_years = sorted(rng.uniform(80, 900, 4))
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        for s in range(steps):
            year += per
            alive = [i for i in range(self.k) if (own == i).any()]
            if ev_years and year >= ev_years[0] and len(alive) > 1:
                ev_years.pop(0); tgt = alive[int(rng.integers(len(alive)))]
                kind = ["PLAGUE", "GOLDEN AGE", "CIVIL WAR", "GREAT GENERAL"][int(rng.integers(4))]
                mood[tgt] = {"PLAGUE": 0.45, "GOLDEN AGE": 1.8, "CIVIL WAR": 0.55, "GREAT GENERAL": 2.0}[kind]; mood_t[tgt] = 60
                events.append((s, int(year), kind, tgt))
            mood_t -= 1; mood[mood_t <= 0] = 1.0
            power = strength * mood
            # each kingdom's size gives slight advantage (snowball, but capped)
            sizes = np.array([(own == i).sum() for i in range(self.k)], np.float32)
            power = power * (1 + 0.6 * np.sqrt(sizes / max(1, sizes.max())))
            for _ in range(2):
                dy, dx = dirs[int(rng.integers(4))]
                nb = np.roll(np.roll(own, dy, 0), dx, 1)
                cand = (own >= 0) & (nb >= 0) & (nb != own)
                if cand.any():
                    pa = power[np.clip(nb, 0, None)]; pd = power[np.clip(own, 0, None)]
                    prob = 0.09 * pa / (pa + pd)
                    flip = cand & (rng.random(own.shape) < prob)
                    own = np.where(flip, nb, own)
            states.append(own.copy()); years.append(year)
        return states, events, years

    def ranking(self, own):
        sizes = [(int((own == i).sum()), i) for i in range(self.k)]
        return sorted(sizes, reverse=True)

def drama(w):
    """score a world: late lead change + close finish = good"""
    st = w.states; n = len(st)
    lead = [w.ranking(st[i])[0][1] for i in range(int(n * 0.55), n, 3)]
    late_change = lead[0] != lead[-1] or len(set(lead[len(lead) // 2:])) > 1
    r = w.ranking(st[-1]); land = max(1, w.land.sum())
    margin = (r[0][0] - r[1][0]) / land
    return (2 if late_change else 0) + (1 if margin < 0.10 else 0) + (1 if r[1][0] > 0 else 0), -margin

class Video:
    def __init__(self, idx):
        best = None
        for j in range(6):
            w = World(idx, None if j == 0 else 5000 + idx + 7919 * j)
            sc = drama(w)
            if best is None or sc > best[0]: best = (sc, w)
            if sc[0] >= 4: break
        self.w = best[1]
        st = self.w.states
        self.leaders = [self.w.ranking(x)[0][1] for x in st]
        self.changes = [i for i in range(1, len(st)) if self.leaders[i] != self.leaders[i - 1] and i > len(st) * 0.25]
        # sound: each 0.33 s the kingdom that gained most plays its own note; eliminations get a low tone
        self.sfx = []; step = 10; prev = None; alive_prev = None
        for i in range(0, len(st), step):
            sizes = np.array([(st[i] == c).sum() for c in range(self.w.k)])
            if prev is not None:
                g = sizes - prev; c = int(np.argmax(g))
                if g[c] > 0: self.sfx.append((T0 + i / C.FPS, PENTA[c % len(PENTA)] * (2 if i > len(st) * 0.75 else 1), 0.35))
                for c2 in range(self.w.k):
                    if alive_prev[c2] and sizes[c2] == 0: self.sfx.append((T0 + i / C.FPS, 130.8, 0.9))
            prev = sizes; alive_prev = sizes > 0
        self.sfx += [(T1 + 0.3, 784, 1.0), (T1 + 0.42, 1046, 0.9)]
        self.bg = Image.new("RGBA", (W, H), (12,16,30,255))
        g = np.zeros((H, W, 3), np.float32); yy = np.linspace(0, 1, H)[:, None]
        g[:] = (np.array(SEA2) * (1 - yy * 0.4) + np.array(SEA1) * yy * 0.4)[:, None, :] if False else 0
        self.pal = np.zeros((self.w.k + 1, 3), np.uint8)
        self.pal[0] = SEA2
        for i, c in enumerate(self.w.cols): self.pal[i + 1] = c
        self.pick = C.shadowed(C.text_sprite("PICK A COLOR!", C.F_BLACK, 130, WHITE))
        self.rule = C.shadowed(C.text_sprite("Biggest kingdom at year 1000 wins", C.F_BOLD, 50, GOLD))
        self.handle = C.text_sprite("@PickAKingdom", C.F_MED, 40, (200,210,230))
        self.name_spr = [C.text_sprite(n, C.F_BOLD, 34, WHITE) for n in self.w.names]

    def map_img(self, own):
        idx = (own + 1).astype(np.uint8)
        rgb = self.pal[idx]
        b = np.zeros(own.shape, bool)
        b[:-1] |= own[:-1] != own[1:]; b[:, :-1] |= own[:, :-1] != own[:, 1:]
        land = own >= 0
        rgb = np.where((b & land)[..., None], (rgb * 0.55).astype(np.uint8), rgb)
        im = Image.fromarray(rgb, "RGB").resize((GW * PX, GH * PX), Image.NEAREST).convert("RGBA")
        grid = Image.new("RGBA", im.size, (0,0,0,0)); gd = ImageDraw.Draw(grid)
        for x in range(0, im.width, PX): gd.line([(x, 0), (x, im.height)], fill=(0,0,0,26))
        for y in range(0, im.height, PX): gd.line([(0, y), (im.width, y)], fill=(0,0,0,26))
        im.alpha_composite(grid); return im

    def frame(self, t):
        fr = self.bg.copy()
        st = self.w.states
        si = 0 if t < T0 else min(len(st) - 1, int((t - T0) * C.FPS))
        own = st[si]
        if t < T0:  # initial map: use first state's origin (before fights) ~ state 0
            own = st[0]
        C.rrect(fr, [MX - 16, MY - 16, MX + GW * PX + 16, MY + GH * PX + 16], 26, fill=SEA1 + (255,))
        fr.alpha_composite(self.map_img(own), (MX, MY))
        rank = self.w.ranking(own)
        if t < T_PICK:
            C.paste(fr, self.pick, W/2, 200, 1, 1 + 0.06 * math.sin(t * 6))
            C.paste(fr, self.rule, W/2, 320, 1)
        else:
            year = int(self.w.years[si])
            C.paste(fr, C.shadowed(C.text_sprite(f"YEAR {year}", C.F_BLACK, 120, WHITE)), W/2, 210)
            C.rrect(fr, [190, 300, 890, 314], 7, fill=(255,255,255,50))
            C.rrect(fr, [190, 300, 190 + max(14, int(700 * year / 1000)), 314], 7, fill=GOLD + (255,))
            cur = None
            for (s, y, kind, tgt) in self.w.events:
                if si >= s and si - s < 75: cur = (s, y, kind, tgt)
            if cur:
                s, y, kind, tgt = cur; age = (si - s) / C.FPS
                txt = f"Year {y}: {kind} in {self.w.names[tgt]}"
                spr = C.shadowed(C.block_sprite(txt, C.F_BOLD, 900, 56, 40, self.w.cols[tgt], 2, stroke=3))
                C.paste(fr, spr, W/2, MY + GH * PX + 58, C.clamp(age / 0.3) * C.clamp((2.5 - age) / 0.4))
        if T0 <= t < T1:
            for ci in self.changes:
                age = (si - ci) / C.FPS
                if 0 <= age < 1.2:
                    nl = self.leaders[ci]
                    spr = C.shadowed(C.block_sprite(f"NEW LEADER: {self.w.names[nl].upper()}!", C.F_BLACK, 940, 70, 44, self.w.cols[nl], 1, stroke=4))
                    C.paste(fr, spr, W/2, MY - 40, C.clamp(age / 0.15) * C.clamp((1.2 - age) / 0.3), 1 + 0.15 * (1 - C.ease_out(age / 0.3)))
                    break
        # legend / ranking
        ly = 1660; cols = 2; cw = 470
        for r, (size, i) in enumerate(rank):
            cx = 70 + (r % cols) * (cw + 30); cy = ly + (r // cols) * 56
            dead = size == 0 and t >= T0
            C.rrect(fr, [cx, cy, cx + 40, cy + 40], 8, fill=self.w.cols[i] + (255 if not dead else 90,), outline=(255,255,255,200), width=3)
            spr = self.name_spr[i]
            C.paste(fr, spr, cx + 56, cy + 20 - spr.height / 2 + spr.height / 2 - 2, 0.35 if dead else 1, center=False) if False else fr.alpha_composite(spr if not dead else spr, (cx + 56, cy + 20 - spr.height // 2))
            if t >= T0:
                pct = 100 * size / max(1, self.w.land.sum())
                ps = C.text_sprite("OUT" if dead else f"{pct:.0f}%", C.F_BOLD, 32, (200,210,230))
                fr.alpha_composite(ps, (cx + cw - ps.width - 10, cy + 20 - ps.height // 2))
        if t >= T1 + 0.3:
            lt = t - T1 - 0.3; win = rank[0][1]
            fr.alpha_composite(Image.new("RGBA", (W, H), (0,0,0,int(170 * C.clamp(lt / 0.5)))))
            C.paste(fr, C.shadowed(C.text_sprite("YEAR 1000", C.F_BLACK, 110, WHITE)), W/2, 560, C.ease_out(lt / 0.4))
            C.paste(fr, C.shadowed(C.block_sprite(f"{self.w.names[win].upper()} WINS", C.F_BLACK, 940, 130, 80, self.w.cols[win], 2, stroke=4)), W/2, 740, C.ease_out((lt - 0.4) / 0.4), 1 + 0.06 * math.sin(lt * 5))
            C.paste(fr, C.shadowed(C.text_sprite(f"({self.w.cnames[win]})", C.F_BOLD, 64, WHITE)), W/2, 950, C.ease_out((lt - 0.7) / 0.4))
            C.paste(fr, C.shadowed(C.block_sprite("Did your color win? Comment it!", C.F_BOLD, 900, 62, 44, WHITE, 2)), W/2, 1110, C.ease_out((lt - 1.2) / 0.4))
            C.paste(fr, C.shadowed(C.text_sprite("NEXT ISLAND TOMORROW", C.F_BLACK, 66, GOLD)), W/2, 1260, C.ease_out((lt - 1.6) / 0.4))
        C.paste(fr, self.handle, W/2, 1893, 0.9)
        return fr

def make(ep, out, preview=None):
    v = Video(ep["n"])
    C.render(v.frame, DUR, out, "epic", ep["n"], preview, sfx=None if preview else v.sfx)
    k = v.w.k
    # 13.12. (Fable): only colour/choice titles ("N Kingdoms Fight…" underperformed)
    T = [f"{k} Colors, 1 Island, 1 Winner ⚔️ Pick Yours!", f"Pick A Color – Biggest Kingdom After 1,000 Years Wins 🗺️",
         f"Your Color Has 2 Seconds To Choose 🎨", f"Pick A Color Before The War Starts ⚔️",
         f"Pick A Color – Who Leads At Year 1000? 😱", f"{k} Colors, 1,000 Years – Which One Are You? 👑", f"Pick Your Color: Only 1 Rules The Island 🏰",
         f"Which Color Survives 1,000 Years? Pick Now 🎨", f"Pick A Color – Only The Biggest Survives Year 1000 ⚔️",
         f"{k} Colors Start, 1 Rules – Which Is Yours? 🗺️", f"Your Color vs 1,000 Years Of War – Pick One 🎨", f"Choose A Color Before Year 0 Ends ⏳",
         "Would Your Color Make It To Year 1000? 🏰", "Small Kingdom, Big Comeback? Pick A Color 👀", "Which Kingdom Falls First? Pick Your Color 💥",
         f"{k} Kingdoms Share 1 Island – Who Takes It? 🏝️", "Pick The Color That Wins The Last War ⚔️", "Can The Leader Be Stopped? Pick A Color 😮",
         "Pick A Color And Defend It For 1,000 Years 🛡️", "Who Owns The Map In Year 1000? 🗺️", "Your Kingdom, Your Color – How Long Does It Last? ⏳",
         f"Guess The Winner: {k} Colors On 1 Map 👑", "Trust Your Color Until Year 1000? 🤞", "One Map, Endless War – Pick A Side 🎨",
         "Which Color Do You Believe In? 👑", "Does The Biggest Start Win? Pick A Color 🤔", "Watch The Borders Move – Pick A Color 🗺️",
         f"{k} Banners, 1 Throne – Choose Yours 🚩", "Will Your Color Be Wiped Out? Pick One 😬", "The Map Changes Every Second – Pick A Color ⚡",
         "Rise Or Fall? Choose Your Kingdom 🏰", "Pick A Kingdom Before The First Border Breaks ⚔️", "Who Wins The Island? Pick Your Color Now 🏝️",
         "Guess Which Color Is Left At The End 👀", "From Tiny Land To Empire – Which Color? 👑", "Is Your Color Strong Enough? Kingdom War 💪",
         "Choose A Banner – Can It Last 1,000 Years? ⏳", "Pick Your Kingdom – No Switching Sides 🤝", "Which Color Takes Over The Map? 🎨",
         "Every Border Is A Battle – Pick A Color ⚔️", "Surrounded By Rivals – Can Your Color Win? 😱", "Pick A Color: Empire Or Extinct? 🏰"]
    title = T[(ep["n"] + ep.get("tshift", 0)) % len(T)] + " #shorts"
    desc = (f"{k} fictional kingdoms, one island, 1,000 years of wars, plagues and golden ages. The biggest kingdom at year 1000 wins. Pick your color in the first 2 seconds – did your kingdom win? Comment your color! 👇\n\n"
            "All worlds and kingdoms are fictional and simulated by Pick A Kingdom.\n\n#shorts #simulation #mapsimulation #kingdoms #pickacolor")
    return {"title": title[:100], "description": desc, "tags": ["kingdom simulation", "map simulation", "pick a color", "fantasy map", "1000 years", "simulation"], "kids": "no"}
