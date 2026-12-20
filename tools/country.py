"""Pick A Country: flag-balls battle royale in a shrinking arena. Purely random, no political meaning."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import common as C

W, H, FPS = C.W, C.H, C.FPS
DUR, T0, T_END = 18.5, 0.15, 14.6  # 13.12. (Fable): 22.5 -> 18.5 s (faster playback)  # 20.12. Nutzer: Hook sofort, kein Vorspiel
CX, CY, AR = W // 2, 1020, 470
RB = 58  # ball radius

# Neutral set of simply drawable flags: (name, kind, colors)
FLAGS = [
    ("FRANCE", "v3", [(0, 85, 164), (255, 255, 255), (239, 65, 53)]), ("ITALY", "v3", [(0, 146, 70), (255, 255, 255), (206, 43, 55)]),
    ("IRELAND", "v3", [(22, 155, 98), (255, 255, 255), (255, 136, 62)]), ("BELGIUM", "v3", [(0, 0, 0), (253, 218, 36), (239, 51, 64)]),
    ("MEXICO", "v3", [(0, 104, 71), (255, 255, 255), (206, 17, 38)]), ("PERU", "v3", [(217, 16, 35), (255, 255, 255), (217, 16, 35)]),
    ("GERMANY", "h3", [(0, 0, 0), (221, 0, 0), (255, 206, 0)]), ("NETHERLANDS", "h3", [(174, 28, 40), (255, 255, 255), (33, 70, 139)]),
    ("AUSTRIA", "h3", [(237, 41, 57), (255, 255, 255), (237, 41, 57)]), ("HUNGARY", "h3", [(206, 41, 57), (255, 255, 255), (71, 112, 80)]),
    ("BULGARIA", "h3", [(255, 255, 255), (0, 150, 110), (214, 38, 18)]), ("ESTONIA", "h3", [(0, 114, 206), (0, 0, 0), (255, 255, 255)]),
    ("COLOMBIA", "col", [(252, 209, 22), (0, 56, 147), (206, 17, 38)]), ("SPAIN", "esp", [(170, 21, 27), (241, 191, 0), (170, 21, 27)]),
    ("POLAND", "h2", [(255, 255, 255), (220, 20, 60)]), ("INDONESIA", "h2", [(255, 0, 0), (255, 255, 255)]),
    ("UKRAINE", "h2", [(0, 87, 183), (255, 215, 0)]),
    ("JAPAN", "disc", [(255, 255, 255), (188, 0, 45)]), ("BANGLADESH", "disc", [(0, 106, 78), (244, 42, 65)]),
    ("SWITZERLAND", "swiss", [(255, 0, 0), (255, 255, 255)]), ("SWEDEN", "nordic", [(0, 106, 167), (254, 204, 0)]),
    ("DENMARK", "nordic", [(200, 16, 46), (255, 255, 255)]), ("FINLAND", "nordic", [(255, 255, 255), (0, 47, 108)]),
    ("NORWAY", "nordic2", [(186, 12, 47), (255, 255, 255), (0, 32, 91)]), ("NIGERIA", "v3", [(0, 135, 81), (255, 255, 255), (0, 135, 81)]),
    ("THAILAND", "thai", [(165, 25, 49), (244, 245, 248), (45, 42, 74)]), ("ARGENTINA", "arg", [(116, 172, 223), (255, 255, 255), (116, 172, 223)]),
    ("GREECE", "greece", [(13, 94, 175), (255, 255, 255)]), ("CHILE", "chile", [(0, 57, 166), (255, 255, 255), (213, 43, 30)]),
    ("BRAZIL", "brazil", [(0, 155, 58), (254, 223, 0), (0, 39, 118)]),
    ("ALBANIA", "img", "al_big.png"),  # 13.12.: viewer request; flag = Twemoji (CC-BY 4.0)
]
EXCLUDE = {"UKRAINE"}  # avoid current-conflict associations in battle content
FLAGS = [f for f in FLAGS if f[0] not in EXCLUDE]
EUROPE = {"FRANCE", "ITALY", "IRELAND", "BELGIUM", "GERMANY", "NETHERLANDS", "AUSTRIA", "HUNGARY", "BULGARIA", "ESTONIA", "SPAIN",
          "POLAND", "SWITZERLAND", "SWEDEN", "DENMARK", "FINLAND", "NORWAY", "GREECE", "ALBANIA"}
ISO = {"FRANCE": "FR", "ITALY": "IT", "IRELAND": "IE", "BELGIUM": "BE", "MEXICO": "MX", "PERU": "PE", "GERMANY": "DE", "NETHERLANDS": "NL",
       "AUSTRIA": "AT", "HUNGARY": "HU", "BULGARIA": "BG", "ESTONIA": "EE", "COLOMBIA": "CO", "SPAIN": "ES", "POLAND": "PL", "INDONESIA": "ID",
       "JAPAN": "JP", "BANGLADESH": "BD", "SWITZERLAND": "CH", "SWEDEN": "SE", "DENMARK": "DK", "FINLAND": "FI", "NORWAY": "NO", "NIGERIA": "NG",
       "THAILAND": "TH", "ARGENTINA": "AR", "GREECE": "GR", "CHILE": "CL", "BRAZIL": "BR", "ALBANIA": "AL"}

def emoji(name):
    return "".join(chr(0x1F1E6 + ord(c) - 65) for c in ISO[name])

import datetime as _dt
SERIES_START = _dt.date(2026, 12, 11)

def series_for(ep):
    if ep.get("guest"): return f"YOU ASKED: {ep['guest']} JOINS", "Special", 0, True
    if ep.get("slot3"): return "LAST ONE STANDING", "Last One Standing", 0, ep["n"] % 2 == 0  # 18.12.: 3. Slot = Einzelfolge ohne Serie
    """by date: evening slot = Europe Battle Royale, midday slot (slot2) = World Flag Cup, part = day number since 11.12."""
    if "date" in ep:
        part = (_dt.date.fromisoformat(ep["date"][:10]) - SERIES_START).days + 1
        if ep.get("slot2"): return "WORLD FLAG CUP", "World Flag Cup", part, False
        return "EUROPE BATTLE ROYALE", "Europe Battle Royale", part, True
    ser, sert, part = series(ep["n"]); return ser, sert, part, ep["n"] % 2 == 0

def series(n):
    """two daily series: even n = Europe Battle Royale, odd n = World Flag Cup (part numbers count up per series)"""
    if n % 2 == 0: return "EUROPE BATTLE ROYALE", "Europe Battle Royale", max(1, (n - 6) // 2)
    return "WORLD FLAG CUP", "World Flag Cup", max(1, (n - 5) // 2)


def flag_img(kind, cols, s=RB * 2):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == "img":
        src = Image.open(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "assets/flags", cols)).convert("RGBA")
        src = src.crop(src.getbbox()); sc = s / src.size[1] * 1.08
        src = src.resize((int(src.size[0] * sc), int(src.size[1] * sc)), Image.LANCZOS)
        im.alpha_composite(src, (-(src.size[0] - s) // 2, -(src.size[1] - s) // 2))
    elif kind == "v3":
        for i in range(3): d.rectangle([i * s / 3, 0, (i + 1) * s / 3, s], fill=cols[i])
    elif kind == "h3":
        for i in range(3): d.rectangle([0, i * s / 3, s, (i + 1) * s / 3], fill=cols[i])
    elif kind == "arg":  # 16.12.: viewer comment "Arg has no sun" -> Sun of May added
        import math as _m
        for i in range(3): d.rectangle([0, i * s / 3, s, (i + 1) * s / 3], fill=cols[i])
        c, r0, r1 = s / 2, s * .075, s * .145
        for k in range(16):
            a = k * _m.pi / 8; w = .13
            d.polygon([(c + r0 * _m.cos(a - w), c + r0 * _m.sin(a - w)), (c + r1 * _m.cos(a), c + r1 * _m.sin(a)),
                       (c + r0 * _m.cos(a + w), c + r0 * _m.sin(a + w))], fill=(246, 180, 14))
        d.ellipse([c - r0, c - r0, c + r0, c + r0], fill=(246, 180, 14), outline=(133, 52, 15), width=max(1, int(s * .006)))
    elif kind == "h2":
        for i in range(2): d.rectangle([0, i * s / 2, s, (i + 1) * s / 2], fill=cols[i])
    elif kind == "col":
        d.rectangle([0, 0, s, s / 2], fill=cols[0]); d.rectangle([0, s / 2, s, s * 3 / 4], fill=cols[1]); d.rectangle([0, s * 3 / 4, s, s], fill=cols[2])
    elif kind == "esp":
        d.rectangle([0, 0, s, s], fill=cols[0]); d.rectangle([0, s / 4, s, s * 3 / 4], fill=cols[1])
    elif kind == "disc":
        d.rectangle([0, 0, s, s], fill=cols[0]); d.ellipse([s * .27, s * .27, s * .73, s * .73], fill=cols[1])
    elif kind == "swiss":
        d.rectangle([0, 0, s, s], fill=cols[0]); a, b = s * .2, s * .4
        d.rectangle([s / 2 - a / 2, s / 2 - b, s / 2 + a / 2, s / 2 + b], fill=cols[1]); d.rectangle([s / 2 - b, s / 2 - a / 2, s / 2 + b, s / 2 + a / 2], fill=cols[1])
    elif kind in ("nordic", "nordic2"):
        d.rectangle([0, 0, s, s], fill=cols[0]); w = s * .18
        if kind == "nordic2":
            d.rectangle([s * .36 - w, 0, s * .36 + w, s], fill=cols[1]); d.rectangle([0, s / 2 - w, s, s / 2 + w], fill=cols[1]); w *= .5
            d.rectangle([s * .36 - w, 0, s * .36 + w, s], fill=cols[2]); d.rectangle([0, s / 2 - w, s, s / 2 + w], fill=cols[2])
        else:
            d.rectangle([s * .36 - w / 2, 0, s * .36 + w / 2, s], fill=cols[1]); d.rectangle([0, s / 2 - w / 2, s, s / 2 + w / 2], fill=cols[1])
    elif kind == "thai":
        bands = [0, 1, 2, 2, 1, 0]; hts = [1, 1, 2, 2, 1, 1]; y = 0
        for b, h in zip(bands, hts):
            d.rectangle([0, y, s, y + s * h / 8], fill=cols[b]); y += s * h / 8
    elif kind == "greece":
        for i in range(9): d.rectangle([0, i * s / 9, s, (i + 1) * s / 9], fill=cols[i % 2])
        d.rectangle([0, 0, s * 5 / 9, s * 5 / 9], fill=cols[0]); w = s / 9
        d.rectangle([s * 2 / 9, 0, s * 3 / 9, s * 5 / 9], fill=cols[1]); d.rectangle([0, s * 2 / 9, s * 5 / 9, s * 3 / 9], fill=cols[1])
    elif kind == "chile":
        d.rectangle([0, 0, s, s / 2], fill=cols[1]); d.rectangle([0, s / 2, s, s], fill=cols[2]); d.rectangle([0, 0, s / 2.2, s / 2], fill=cols[0])
        cx, cy, r = s / 4.4, s / 4, s / 10
        d.polygon([(cx + r * math.cos(math.pi / 2 + k * 4 * math.pi / 5) * (1 if k % 1 == 0 else .4), cy - r * math.sin(math.pi / 2 + k * 4 * math.pi / 5)) for k in range(5)], fill=cols[1])
    elif kind == "brazil":
        d.rectangle([0, 0, s, s], fill=cols[0]); d.polygon([(s * .08, s / 2), (s / 2, s * .14), (s * .92, s / 2), (s / 2, s * .86)], fill=cols[1])
        d.ellipse([s * .3, s * .3, s * .7, s * .7], fill=cols[2])
    mask = Image.new("L", (s, s), 0); ImageDraw.Draw(mask).ellipse([0, 0, s - 1, s - 1], fill=255)
    im.putalpha(mask)
    sh = Image.new("RGBA", (s, s), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([s * .18, s * .12, s * .5, s * .38], fill=(255, 255, 255, 70))
    im.alpha_composite(sh)
    ImageDraw.Draw(im).ellipse([1, 1, s - 2, s - 2], outline=(255, 255, 255, 230), width=4)
    return im


class Battle:
    def __init__(self, n, ep=None):
        rng = random.Random(5000 + n); self.rng = rng
        self.ser, self.ser_t, self.part, europe = series_for(ep or {"n": n})
        pool = [f for f in FLAGS if f[0] in EUROPE] if europe else FLAGS
        new = ep is not None and ep.get("date", "")[:10] >= "2026-12-16"
        k = rng.choice([8, 10, 10]) if new else rng.choice([10, 12, 12, 14])  # 13.12.: fewer flags from 16.12.
        self.f = rng.sample(pool, k); self.k = k
        # 13.12.: real tournament – yesterday's winner of the same series returns as champion
        self.champ = None
        ch = (ep or {}).get("champ")
        if ch:
            cf = next((f for f in FLAGS if f[0] == ch), None)
            if cf is not None:
                if cf not in self.f: self.f[0] = cf
                self.champ = self.f.index(cf)
        self.guest = None
        gu = (ep or {}).get("guest")
        if gu:
            gf = next(f for f in FLAGS if f[0] == gu)
            if gf not in self.f: self.f[-1] = gf
            self.guest = self.f.index(gf)
        ang = np.linspace(0, 2 * np.pi, k, endpoint=False) + rng.random()
        pos = np.stack([CX + 300 * np.cos(ang), CY + 300 * np.sin(ang)], 1).astype(float)
        va = np.array([rng.uniform(0, 2 * np.pi) for _ in range(k)])
        vel = np.stack([np.cos(va), np.sin(va)], 1) * rng.uniform(380, 460)
        hp = np.full(k, 100.0); alive = np.ones(k, bool)
        dt = 1 / (FPS * 4); t = 0.0
        self.hist = []; self.events = []; self.sfx = []
        cool = {}
        while t < 120 and alive.sum() > 1:
            arena = max(240, AR - t * 6.0)
            na = alive.sum(); spd = 420 + (k - na) * 30
            for i in np.nonzero(alive)[0]:
                pos[i] += vel[i] * dt
                d = pos[i] - (CX, CY); dist = np.hypot(*d)
                if dist + RB > arena:
                    nrm = d / dist; vn = vel[i] @ nrm
                    if vn > 0: vel[i] -= 2 * vn * nrm
                    pos[i] = (CX, CY) + nrm * (arena - RB)
                sp = np.hypot(*vel[i]); vel[i] *= spd / sp
            ids = np.nonzero(alive)[0]
            for a in range(len(ids)):
                for b in range(a + 1, len(ids)):
                    i, j = ids[a], ids[b]
                    dv = pos[j] - pos[i]; dist = np.hypot(*dv)
                    if 0 < dist < 2 * RB:
                        nrm = dv / dist; rv = (vel[j] - vel[i]) @ nrm
                        if rv < 0:
                            vel[i] += rv * nrm; vel[j] -= rv * nrm
                            if cool.get((i, j), -1) < t:
                                cool[(i, j)] = t + 0.3
                                loser = i if rng.random() < 0.5 else j
                                hp[loser] -= rng.uniform(14, 30) * (1 + max(0, t - 25) / 10)
                                self.sfx.append((t, rng.choice([392, 440, 523, 587]), 0.45))
                                if hp[loser] <= 0:
                                    alive[loser] = False; self.events.append((t, loser, na - 1))
                                    self.sfx.append((t, 196, 0.9))
                        ov = 2 * RB - dist; pos[i] -= nrm * ov / 2; pos[j] += nrm * ov / 2
            if int(t * FPS * 4) % 4 == 0:
                self.hist.append((pos.copy(), hp.copy(), alive.copy(), arena))
            t += dt
        self.hist.append((pos.copy(), hp.copy(), alive.copy(), arena))
        self.end_t = t
        self.winner = int(np.nonzero(alive)[0][0])
        self.scale = (T_END - T0) / max(1e-6, self.end_t)
        self.sfx = [(T0 + a * self.scale, f, v) for a, f, v in self.sfx]
        self.sfx += [(T_END, 784, 1.0), (T_END + .12, 1046, .9)] 

    def state(self, t):
        if t < T0: return self.hist[0]
        if t >= T_END - 1e-6: return self.hist[-1]
        rt = (t - T0) / self.scale
        return self.hist[min(len(self.hist) - 1, int(rt * FPS))]


class Video:
    def __init__(self, n, ep=None):
        self.n = n; self.b = Battle(n, ep)
        self.spr = [flag_img(kind, cols) for _, kind, cols in self.b.f]
        pal = [((10, 26, 46), (18, 50, 80)), ((24, 12, 30), (54, 22, 60)), ((12, 28, 16), (24, 60, 32)), ((30, 20, 8), (64, 40, 14))][n % 4]
        bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg)
        for y in range(H):
            k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(pal[0][i] + (pal[1][i] - pal[0][i]) * k) for i in range(3)))
        self.bg = bg.convert("RGBA")

    def frame(self, t):
        b = self.b
        pos, hp, alive, arena = b.state(min(t, T_END))
        f = self.bg.copy(); d = ImageDraw.Draw(f)
        d.ellipse([CX - arena - 8, CY - arena - 8, CX + arena + 8, CY + arena + 8], outline=(255, 255, 255, 255), width=8)
        rt = (min(t, T_END) - T0) / b.scale if t >= T0 else -1
        for i in range(b.k):
            if not alive[i]:
                dead = [e for e in b.events if e[1] == i]
                if dead and 0 <= rt - dead[0][0] < 0.5 / b.scale * b.scale:
                    pass
                continue
            x, y = pos[i]
            f.alpha_composite(self.spr[i], (int(x - RB), int(y - RB)))
            if i == b.champ:
                d.ellipse([x - RB - 7, y - RB - 7, x + RB + 7, y + RB + 7], outline=(255, 215, 60), width=6)
                d.text((x, y - RB - 14), "CHAMP", font=C.font(C.F_BLACK, 28), fill=(255, 215, 60), anchor="ms")
            if i == b.guest:
                d.ellipse([x - RB - 7, y - RB - 7, x + RB + 7, y + RB + 7], outline=(255, 90, 90), width=6)
                d.text((x, y - RB - 14), "YOU ASKED", font=C.font(C.F_BLACK, 26), fill=(255, 120, 120), anchor="ms")
            # hp bar
            w = 90; frac = max(0, hp[i]) / 100
            d.rectangle([x - w / 2, y + RB + 8, x + w / 2, y + RB + 18], fill=(0, 0, 0))
            d.rectangle([x - w / 2, y + RB + 8, x - w / 2 + w * frac, y + RB + 18], fill=(80, 230, 120) if frac > .4 else (255, 90, 80))
        n_alive = int(alive.sum())
        # HUD
        C.paste(f, C.text_sprite(b.ser if b.part == 0 else f"{b.ser} – PART {b.part}", C.F_BLACK, 46, (255, 220, 60), 3), W // 2, 80, center=True)
        C.rrect(f, (300, 120, W - 300, 230), 40, fill=(0, 0, 0, 160))
        C.paste(f, C.text_sprite(f"{n_alive} LEFT", C.F_BLACK, 76, (255, 255, 255)), W // 2, 175, center=True)
        # kill feed (last 3 eliminations)
        if T0 <= t < T_END:
            feed = [e for e in b.events if T0 + e[0] * b.scale <= t][-3:]
            for j, (et, i, left) in enumerate(reversed(feed)):
                age = t - (T0 + et * b.scale)
                a = 1 - C.clamp((age - 2.5) / 0.6)
                C.paste(f, C.text_sprite(f"{b.f[i][0]} OUT!", C.F_BLACK, 52, (255, 110, 100), 3), W // 2, 1560 + j * 70, alpha=a, center=True)
        if t < 2.8:
            a = 1 - C.clamp((t - 2.3) / 0.5)
            C.paste(f, C.text_sprite("PICK A COUNTRY!", C.F_BLACK, 96, (255, 255, 255), 5), W // 2, 330, alpha=a, scale=1 + 0.05 * math.sin(t * 8), center=True)
            C.paste(f, C.text_sprite("Who survives?", C.F_BLACK, 76, (255, 220, 60), 5), W // 2, 1620, alpha=a, center=True)
            for i in range(b.k):
                if pos is not None and alive[i]:
                    x, y = pos[i]; C.paste(f, C.text_sprite(b.f[i][0], C.F_BLACK, 30, (255, 255, 255), 3), int(x), int(y - RB - 22), alpha=1 - C.clamp((t - 2.3) / 0.5), center=True)
        if t >= T_END:
            w = b.winner; k = C.ease_out((t - T_END) / .6)
            C.rrect(f, (80, 1440, W - 80, 1800), 50, fill=(0, 0, 0, int(200 * k)))
            C.paste(f, self.spr[w].resize((140, 140), Image.BICUBIC), W // 2, 1530, alpha=k, center=True)
            msg = f"{b.f[w][0]} DEFENDS THE TITLE!" if w == b.champ else f"{b.f[w][0]} WINS!"
            C.paste(f, C.block_sprite(msg, C.F_BLACK, 900, 100, 60, (255, 230, 80), 1, 5), W // 2, 1670, alpha=k, scale=.8 + .2 * k, center=True)
            if t > T_END + 1.2 and b.part == 0:
                C.paste(f, C.text_sprite("Want your country next? Comment it!", C.F_BOLD, 44, (255, 255, 255)), W // 2, 1760, alpha=C.clamp(t - T_END - 1.5), center=True)
            elif t > T_END + 1.2:
                C.paste(f, C.text_sprite(f"Champion returns in Part {b.part + 1} tomorrow", C.F_BOLD, 44, (255, 255, 255)), W // 2, 1760, alpha=C.clamp(t - T_END - 1.5), center=True)
        return f


import json as _json, os as _os
_CH_CACHE = {}
def champion(ep):
    """winner of yesterday's episode in the same series (same slot), re-simulated from its episode number. Chain starts 16.12."""
    if "date" not in ep or ep["date"][:10] <= "2026-12-16" or ep.get("slot3"): return None
    prev = (_dt.date.fromisoformat(ep["date"][:10]) - _dt.timedelta(days=1)).isoformat(); slot2 = bool(ep.get("slot2"))
    key = (prev, slot2)
    if key in _CH_CACHE: return _CH_CACHE[key]
    root = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))); rows = []
    for fn in ("log/scheduled.json", "media/manifest.json"):
        try: rows += _json.load(open(_os.path.join(root, fn)))
        except Exception: pass
    hit = [e for e in rows if e.get("channel") == "country" and e.get("date", "").startswith(prev) and int(e["date"][11:13]) >= 10 and e["date"][:16] != "2026-12-19T14:20" and (int(e["date"][11:13]) < 15) == slot2]  # 08:xx = slot3, nicht Teil der Serien
    res = None
    if hit:
        n = int(hit[-1]["file"].split("_")[-1].split(".")[0])
        pep = {"n": n, "date": prev, "slot2": slot2}; pep["champ"] = champion(pep)
        b = Battle(n, pep); res = b.f[b.winner][0]
    _CH_CACHE[key] = res
    return res


def make(ep, out, preview=None):
    if "champ" not in ep: ep = dict(ep, champ=champion(ep))
    v = Video(ep["n"], ep); b = v.b
    C.render(v.frame, DUR, out, ["epic", "tension", "playful"][ep["n"] % 3], ep["n"], preview, sfx=None if preview else b.sfx)
    order = [x[0] for x in b.f]; names_sorted = sorted(order, key=lambda nm: (nm != "SWITZERLAND", order.index(nm)))
    em = "".join(emoji(nm) for nm in names_sorted[:3])
    T = [f"{b.ser_t} – Part {b.part} {em} Who Survives?", f"{b.ser_t} Part {b.part}: {b.k} Flags, 1 Winner {em}",
         f"{b.ser_t} – Part {b.part} {em} Is Your Country In?", f"Who Wins {b.ser_t} Part {b.part}? {em}"]
    if b.champ is not None:
        cn = b.f[b.champ][0].title(); T = [f"Can {cn} Defend The Title? {b.ser_t} Part {b.part} {em}", f"{b.ser_t} Part {b.part}: {cn} Returns As Champion {em}"]
    if ep.get("slot3"):
        T = [f"Pick A Country – Last One Standing Wins 🏆 {em}", f"{b.k} Countries, 1 Survivor – Pick Yours! {em}",
             f"Pick Your Country Before The Battle Starts {em}", f"Which Country Survives? {b.k} Flags Battle {em}",
             f"Is Your Country The Last One Left? {em}", f"{b.k} Flags In 1 Arena – Who Stays? {em}", f"Guess The Last Flag Standing {em}",
             f"How Long Does Your Country Survive? {em}", f"Pick A Flag – Only 1 Stays In {em}", f"Who Gets Knocked Out First? {em}",
             f"Your Country vs {b.k - 1} Others – Can It Win? {em}", f"Pick A Country Before The First Knockout {em}", f"Which Flag Wins This Round? {em}",
             f"Flags Collide – Who Survives? {em}", f"Choose Your Flag: Last One Wins {em}"]
    title = T[((ep["n"] if ep.get("slot3") else ep["n"] // 2) + ep.get("tshift", 0)) % len(T)] + " #shorts"
    names = ", ".join(x[0].title() for x in b.f)
    if ep.get("slot3"):
        desc = (f"{b.k} countries enter the arena – only one survives. Pick your country in the first 2 seconds and comment where it finished! 👇\n\n"
                f"In this battle: {names}.\n\nRandom computer simulation just for fun – no political meaning. Made by Pick A Country.\n\n#shorts #countryballs #flags #battleroyale #simulation")
        return {"title": title[:100], "description": desc, "tags": ["country battle", "countryballs", "flag battle", "pick a country", "battle royale", "simulation"], "kids": "no"}
    desc = (f"{b.ser_t} – Part {b.part}. {b.k} countries enter the arena – only one survives. Pick your country in the first 2 seconds and comment where it finished! The winner returns in Part {b.part + 1} tomorrow 👇\n\n"
            f"In this battle: {names}.\n\nRandom computer simulation just for fun – no political meaning. Made by Pick A Country.\n\n#shorts #countryballs #flags #battleroyale #simulation")
    return {"title": title[:100], "description": desc, "tags": ["country battle", "countryballs", "flag battle", "pick a country", "battle royale", "simulation"], "kids": "no"}
