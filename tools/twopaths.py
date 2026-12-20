"""Two Paths: two people, same start, different money choices — animated race chart."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import common as C
from common import W, H

GREEN, RED, GOLD, WHITE, MUTED = (46,220,140), (255,92,92), (255,200,70), (242,245,250), (175,185,215)
DUR, T0, T1 = 11.3, -0.9, 9.4  # 20.12. Nutzer: harter Schnitt max ~1.3 s nach dem Ergebnis (Retention-Analyse)  # 20.12. Nutzer: Hook sofort, kein Vorspiel

def series(p, years):
    vals, v = [0.0], 0.0
    m = p.get("monthly", 0); r = p.get("rate", 0) / 12
    for mo in range(years * 12):
        y = mo // 12
        contrib = m + p.get("grow", 0) * y
        if y < p.get("start", 0) or ("stop" in p and y >= p["stop"]): contrib = 0
        v = v * (1 + r) + contrib
        if mo % 12 == 11: vals.append(v)
    return np.array(vals)

def bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W/2) / (W*0.8))**2 + ((y - H*0.5) / (H*0.65))**2).clip(0, 1)
    img = np.array((24,30,58), np.float32) * (1 - d[..., None]) + np.array((10,12,24), np.float32) * d[..., None]
    im = Image.fromarray(img.astype(np.uint8)).convert("RGBA")
    g = Image.new("RGBA", (W, H), (0,0,0,0)); gd = ImageDraw.Draw(g)
    for xx in range(0, W, 90): gd.line([(xx, 0), (xx, H)], fill=(255,255,255,10))
    for yy in range(0, H, 90): gd.line([(0, yy), (W, yy)], fill=(255,255,255,10))
    im.alpha_composite(g); return im

_BG = None
class Race:
    def __init__(self, sc, n=0):
        global _BG
        self.mystery = n % 2 == 1  # 13.12. variant: card values hidden until the outro ('Guess the gap')
        if _BG is None: _BG = bg()
        self.sc = sc; self.Y = sc["years"]
        self.A = series(sc["a"], self.Y); self.B = series(sc["b"], self.Y)
        self.mx = max(self.A.max(), self.B.max(), 1)
        self.title = C.shadowed(C.block_sprite(sc["title"].upper(), C.F_BLACK, 960, 104, 64, WHITE, 2))
        self.same = C.shadowed(C.text_sprite(f"Guess the gap after {sc['years']} years 👇".replace(" 👇", ""), C.F_BOLD, 52, GOLD))
        self.na = C.text_sprite(sc["a"]["name"], C.F_BLACK, 58, GREEN); self.nb = C.text_sprite(sc["b"]["name"], C.F_BLACK, 58, RED)
        self.da = C.block_sprite(sc["a"]["desc"], C.F_MED, 430, 36, 26, MUTED, 2); self.db = C.block_sprite(sc["b"]["desc"], C.F_MED, 430, 36, 26, MUTED, 2)
        self.disc = C.text_sprite("Simplified simulation. Not financial advice.", C.F_MED, 30, (140,150,180))
        self.handle = C.text_sprite("@TwoPathsSim", C.F_MED, 40, (185,195,220))
        self.cx0, self.cx1, self.cy0, self.cy1 = 110, 970, 820, 1480

    def yr(self, t): return C.clamp((t - T0) / (T1 - T0)) * self.Y

    def val(self, arr, y):
        i = int(y); f = y - i
        return arr[min(i, self.Y)] * (1 - f) + arr[min(i + 1, self.Y)] * f

    def frame(self, t):
        fr = _BG.copy(); d = ImageDraw.Draw(fr)
        y = self.yr(t); age = self.sc["start_age"] + int(y)
        intro = t < T0
        # header
        if t < 2.0:
            C.paste(fr, self.title, W/2, 160, 1 - C.clamp((t - 1.7) / 0.3), 1 + 0.04 * math.sin(t * 7))
            C.paste(fr, self.same, W/2, 335, 1 - C.clamp((t - 1.7) / 0.3))
        if t >= 2.0:
            C.paste(fr, C.shadowed(C.text_sprite(f"AGE {age}", C.F_BLACK, 120, WHITE)), W/2, 200)
            C.paste(fr, C.text_sprite(f"Year {int(y)} of {self.Y}", C.F_MED, 40, MUTED), W/2, 290)
            if self.mystery and t < T1 + 0.3:
                C.paste(fr, C.shadowed(C.text_sprite("GUESS THE GAP: $___", C.F_BLACK, 56, GOLD)), W/2, 1690)
        # two cards
        for k, (nm, ds, arr, col, cx) in enumerate(((self.na, self.da, self.A, GREEN, 280), (self.nb, self.db, self.B, RED, 800))):
            a = C.ease_out((t + 0.2 - 0.1 * k) / 0.3)
            top = 380
            C.rrect(fr, [cx - 245, top, cx + 245, top + 330], 30, fill=(0,0,0,int(120 * a)), outline=col + (int(200 * a),), width=4)
            C.paste(fr, nm, cx, top + 55, a); C.paste(fr, ds, cx, top + 135, a)
            if not intro:
                v = self.val(arr, y)
                C.paste(fr, C.text_sprite("$ ???" if self.mystery else "$" + C.fmt_num(v), C.F_BLACK, 84, col), cx, top + 250)
        # chart
        if not intro:
            x0, x1, y0, y1 = self.cx0, self.cx1, self.cy0, self.cy1
            C.rrect(fr, [x0 - 30, y0 - 30, x1 + 30, y1 + 50], 30, fill=(0,0,0,100)); d = ImageDraw.Draw(fr)
            n = int(y)
            for arr, col in ((self.B, RED), (self.A, GREEN)):
                pts = [(x0 + (x1 - x0) * k / self.Y, y1 - (y1 - y0) * arr[k] / self.mx) for k in range(n + 1)]
                pts.append((x0 + (x1 - x0) * y / self.Y, y1 - (y1 - y0) * self.val(arr, y) / self.mx))
                if len(pts) > 1:
                    # 20.12.: nur den Bereich um die Kurve weichzeichnen (Rand 120 px, ausserhalb ist alles leer) -> gleiches Bild, viel schneller
                    bx0, by0 = max(0, int(min(p[0] for p in pts)) - 120), max(0, int(min(p[1] for p in pts)) - 120); bx1, by1 = min(W, int(max(p[0] for p in pts)) + 121), min(H, int(max(p[1] for p in pts)) + 121)
                    gl = Image.new("RGBA", (bx1 - bx0, by1 - by0), (0,0,0,0)); ImageDraw.Draw(gl).line([(x - bx0, y - by0) for x, y in pts], fill=col + (150,), width=22, joint="curve")
                    fr.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10)), (bx0, by0)); d = ImageDraw.Draw(fr)
                    d.line(pts, fill=col, width=9, joint="curve")
                    px, py = pts[-1]; d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=col, outline=WHITE, width=4)
            d.text((x0, y1 + 10), f"Age {self.sc['start_age']}", font=C.font(C.F_MED, 32), fill=MUTED)
            lbl = f"Age {self.sc['start_age'] + self.Y}"
            d.text((x1 - C.font(C.F_MED, 32).getlength(lbl), y1 + 10), lbl, font=C.font(C.F_MED, 32), fill=MUTED)
        # outro
        if t >= T1 + 0.3:
            lt = t - T1 - 0.3
            fr.alpha_composite(Image.new("RGBA", (W, H), (0,0,0,int(185 * C.clamp(lt / 0.5)))))
            a, b = self.A[-1], self.B[-1]
            diff = abs(a - b); win = self.sc["a"]["name"] if a >= b else self.sc["b"]["name"]
            C.paste(fr, C.shadowed(C.text_sprite(f"AGE {self.sc['start_age'] + self.Y}", C.F_BLACK, 110, WHITE)), W/2, 520, C.ease_out(lt / 0.3))
            C.paste(fr, C.text_sprite(f"{self.sc['a']['name']}: ${C.fmt_num(a)}", C.F_BLACK, 80, GREEN), W/2, 720, C.ease_out((lt - 0.2) / 0.3))
            C.paste(fr, C.text_sprite(f"{self.sc['b']['name']}: ${C.fmt_num(b)}", C.F_BLACK, 80, RED), W/2, 840, C.ease_out((lt - 0.4) / 0.3))
            C.paste(fr, C.shadowed(C.text_sprite(f"Difference: ${C.fmt_num(diff)}", C.F_BLACK, 76, GOLD)), W/2, 1010, C.ease_out((lt - 0.7) / 0.3), 1 + 0.1 * math.sin(max(0, lt - 1.0) * 5) * C.clamp((lt - 0.7) / 0.3))
            C.paste(fr, C.shadowed(C.text_sprite("Which path are you on?", C.F_BOLD, 64, WHITE)), W/2, 1200, C.ease_out((lt - 1.2) / 0.3))
            C.paste(fr, C.shadowed(C.text_sprite("FOLLOW FOR THE NEXT RACE", C.F_BLACK, 68, GREEN)), W/2, 1350, C.ease_out((lt - 1.7) / 0.3))
        C.paste(fr, self.disc, W/2, 1610, 0.9)
        C.paste(fr, self.handle, W/2, 1860, 0.9)
        return fr

def make(ep, out, preview=None):
    sc = ep["scenario"]; r = Race(sc, ep["n"])
    C.render(r.frame, DUR, out, "tension", ep["n"], preview)
    a, b = r.A[-1], r.B[-1]
    desc = (f"{sc['a']['name']}: {sc['a']['desc']}. {sc['b']['name']}: {sc['b']['desc']}. After {sc['years']} years the gap is ${C.fmt_num(abs(a-b))}. Which path are you on? 👇\n\n"
            f"Simplified simulation with constant average returns ({sc['a'].get('rate',0)*100:.0f}% for {sc['a']['name']}). Real markets go up and down. Not financial advice.\n\n"
            "#shorts #personalfinance #investing #money #compoundinterest #twopaths")
    if " After " in sc["title"]:  # 13.12. (Fable): pattern "X vs Y After N Years", no "Money 💸"
        T = [f"{sc['title']} 😳", f"{sc['title']} – Guess The Gap", f"{sc['title']} – Which Path Are You On?"]
    else:
        T = [f"{sc['title']} After {sc['years']} Years 😳", f"{sc['title']} – Guess The Gap After {sc['years']} Years", f"{sc['title']}: Same Salary, Different Life"]
    return {"title": (T[(ep["n"] + ep.get("tshift", 0)) % len(T)] + " #shorts")[:100], "description": desc, "tags": ["personal finance", "money", "investing", "compound interest", "simulation", "saving"], "kids": "no"}
