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
]
EVENT_TXT = {"drought":"A DROUGHT hit", "fire":"LIGHTNING. FIRE.", "flood":"The jar FLOODED", "disease":"A DISEASE spread",
             "heatwave":"A HEATWAVE hit", "freeze":"Everything FROZE", "sandstorm":"A SANDSTORM hit"}
DUR, T0, T1 = 22.5, 1.3, 18.6   # day-100 teaser until T0, days run T0..T1, outro after

def simulate(rng, biome):
    days = 101; P = np.zeros(days); Hh = np.zeros(days); Q = np.zeros(days)
    p, h, q = 8.0, 0.0, 0.0
    t_h = int(rng.integers(8, 16)); t_q = int(rng.integers(30, 42)); t_e = int(rng.integers(55, 72))
    ev = biome["events"][int(rng.integers(0, len(biome["events"])))]
    r = 0.16 + rng.random() * 0.05; K = 100.0
    a = 0.012 + rng.random() * 0.004; b = 0.5; m = 0.08
    c = 0.010 + rng.random() * 0.004; d = 0.45; n_ = 0.06
    ending = "balance" if rng.random() < 0.65 else "collapse"
    for t in range(days):
        if t == t_h: h = 6.0
        if t == t_q: q = 3.0
        pr, kk, hm, qm = r, K, 1.0, 1.0
        if t_e <= t < t_e + 6:
            if ev in ("drought", "heatwave", "sandstorm"): pr, kk = -0.12, 60
            elif ev == "fire": p *= 0.55; h *= 0.75; q *= 0.85
            elif ev == "flood": hm = 0.80; pr = 0.05
            elif ev == "disease": hm = 0.78
            elif ev == "freeze": pr, hm, qm = -0.05, 0.88, 0.85
        if ending == "collapse" and t > t_e + 6: qm = 0.93
        for _ in range(4):
            dp = pr * p * (1 - p / kk) - a * p * h
            dh = b * a * p * h - m * h - c * h * q
            dq = d * c * h * q - n_ * q
            p = max(0.0, p + dp / 4); h = max(0.0, h + dh / 4) * hm ** 0.25; q = max(0.0, q + dq / 4) * qm ** 0.25
        if t >= t_h: h = max(h, 0.5 if ending == "balance" else 0)
        P[t], Hh[t], Q[t] = p, h, q
    return P, Hh, Q, dict(t_h=t_h, t_q=t_q, t_e=t_e, ev=ev, ending=ending)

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
        self.title = C.shadowed(C.block_sprite(f"{b['herb']} vs {b['pred']}: who survives?", C.F_BLACK, 940, 96, 60, (245,255,248), 2))
        self.sub = C.shadowed(C.text_sprite("This is day 100. Watch how it happened.", C.F_BOLD, 44, (150,240,180)))
        self.captions = self._captions()
        self.leg = [C.text_sprite(s, C.F_BOLD, 34, col) for s, col in ((self.b["prod"], (110,230,130)), (self.b["herb"], (255,210,120)), (self.b["pred"], (255,110,110)))]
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
        end = "Balance." if i["ending"] == "balance" else f"The {b['pred'].lower()} vanished..."
        caps.append((i["t_e"] + 12, f"Day {min(99, i['t_e']+12)}: {end}"))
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
            d.ellipse([xx - 13, yy - 11, xx + 13, yy + 11], fill=b["herbc"], outline=(40,30,20), width=2)
        # predators
        n_q = int(C.clamp(q * 4 / self.scale) * 16)
        for i in range(n_q):
            s = self.pred_seed[i]; xx = x0 + 60 + ((s * 53 + t * (40 + i % 5 * 9)) % (x1 - x0 - 120))
            yy = sy - 160 - (i % 4) * 70 + 20 * math.sin(t * 2 + s)
            d.ellipse([xx - 18, yy - 14, xx + 18, yy + 14], fill=b["predc"], outline=(0,0,0), width=2)
            for k in (-1, 1):
                d.line([(xx - 10, yy), (xx - 28, yy + 14 * k)], fill=b["predc"], width=4)
                d.line([(xx + 10, yy), (xx + 28, yy + 14 * k)], fill=b["predc"], width=4)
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
        # HUD
        if t < T0:
            C.paste(fr, C.shadowed(C.text_sprite("DAY 100", C.F_BLACK, 130, (255,230,120))), W/2, 190, 1, 1 + 0.06 * math.sin(t * 8))
            C.paste(fr, self.sub, W/2, 305, 1)
            if t > T0 - 0.35:  # rewind flash
                fr.alpha_composite(Image.new("RGBA", (W, H), (255,255,255,int(200 * C.clamp((t - T0 + 0.35) / 0.35)))))
        elif t < T0 + 2.0:
            a = 1 - C.clamp((t - T0 - 1.6) / 0.4)
            C.paste(fr, self.title, W/2, 160, a, 1 + 0.04 * math.sin(t * 7))
            C.paste(fr, C.shadowed(C.text_sprite("DAY 0", C.F_BLACK, 64, (245,255,248))), W/2, 318, a)
        else:
            ds = C.shadowed(C.text_sprite(f"DAY {int(day)}", C.F_BLACK, 140, (245,255,248)))
            C.paste(fr, ds, W/2, 250)
            bar_w = int(700 * day / 100)
            C.rrect(fr, [190, 340, 890, 356], 8, fill=(255,255,255,50)); dr = ImageDraw.Draw(fr)
            if bar_w > 4: dr.rounded_rectangle([190, 340, 190 + bar_w, 356], 8, fill=(110,230,140))
        self._chart(fr, day)
        # caption
        if T0 <= t < T1 + 0.5:
            cur = None
            for dd_, spr in self.captions:
                if day >= dd_: cur = (dd_, spr)
            if cur:
                age = day - cur[0]
                C.paste(fr, cur[1], W/2, 1440, C.clamp(age / 1.2) * C.clamp((14 - age) / 2), 1 + 0.12 * (1 - C.ease_out(age / 1.5)))
        if t >= T1 + 0.4:
            lt = t - T1 - 0.4
            ov = Image.new("RGBA", (W, H), (0,0,0,int(170 * C.clamp(lt / 0.5)))); fr.alpha_composite(ov)
            alive = [nm for nm, arr in ((b["prod"], self.P), (b["herb"], self.Hh), (b["pred"], self.Q)) if arr[-1] > 0.6]
            msg = "Still alive: " + ", ".join(alive) if alive else "Nothing survived."
            C.paste(fr, C.shadowed(C.text_sprite("DAY 100", C.F_BLACK, 180, (245,255,248))), W/2, 700, C.ease_out(lt / 0.4))
            C.paste(fr, C.shadowed(C.block_sprite(msg, C.F_BOLD, 900, 64, 44, (150,240,180), 2)), W/2, 900, C.ease_out((lt - 0.4) / 0.4))
            C.paste(fr, C.shadowed(C.block_sprite("Which jar should I seal next?", C.F_BOLD, 900, 60, 40, (255,255,255), 2)), W/2, 1120, C.ease_out((lt - 1.0) / 0.4))
            C.paste(fr, C.shadowed(C.text_sprite("FOLLOW FOR THE NEXT JAR", C.F_BLACK, 74, (110,230,140))), W/2, 1290, C.ease_out((lt - 1.6) / 0.4))
        C.paste(fr, self.handle, W/2, 1860, 0.9)
        return fr

    def _chart(self, fr, day):
        x0, x1, y0, y1 = 120, 960, 1600, 1790
        d = ImageDraw.Draw(fr)
        C.rrect(fr, [x0 - 20, y0 - 85, x1 + 20, y1 + 20], 24, fill=(0,0,0,110)); d = ImageDraw.Draw(fr)
        n = int(day) + 1
        for arr, mult, col in ((self.P, 1, (110,230,130)), (self.Hh, 2, (255,210,120)), (self.Q, 4, (255,110,110))):
            pts = [(x0 + (x1 - x0) * k / 100, y1 - (y1 - y0) * C.clamp(arr[k] * mult / self.scale)) for k in range(n)]
            if len(pts) > 1: d.line(pts, fill=col, width=6, joint="curve")
        lx = x0; di = min(100, int(day))
        for spr, arr, mult, col in zip(self.leg, (self.P, self.Hh, self.Q), (6, 10, 4), ((110,230,130), (255,210,120), (255,110,110))):
            fr.alpha_composite(spr, (int(lx), y0 - 75))
            cnt = C.text_sprite(str(int(round(arr[di] * mult))), C.F_BLACK, 38, col)
            fr.alpha_composite(cnt, (int(lx + spr.width + 10), y0 - 77)); lx += spr.width + cnt.width + 50

def make(ep, out, preview=None):
    idx = ep["n"]
    j = Jar(idx)
    C.render(j.frame, DUR, out, "nature", idx, preview)
    b = j.b
    a_ = 'An' if b['name'][0] in 'AEIOU' else 'A'
    T = [f"{b['herb']} vs {b['pred']}: Who Survives 100 Days In A Jar? 🫙", f"Day 1 vs Day 100: {a_} {b['name']} In A Jar 🫙",
         f"3 Species, 1 Jar – Who Survives 100 Days? 🫙", f"I Simulated {a_} {b['name']} In A Jar For 100 Days 🫙",
         f"This Is Day 100… How Did The {b['name']} Jar Get Here? 🫙", f"{b['name']} In A Jar: Only One Species Survives? 🫙"]
    title = ep.get("title") or (T[(idx + ep.get("tshift", 0)) % len(T)] + " #shorts")
    desc = (f"{b['prod']}, {b['herb'].lower()} and {b['pred'].lower()} – sealed in one jar for 100 days. You saw day 100 first – did you guess who survives? 👇\n"
            f"Which ecosystem should I seal next?\n\nComputer simulation made by JarWorld.\n\n#shorts #simulation #ecosystem #terrarium #jarworld")
    return {"title": title[:100], "description": desc, "tags": ["simulation", "ecosystem", "terrarium", "jar", "100 days", b["name"].lower()], "kids": "no"}
