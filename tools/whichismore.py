"""Which Is More?: 5 rounds of real-number comparisons with countdown + reveal."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import common as C
from common import W, H

OR_, PU, YEL, WHITE, DARK = (255,140,60), (140,90,255), (255,222,60), (255,255,255), (20,14,40)
INTRO, ROUND, OUTRO = 0.0, 3.8, 0.5  # 20.12. Nutzer: harter Schnitt max ~1.3 s nach dem Ergebnis (Retention-Analyse)  # 13.12. (Fable): shorter outro -> faster loop
NR = 3            # v3 (11.12.): 3 fast rounds (~13 s total)
CD0, CD_END = 0.0, 1.8

def bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    left = x < W/2 + (y - H/2) * 0.25
    t = (y / H)[..., None]
    a = np.where(left[..., None], np.array((255,160,70)) * (1 - t) + np.array((255,110,40)) * t,
                 np.array((160,110,255)) * (1 - t) + np.array((110,60,240)) * t)
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")

_BG = None
class Quiz:
    def __init__(self, ep):
        global _BG
        if _BG is None: _BG = bg()
        self.ep = ep; rnd = random.Random(ep["n"])
        self.rounds = []
        for r in ep["set"]["rounds"][:NR]:
            a = (r[0], r[1], r[2]); b = (r[3], r[4], r[5])
            if rnd.random() < 0.5: a, b = b, a
            self.rounds.append((a, b))
        self.dur = INTRO + ROUND * len(self.rounds) + OUTRO
        # 13.12.: alternate bar palette per episode (variant)
        self.ca, self.cb = [(OR_, PU), ((0, 200, 190), (255, 90, 150)), ((80, 170, 255), (255, 170, 40))][ep['n'] % 3]
        self.t_title = C.shadowed(C.text_sprite("WHICH IS MORE?", C.F_BLACK, 108, WHITE))
        self.t_cat = C.shadowed(C.text_sprite(ep["set"]["cat"].upper(), C.F_BLACK, 80, YEL))
        self.t_top = C.shadowed(C.block_sprite(f"WHICH IS MORE? CAN YOU GET {NR}/{NR}?", C.F_BLACK, 1000, 74, 48, YEL, 1))
        self.handle = C.text_sprite("@WhichIsMoreQuiz", C.F_MED, 40, (255,255,255))
        self.items = [[C.shadowed(C.block_sprite(x[0], C.F_BLACK, 380, 76, 40, WHITE, 3)) for x in ab] for ab in self.rounds]
        self.vals = [[C.shadowed(C.block_sprite(x[2], C.F_BLACK, 420, 70, 40, YEL, 2)) for x in ab] for ab in self.rounds]

    def vs(self, fr, y, scale=1.0):
        r = int(78 * scale)
        C.rrect(fr, [W/2 - r, y - r, W/2 + r, y + r], r, fill=DARK + (255,), outline=WHITE + (255,), width=7)
        C.paste(fr, C.text_sprite("VS", C.F_BLACK, int(70 * scale), YEL), W/2, y)

    def frame(self, t):
        fr = _BG.copy()
        C.paste(fr, self.t_top, W/2, 120, 1, 1 + 0.05 * math.sin(t * 7) * (t < 1.5))
        if t < self.dur - OUTRO:
            k = int((t - INTRO) / ROUND); lt = t - INTRO - k * ROUND
            (a, b) = self.rounds[k]
            C.paste(fr, C.shadowed(C.text_sprite(f"ROUND {k+1}/{NR}", C.F_BLACK, 60, WHITE)), W/2, 225)
            slide = C.ease_out((lt + 0.15) / 0.3)
            for side, cx in enumerate((250, 830)):
                C.paste(fr, self.items[k][side], cx + (1 - slide) * (-160 if side == 0 else 160), 560, slide)
            self.vs(fr, 560, 1 + 0.25 * (1 - C.ease_out(lt / 0.3)))
            if lt < CD_END:
                rem = 1 - lt / CD_END
                C.rrect(fr, [140, 1000, 940, 1040], 20, fill=(0,0,0,110)); d = ImageDraw.Draw(fr)
                d.rounded_rectangle([140, 1000, 140 + max(40, int(800 * rem)), 1040], 20, fill=YEL if rem > 0.35 else (255,80,60))
                C.paste(fr, C.shadowed(C.text_sprite("Guess fast!", C.F_BLACK, 70, WHITE)), W/2, 1140, 1, 1 + 0.06 * math.sin(lt * 12))
            else:
                rt = lt - CD_END; p = C.ease_out(rt / 0.4)
                mx = max(a[1], b[1]); base_y = 1520; maxh = 560
                win = 0 if a[1] > b[1] else 1
                for side, (it, cx, col) in enumerate(((a, 270, self.ca), (b, 810, self.cb))):
                    hgt = max(20, maxh * (it[1] / mx) ** 0.5 * p)
                    C.rrect(fr, [cx - 150, base_y - hgt, cx + 150, base_y], 24, fill=DARK + (235,), outline=col + (255,), width=10)
                    C.paste(fr, self.vals[k][side], cx, base_y - hgt - 70, C.ease_out((rt - 0.3) / 0.25))
                    if side == win and rt > 0.5:
                        C.paste(fr, C.shadowed(C.text_sprite("MORE!", C.F_BLACK, 72, YEL)), cx, base_y + 75, 1, 1 + 0.25 * (1 - C.ease_out((rt - 0.5) / 0.25)))
            for i in range(NR):
                x = W/2 - 80 + i * 80; done = i < k or (i == k and lt >= CD_END + 0.5)
                C.rrect(fr, [x - 22, 1720 - 22, x + 22, 1720 + 22], 22, fill=(YEL if done else (255,255,255)) + (255 if done else 80,))
        else:
            lt = t - (self.dur - OUTRO)
            C.paste(fr, C.shadowed(C.block_sprite("How many did you get?", C.F_BLACK, 940, 110, 70, WHITE, 2)), W/2, 650, C.ease_out(lt / 0.25))
            C.paste(fr, C.shadowed(C.text_sprite(f"_ / {NR}", C.F_BLACK, 220, YEL)), W/2, 920, C.ease_out((lt - 0.1) / 0.2))
            C.paste(fr, C.shadowed(C.text_sprite("Comment your score!", C.F_BLACK, 70, WHITE)), W/2, 1140, C.ease_out((lt - 0.25) / 0.2))
        C.paste(fr, self.handle, W/2, 1860, 0.9)
        return fr

    def sfx(self):
        ev = []
        for k in range(len(self.rounds)):
            t0 = INTRO + k * ROUND
            ev += [(t0 + 0.05, 660, 0.5), (t0 + 0.65, 660, 0.5), (t0 + 1.25, 660, 0.6), (t0 + CD_END + 0.05, 988, 0.9), (t0 + CD_END + 0.17, 1318, 0.8)]
        return ev

def make(ep, out, preview=None):
    q = Quiz(ep)
    C.render(q.frame, q.dur, out, "playful", ep["n"], preview, sfx=q.sfx())
    s = ep["set"]
    desc = (f"Higher or lower – {NR} rounds: {s['cat']}. Guess which is more before the timer runs out – how many did you get right? Comment your score! 👇\n\n"
            f"Sources: {s['src'].replace(' Numbers are rounded.', '').rstrip('. ')}. Numbers are rounded.\n\n#shorts #quiz #trivia #higherorlower #whichismore")
    T = [f"Higher Or Lower: {s['cat']} – Can You Get 3/3? 🤔", f"Which Is More? {s['cat']} – 3 Seconds Each ⏱️",
         f"{s['cat']}: Higher Or Lower In 3 Seconds 🤔", f"Guess Fast: {s['cat']} Higher Or Lower ⏱️"]
    return {"title": (T[(ep["n"] + ep.get("tshift", 0)) % len(T)] + " #shorts")[:100], "description": desc, "tags": ["quiz", "trivia", "higher or lower", "which is more", "general knowledge", s["cat"].lower()], "kids": "no"}
