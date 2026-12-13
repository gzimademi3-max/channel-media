"""JarWorld: procedural 'I sealed a <biome> in a jar for 100 days' Shorts."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import common as C
from common import W, H

BIOMES = [
  dict(key="forest", name="Forest", prod="Plants", herb="Snails", pred="Spiders", soil=(84,56,34), soil2=(56,37,22), plant=(80,200,110), plant2=(40,150,80), tint=(170,235,210), herbc=(230,200,150), predc=(40,30,30), bg=((6,30,22),(14,64,46)), events=["drought","fire","flood","disease"]),
  dict(key="pond", name="Pond", prod="Algae", herb="Shrimp", pred="Fish", soil=(70,60,40), soil2=(45,40,28), plant=(90,190,90), plant2=(50,140,70), tint=(120,190,220), herbc=(255,150,120), predc=(255,190,60), bg=((5,22,38),(12,52,80)), events=["heatwave","disease","freeze","flood"], water=True),
  dict(key="desert", name="Desert", prod="Cacti", herb="Beetles", pred="Scorpions", soil=(205,165,105), soil2=(170,130,80), plant=(110,170,90), plant2=(70,130,70), tint=(250,225,180), herbc=(60,50,40), predc=(150,70,30), bg=((40,24,10),(90,55,25)), events=["sandstorm","heatwave","flood","drought"]),
  dict(key="jungle", name="Jungle", prod="Vines", herb="Caterpillars", pred="Frogs", soil=(70,45,28), soil2=(45,30,18), plant=(60,210,90), plant2=(30,150,60), tint=(160,240,190), herbc=(170,230,60), predc=(30,170,90), bg=((4,26,14),(10,60,30)), events=["flood","disease","fire","drought"]),
  dict(key="arctic", name="Arctic Tundra", prod="Moss", herb="Springtails", pred="Mites", soil=(120,110,100), soil2=(85,80,75), plant=(130,190,120), plant2=(90,150,90), tint=(210,235,255), herbc=(240,240,250), predc=(200,40,40), bg=((10,20,40),(30,55,90)), events=["freeze","drought","disease","heatwave"]),
  dict(key="ocean", name="Ocean Reef", prod="Seaweed", herb="Snails", pred="Crabs", soil=(220,200,160), soil2=(190,170,130), plant=(80,180,120), plant2=(40,130,90), tint=(110,180,235), herbc=(240,220,200), predc=(235,90,60), bg=((3,18,45),(8,45,95)), events=["heatwave","disease","freeze","flood"], water=True),
  dict(key="swamp", name="Swamp", prod="Reeds", herb="Tadpoles", pred="Dragonflies", soil=(60,55,35), soil2=(40,38,24), plant=(110,160,70), plant2=(70,120,50), tint=(170,200,140), herbc=(60,60,50), predc=(60,170,200), bg=((14,24,12),(34,50,26)), events=["drought","disease","heatwave","flood"]),
  dict(key="cave", name="Cave", prod="Fungi", herb="Woodlice", pred="Centipedes", soil=(80,75,70), soil2=(55,52,48), plant=(200,190,150), plant2=(160,150,110), tint=(170,160,200), herbc=(150,150,160), predc=(200,110,40), bg=((8,8,14),(26,24,38)), events=["flood","disease","freeze","drought"]),
  dict(key="savanna", name="Savanna", prod="Grass", herb="Grasshoppers", pred="Mantises", soil=(180,140,80), soil2=(150,110,60), plant=(190,190,80), plant2=(150,150,60), tint=(255,220,150), herbc=(120,170,60), predc=(90,200,90), bg=((50,30,10),(110,70,30)), events=["fire","drought","heatwave","flood"]),
  dict(key="bamboo", name="Bamboo Grove", prod="Bamboo", herb="Aphids", pred="Ladybugs", soil=(90,65,40), soil2=(60,45,28), plant=(120,210,90), plant2=(70,160,60), tint=(190,240,180), herbc=(150,230,120), predc=(220,40,40), bg=((10,30,16),(24,70,40)), events=["drought","disease","freeze","fire"]),
  # 13.12.: two new biomes (variant)
  dict(key="stream", name="Mountain Stream", prod="Algae", herb="Mayflies", pred="Trout", soil=(110,105,95), soil2=(80,76,70), plant=(100,180,110), plant2=(60,140,80), tint=(160,215,240), herbc=(220,210,170), predc=(200,140,110), bg=((8,24,36),(20,60,80)), events=["freeze","flood","drought","heatwave"], water=True),
  dict(key="meadow", name="Flower Meadow", prod="Flowers", herb="Bees", pred="Spiders", soil=(100,75,45), soil2=(70,52,32), plant=(230,120,180), plant2=(120,200,90), tint=(220,245,200), herbc=(250,200,40), predc=(50,40,40), bg=((18,40,20),(50,90,40)), events=["drought","heatwave","flood","freeze"]),
]
EVENT_TXT = {"drought":"A DROUGHT hit", "fire":"LIGHTNING. FIRE.", "flood":"The jar FLOODED", "disease":"A DISEASE spread",
             "heatwave":"A HEATWAVE hit", "freeze":"Everything FROZE", "sandstorm":"A SANDSTORM hit"}
DUR, T0, T1 = 17.6, 0.0, 14.6   # v3 (11.12.): pick-a-species, action from frame 0, days run T0..T1, outro after

def simulate(rng, biome):
    days = 101; P = np.zeros(days); Hh = np.zeros(days); Q = np.zeros(days)
    p, h, q = 8.0, 0.0, 0.0
    t_h = int(rng.integers(3, 7)); t_q = int(rng.integers(18, 28)); t_e = int(rng.integers(50, 66))
    ev = biome["events"][int(rng.integers(0, len(biome["events"])))]
    r = 0.16 + rng.random() * 0.05; K = 100.0
    a = 0.012 + rng.random() * 0.004; b = 0.5; m = 0.08
    c = 0.010 + rng.random() * 0.004; d = 0.45; n_ = 0.06
    sc = ["pred_dies", "herb_wiped", "balance", "plants_crash"][int(rng.choice(4, p=[0.32, 0.32, 0.24, 0.12]))]
    kill = {}   # species -> day it starts dying out
    if sc == "pred_dies": kill["q"] = t_e + int(rng.integers(1, 6))
    elif sc == "herb_wiped":
        kh = t_q + int(rng.integers(12, 22)); kill["h"] = kh; kill["q"] = kh + int(rng.integers(11, 17))
    elif sc == "plants_crash":
        kill["p"] = t_e; kill["h"] = t_e + int(rng.integers(6, 10)); kill["q"] = kill["h"] + int(rng.integers(9, 13))
    ending = "balance" if sc == "balance" else "collapse"
    for t in range(days):
        if t == t_h: h = 9.0
        if t == t_q: q = 3.0
        pr, kk, hm, qm = r, K, 1.0, 1.0
        if t_e <= t < t_e + 6:
            if ev in ("drought", "heatwave", "sandstorm"): pr, kk = -0.12, 60
            elif ev == "fire": p *= 0.55; h *= 0.75; q *= 0.85
            elif ev == "flood": hm = 0.80; pr = 0.05
            elif ev == "disease": hm = 0.78
            elif ev == "freeze": pr, hm, qm = -0.05, 0.88, 0.85
        for _ in range(4):
            dp = pr * p * (1 - p / kk) - a * p * h
            dh = b * a * p * h - m * h - c * h * q
            dq = d * c * h * q - n_ * q
            p = max(0.0, p + dp / 4); h = max(0.0, h + dh / 4) * hm ** 0.25; q = max(0.0, q + dq / 4) * qm ** 0.25
        if "p" in kill and t >= kill["p"]: p *= 0.72
        if "h" in kill and t >= kill["h"]: h *= 0.68
        if "q" in kill and t >= kill["q"]: q *= 0.70
        if "h" not in kill and t >= t_h: h = max(h, 1.2)
        if "q" not in kill and t >= t_q: q = max(q, 0.9)
        if "p" not in kill: p = max(p, 3.0)
        p = 0.0 if p < 0.2 else p; h = 0.0 if h < 0.2 else h; q = 0.0 if q < 0.2 else q
        P[t], Hh[t], Q[t] = p, h, q
    return P, Hh, Q, dict(t_h=t_h, t_q=t_q, t_e=t_e, ev=ev, ending=ending, sc=sc)

class Jar:
    def __init__(self, idx, cfg=None):
        rng = np.random.default_rng(1000 + idx)
        self.b = BIOMES[idx % len(BIOMES)] if cfg is None else cfg
        self.rng = rng
        self.P, self.Hh, self.Q, self.info = simulate(rng, self.b)
        mx = max(self.P.max(), self.Hh.max() * 2, self.Q.max() * 4, 1)
        self.scale = mx
        self.jx0, self.jx1, self.jy0, self.jy1 = 150, 930, 430, 1370
        self.soil_y = self.jy1 - 230
        self.bg = self._bg(); self.glass = self._glass()
        self.plant_x = rng.uniform(self.jx0 + 40, self.jx1 - 40, 60)
        self.plant_h = rng.uniform(0.5, 1.0, 60)
        self.herb_seed = rng.uniform(0, 1000, 60); self.pred_seed = rng.uniform(0, 1000, 20)
        b = self.b
        self.pick = C.shadowed(C.block_sprite("PICK ONE – WHO SURVIVES 100 DAYS?", C.F_BLACK, 760, 96, 60, (255,230,120), 3))
        self.cardn = [C.block_sprite(nm, C.F_BLACK, 270, 50, 30, col, 1) for nm, col in ((b["prod"], (110,230,130)), (b["herb"], (255,210,120)), (b["pred"], (255,110,110)))]
        self.captions = self._captions()
        self.ext = self._extinctions()
        self.handle = C.text_sprite("@JarWorld", C.F_MED, 40, (160,230,190))

    def _captions(self):
        i = self.info; b = self.b; caps = []
        caps.append((0, f"Day 0: Just {b['prod'].lower()}."))
        caps.append((i["t_h"], f"Day {i['t_h']}: {b['herb']} arrived"))
        pk = int(np.argmax(self.Hh[:i['t_q']])) if i['t_q'] > 0 else i['t_h']
        low = self.P[i['t_h']:i['t_q']].min() if i['t_q'] > i['t_h'] else 100
        caps.append((pk, f"Day {pk}: They ate EVERYTHING" if low < self.P.max() * 0.35 else f"Day {pk}: {b['herb']} EXPLODED"))
        caps.append((i["t_q"], f"Day {i['t_q']}: Then came the {b['pred'].lower()}"))
        caps.append((i["t_e"], f"Day {i['t_e']}: {EVENT_TXT[i['ev']]}"))
        if i["ending"] == "balance": caps.append((i["t_e"] + 12, f"Day {min(99, i['t_e']+12)}: Everyone held on..."))
        caps = sorted(caps)
        return [(d, C.shadowed(C.block_sprite(txt, C.F_BOLD, 900, 64, 44, (255,255,255), 2))) for d, txt in caps]

    def _bg(self):
        c1, c2 = self.b["bg"]
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        dd = np.sqrt(((x - W/2) / (W*0.8))**2 + ((y - H*0.45) / (H*0.6))**2).clip(0, 1)
        img = np.array(c2, np.float32) * (1 - dd[..., None]) + np.array(c1, np.float32) * dd[..., None]
        return Image.fromarray(img.astype(np.uint8)).convert("RGBA")

    def _glass(self):
        g = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(g)
        x0, x1, y0, y1 = self.jx0, self.jx1, self.jy0, self.jy1
        d.rounded_rectangle([x0, y0, x1, y1], 70, outline=self.b["tint"] + (230,), width=12)
        d.rounded_rectangle([x0-25, y0-70, x1+25, y0+6], 22, fill=(60,110,90,255), outline=self.b["tint"] + (230,), width=10)
        d.rounded_rectangle([x0+40, y0+60, x0+70, y0+520], 15, fill=(255,255,255,55))
        return g

    def day_at(self, t):
        if t < T0: return 100.0   # hook: show the end state first
        return C.clamp((t - T0) / (T1 - T0)) * 100

    def frame(self, t):
        b = self.b; fr = self.bg.copy()
        day = self.day_at(t); di = int(day); f = day - di
        val = lambda arr: arr[min(di, 100)] * (1 - f) + arr[min(di + 1, 100)] * f
        p, h, q = val(self.P), val(self.Hh), val(self.Q)
        ev_on = self.info["t_e"] <= day < self.info["t_e"] + 6
        ev = self.info["ev"]
        inner = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(inner)
        x0, x1, y0, y1, sy = self.jx0, self.jx1, self.jy0, self.jy1, self.soil_y
        tint = b["tint"]
        if b.get("water") or (ev == "flood" and ev_on):
            lvl = y0 + 120 if b.get("water") else sy - 220 * C.clamp((day - self.info["t_e"]) / 2)
            d.rectangle([x0, lvl, x1, y1], fill=(60,140,210,90))
        else:
            d.rectangle([x0, y0, x1, y1], fill=tint + (28,))
        d.rectangle([x0, sy, x1, y1], fill=b["soil"]); d.rectangle([x0, sy + 110, x1, y1], fill=b["soil2"])
        # plants
        n_pl = int(C.clamp(p / self.scale) * 60)
        for i in range(n_pl):
            px = self.plant_x[i]; ph = 60 + 360 * self.plant_h[i] * C.clamp(p / self.scale + 0.2)
            sway = 6 * math.sin(t * 1.5 + i)
            col = b["plant"] if i % 2 else b["plant2"]
            if ev_on and ev in ("drought", "heatwave", "sandstorm"): col = (170,160,80)
            if ev_on and ev == "freeze": col = (180,210,230)
            d.line([(px, sy), (px + sway, sy - ph)], fill=col, width=7)
            for k in range(3):
                ly = sy - ph * (0.35 + 0.25 * k); lx = px + sway * (0.4 + 0.3 * k)
                side = 1 if (i + k) % 2 else -1
                d.ellipse([lx + side * 4 - 22 * (side < 0), ly - 9, lx + side * 4 + 22 * (side > 0), ly + 9], fill=col)
        # herbivores
        n_h = int(C.clamp(h * 2 / self.scale) * 50)
        for i in range(n_h):
            s = self.herb_seed[i]; xx = x0 + 50 + ((s * 37 + t * (18 + i % 7)) % (x1 - x0 - 100))
            yy = sy - 8 - (i % 5) * 26 - 6 * abs(math.sin(t * 3 + s))
            d.ellipse([xx - 20, yy - 16, xx + 20, yy + 16], fill=b["herbc"], outline=(40,30,20), width=3)
        # predators
        n_q = int(C.clamp(q * 4 / self.scale) * 16)
        for i in range(n_q):
            s = self.pred_seed[i]; xx = x0 + 60 + ((s * 53 + t * (40 + i % 5 * 9)) % (x1 - x0 - 120))
            yy = sy - 160 - (i % 4) * 70 + 20 * math.sin(t * 2 + s)
            d.ellipse([xx - 26, yy - 20, xx + 26, yy + 20], fill=b["predc"], outline=(0,0,0), width=3)
            for k in (-1, 1):
                d.line([(xx - 14, yy), (xx - 40, yy + 20 * k)], fill=b["predc"], width=6)
                d.line([(xx + 14, yy), (xx + 40, yy + 20 * k)], fill=b["predc"], width=6)
        # event overlays
        if ev_on:
            if ev == "fire":
                d.rectangle([x0, y0, x1, y1], fill=(255,110,30,70))
                for i in range(30):
                    fx = x0 + 40 + (i * 97 % (x1 - x0 - 80)); fh = 60 + 50 * math.sin(t * 9 + i)
                    d.polygon([(fx - 20, sy), (fx, sy - fh), (fx + 20, sy)], fill=(255,150,40,200))
            elif ev in ("drought", "heatwave", "sandstorm"):
                d.rectangle([x0, y0, x1, y1], fill=(255,200,80,55))
            elif ev == "freeze":
                d.rectangle([x0, y0, x1, y1], fill=(200,230,255,80))
            elif ev == "disease":
                d.rectangle([x0, y0, x1, y1], fill=(150,200,40,45))
        mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x1, y1], 70, fill=255)
        fr.paste(inner, (0, 0), Image.composite(inner, Image.new("RGBA", (W, H)), mask).getchannel("A"))
        fr.alpha_composite(self.glass)
        if ev_on and ev == "fire" and abs(day - self.info["t_e"]) < 0.4:
            fr.alpha_composite(Image.new("RGBA", (W, H), (255,255,255,140)))
        # HUD: big day counter + progress
        ds = C.shadowed(C.text_sprite(f"DAY {int(day)}", C.F_BLACK, 130, (245,255,248)))
        C.paste(fr, ds, W/2, 250, 1, 1 + 0.05 * math.sin(t * 6) * (t < 2.6))
        bar_w = int(700 * day / 100)
        C.rrect(fr, [190, 335, 890, 351], 8, fill=(255,255,255,50)); dr = ImageDraw.Draw(fr)
        if bar_w > 4: dr.rounded_rectangle([190, 335, 190 + bar_w, 351], 8, fill=(110,230,140))
        if t < 2.6:  # pick banner over the running jar
            a = 1 - C.clamp((t - 2.2) / 0.4)
            C.paste(fr, self.pick, W/2, 700, a, 1 + 0.06 * math.sin(t * 9))
        self._cards(fr, day, t)
        # story caption
        if t < T1 + 0.3:
            cur = None
            for dd_, spr in self.captions:
                if day >= dd_: cur = (dd_, spr)
            if cur and cur[0] > 0:
                age = day - cur[0]
                C.paste(fr, cur[1], W/2, 1440, C.clamp(age / 1.2) * C.clamp((14 - age) / 2), 1 + 0.12 * (1 - C.ease_out(age / 1.5)))
        # extinction stamps
        for k, (nm, dx) in enumerate(self.ext):
            if dx is None: continue
            tx = T0 + dx / 100 * (T1 - T0); lt = t - tx
            if 0 <= lt < 1.6 and t < T1:
                st = C.shadowed(C.block_sprite(f"X  {nm.upper()} EXTINCT", C.F_BLACK, 960, 96, 60, (255,80,80), 1))
                C.paste(fr, st, W/2, 820, C.clamp((1.6 - lt) / 0.3), 1 + 0.6 * (1 - C.ease_out(lt / 0.25)))
                if lt < 0.12: fr.alpha_composite(Image.new("RGBA", (W, H), (255,60,60,70)))
        if t >= T1:
            lt = t - T1
            fr.alpha_composite(Image.new("RGBA", (W, H), (0,0,0,int(185 * C.clamp(lt / 0.4)))))
            C.paste(fr, C.shadowed(C.text_sprite("DAY 100", C.F_BLACK, 150, (245,255,248))), W/2, 560, C.ease_out(lt / 0.3))
            surv = [nm for nm, dx in self.ext if dx is None]
            msg = ("SURVIVED: " + " + ".join(s_.upper() for s_ in surv)) if surv else "NOTHING SURVIVED"
            C.paste(fr, C.shadowed(C.block_sprite(msg, C.F_BLACK, 960, 84, 52, (150,240,180), 2)), W/2, 760, C.ease_out((lt - 0.3) / 0.3), 1 + 0.2 * (1 - C.ease_out((lt - 0.3) / 0.3)))
            C.paste(fr, C.shadowed(C.block_sprite("Did your pick survive? Comment it!", C.F_BOLD, 940, 62, 42, (255,255,255), 2)), W/2, 1010, C.ease_out((lt - 0.9) / 0.3))
        C.paste(fr, self.handle, W/2, 1860, 0.9)
        return fr

    def _extinctions(self):
        b = self.b; out = []
        for nm, arr, start in ((b["prod"], self.P, 0), (b["herb"], self.Hh, self.info["t_h"]), (b["pred"], self.Q, self.info["t_q"])):
            dx = None
            if arr[start:].max() >= 0.6:
                for k in range(start + 4, 101):
                    if (arr[k:] < 0.45).all(): dx = k; break
            out.append((nm, dx))
        return out

    def _cards(self, fr, day, t):
        b = self.b; di = min(100, int(day))
        cols = ((110,230,130), (255,210,120), (255,110,110))
        arrs = (self.P, self.Hh, self.Q); mults = (6, 10, 4)
        starts = (0, self.info["t_h"], self.info["t_q"])
        cw, gap, y0 = 300, 30, 1560
        x = (W - 3 * cw - 2 * gap) / 2
        for k in range(3):
            nm, dx = self.ext[k]
            dead = dx is not None and day >= dx
            waiting = day < starts[k]
            col = cols[k]
            fill = (40,20,20,220) if dead else (0,0,0,150)
            C.rrect(fr, [x, y0, x + cw, y0 + 230], 28, fill=fill, outline=(col if not dead else (120,60,60)) + (255,), width=7)
            C.paste(fr, self.cardn[k], x + cw / 2, y0 + 60, 0.5 if dead else 1)
            if dead:
                C.paste(fr, C.text_sprite("EXTINCT", C.F_BLACK, 46, (255,90,90)), x + cw / 2, y0 + 150)
            elif waiting:
                C.paste(fr, C.text_sprite(f"arrives day {starts[k]}", C.F_BOLD, 32, (220,220,220)), x + cw / 2, y0 + 150, 0.9)
            else:
                C.paste(fr, C.text_sprite(str(int(round(arrs[k][di] * mults[k]))), C.F_BLACK, 76, col), x + cw / 2, y0 + 150)
            x += cw + gap

def make(ep, out, preview=None):
    idx = ep["n"]
    j = Jar(idx)
    C.render(j.frame, DUR, out, "nature", idx, preview)
    b = j.b
    a_ = 'An' if b['name'][0] in 'AEIOU' else 'A'
    # 13.12. (Fable): first-person "I Sealed…" titles performed best
    T = [f"I Sealed {a_} {b['name']} In A Jar For 100 Days 🫙", f"Pick One: {b['prod']}, {b['herb']} Or {b['pred']}? 🫙",
         f"I Sealed {b['prod']}, {b['herb']} & {b['pred']} In A Jar – Pick A Survivor 🫙", f"Which Species Survives The {b['name']} Jar? Pick Now 🫙",
         f"3 Species, 1 Jar, 100 Days – Pick Your Survivor 🫙", f"{b['herb']} vs {b['pred']} – Who Goes Extinct First? 🫙",
         f"Pick A Species: {a_} {b['name']} In A Jar For 100 Days 🫙", f"Only The Strongest Survive This {b['name']} Jar 🫙"]
    title = ep.get("title") or (T[(idx + ep.get("tshift", 0)) % len(T)] + " #shorts")
    desc = (f"{b['prod']}, {b['herb'].lower()} and {b['pred'].lower()} – sealed in one jar for 100 days. Pick your species in the first seconds – did it survive? Comment your pick! 👇\n"
            f"Which ecosystem should I seal next?\n\nComputer simulation made by JarWorld.\n\n#shorts #simulation #ecosystem #terrarium #jarworld")
    return {"title": title[:100], "description": desc, "tags": ["simulation", "ecosystem", "terrarium", "jar", "100 days", b["name"].lower()], "kids": "no"}
