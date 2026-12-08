"""Which Is More?: 5 rounds of real-number comparisons with countdown + reveal."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import common as C
from common import W, H

OR_, PU, YEL, WHITE, DARK = (255,140,60), (140,90,255), (255,222,60), (255,255,255), (20,14,40)
INTRO, ROUND, OUTRO = 2.2, 5.2, 3.6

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
        for r in ep["set"]["rounds"]:
            a = (r[0], r[1], r[2]); b = (r[3], r[4], r[5])
            if rnd.random() < 0.5: a, b = b, a
            self.rounds.append((a, b))
        self.dur = INTRO + ROUND * len(self.rounds) + OUTRO
        self.t_title = C.shadowed(C.text_sprite("WHICH IS MORE?", C.F_BLACK, 108, WHITE))
        self.t_cat = C.shadowed(C.text_sprite(ep["set"]["cat"].upper(), C.F_BLACK, 80, YEL))
        self.handle = C.text_sprite("@WhichIsMoreQuiz", C.F_MED, 40, (255,255,255))
        self.items = [[C.shadowed(C.block_sprite(x[0], C.F_BLACK, 370, 60, 36, WHITE, 3)) for x in ab] for ab in self.rounds]
        self.vals = [[C.shadowed(C.block_sprite(x[2], C.F_BLACK, 420, 70, 40, YEL, 2)) for x in ab] for ab in self.rounds]

    def vs(self, fr, y, scale=1.0):
        r = int(78 * scale)
        C.rrect(fr, [W/2 - r, y - r, W/2 + r, y + r], r, fill=DARK + (255,), outline=WHITE + (255,), width=7)
        C.paste(fr, C.text_sprite("VS", C.F_BLACK, int(70 * scale), YEL), W/2, y)

    def frame(self, t):
        fr = _BG.copy()
        if t < INTRO:
            C.paste(fr, self.t_title, W/2, 760, 1, 1 + 0.08 * (1 - C.ease_out(t / 0.4)))
            C.paste(fr, self.t_cat, W/2, 920, C.ease_out((t - 0.4) / 0.4))
            C.paste(fr, C.shadowed(C.text_sprite("5 rounds. Keep your streak.", C.F_BOLD, 52, WHITE)), W/2, 1060, C.ease_out((t - 0.8) / 0.4))
            self.vs(fr, 520, 1 + 0.05 * math.sin(t * 6))
        elif t < self.dur - OUTRO:
            k = int((t - INTRO) / ROUND); lt = t - INTRO - k * ROUND
            (a, b) = self.rounds[k]
            C.paste(fr, C.shadowed(C.text_sprite(f"ROUND {k+1}/5", C.F_BLACK, 70, WHITE)), W/2, 170)
            C.paste(fr, C.text_sprite(self.ep["set"]["cat"], C.F_BOLD, 40, (255,255,255)), W/2, 245, 0.85)
            slide = C.ease_out(lt / 0.4)
            for side, (it, cx) in enumerate(((a, 250), (b, 830))):
                C.paste(fr, self.items[k][side], cx + (1 - slide) * (-300 if side == 0 else 300), 560, slide)
            self.vs(fr, 560, 1 + 0.25 * (1 - C.ease_out(lt / 0.3)))
            if lt < 3.0:
                n = 3 - int((lt - 0.5) / 0.83) if lt > 0.5 else 3
                if lt > 0.5:
                    C.paste(fr, C.shadowed(C.text_sprite(str(max(1, n)), C.F_BLACK, 230, WHITE)), W/2, 1050, 1, 1 + 0.3 * (1 - C.ease_out(((lt - 0.5) % 0.83) / 0.25)))
                    C.paste(fr, C.shadowed(C.text_sprite("Guess now!", C.F_BOLD, 56, WHITE)), W/2, 1250, 0.9)
            else:
                rt = lt - 3.0; p = C.ease_out(rt / 0.8)
                mx = max(a[1], b[1]); base_y = 1500; maxh = 520
                win = 0 if a[1] > b[1] else 1
                for side, (it, cx, col) in enumerate(((a, 270, OR_), (b, 810, PU))):
                    hgt = max(20, maxh * (it[1] / mx) ** 0.5 * p)
                    C.rrect(fr, [cx - 150, base_y - hgt, cx + 150, base_y], 24, fill=DARK + (235,), outline=col + (255,), width=10)
                    C.paste(fr, self.vals[k][side], cx, base_y - hgt - 70, C.ease_out((rt - 0.5) / 0.3))
                    if side == win and rt > 0.9:
                        C.paste(fr, C.shadowed(C.text_sprite("MORE ✓" if False else "MORE!", C.F_BLACK, 64, YEL)), cx, base_y + 70, 1, 1 + 0.15 * (1 - C.ease_out((rt - 0.9) / 0.3)))
            # streak dots
            for i in range(5):
                x = W/2 - 160 + i * 80; done = i < k or (i == k and lt >= 3.9)
                C.rrect(fr, [x - 22, 1700 - 22, x + 22, 1700 + 22], 22, fill=(YEL if done else (255,255,255)) + (255 if done else 80,))
        else:
            lt = t - (self.dur - OUTRO)
            C.paste(fr, C.shadowed(C.block_sprite("How many did you get right?", C.F_BLACK, 940, 110, 70, WHITE, 2)), W/2, 650, C.ease_out(lt / 0.4))
            C.paste(fr, C.shadowed(C.text_sprite("Comment your score! 👇" if False else "Comment your score!", C.F_BLACK, 80, YEL)), W/2, 880, C.ease_out((lt - 0.5) / 0.4))
            C.paste(fr, C.shadowed(C.text_sprite("FOLLOW FOR A NEW GAME DAILY", C.F_BLACK, 62, WHITE)), W/2, 1080, C.ease_out((lt - 1.1) / 0.4))
        C.paste(fr, self.handle, W/2, 1860, 0.9)
        return fr

def make(ep, out, preview=None):
    q = Quiz(ep)
    C.render(q.frame, q.dur, out, "playful", ep["n"], preview)
    s = ep["set"]
    desc = (f"5 rounds: {s['cat']}. Guess which is more before the countdown ends – how many did you get right? Comment your score! 👇\n\n"
            f"Sources: {s['src']}. Numbers are rounded.\n\n#shorts #quiz #trivia #higherorlower #whichismore")
    return {"title": f"Which Is More? {s['cat']} Edition 🤔 #shorts"[:100], "description": desc, "tags": ["quiz", "trivia", "higher or lower", "which is more", "general knowledge", s["cat"].lower()], "kids": "no"}
