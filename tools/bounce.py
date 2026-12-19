"""Bounce Lab: oddly satisfying ball physics. Modes: 'escape' (ball breaks out of spinning rings) and 'grow' (ball grows on every bounce)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import common as C

W, H, FPS = C.W, C.H, C.FPS
DUR = 20.0  # 13.12. (Fable): 24 -> 20 s
CX, CY = W // 2, 1010
THEMES = [  # bg top, bg bottom, palette
    ((8, 8, 16), (20, 14, 38), [(255, 71, 87), (255, 193, 7), (46, 213, 115), (30, 144, 255), (165, 94, 234), (255, 127, 180)]),
    ((4, 12, 20), (8, 34, 48), [(0, 245, 212), (0, 187, 249), (155, 93, 229), (241, 91, 181), (254, 228, 64)]),
    ((18, 10, 6), (40, 18, 10), [(255, 190, 11), (251, 86, 7), (255, 0, 110), (131, 56, 236), (58, 134, 255)]),
    ((10, 10, 10), (28, 28, 28), [(240, 240, 240), (180, 180, 180), (120, 220, 255), (255, 120, 120)]),
    ((6, 16, 10), (12, 40, 22), [(170, 255, 0), (0, 255, 135), (0, 200, 255), (255, 230, 0)]),
]
PENTA = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3, 784.0, 880.0]


class Sim:
    def __init__(self, n, step=None):
        # 15.12. (Zuschauerwunsch): "grow" waechst pro Aufprall um einen FESTEN Betrag (Regel wird eingeblendet).
        # Den Betrag so waehlen, dass der Ball rechtzeitig voll wird.
        if step is None and ["escape", "split", "grow", "escape"][n % 4] == "grow":
            best = None
            for c in [x / 2 for x in range(4, 41)]:
                cand = Sim(n, step=c)
                if cand.done_t is not None:
                    best = cand
                    if cand.done_t <= DUR - 1.8 - 0.4:
                        break
            if best is not None:
                self.__dict__.update(best.__dict__); return
        self.step = step
        rng = random.Random(9000 + n)
        self.rng = rng
        # 13.12.: third mode "split" (every bounce spawns a new ball) – cycle escape/split/grow/escape
        self.mode = ["escape", "split", "grow", "escape"][n % 4]
        self.fail = n % 8 == 3  # every 4th escape episode ends "so close" for suspense
        self.theme = THEMES[n % len(THEMES)]
        self.trail = n % 2 == 0
        self.g = rng.uniform(900, 1500)
        dt = 1 / (FPS * 8)
        self.frames = []  # per video frame: (balls[(x,y,r)], rings_alive list, escaped count)
        self.sfx = []
        T0, T1 = 0.3, DUR - 1.8
        if self.mode == "escape":
            k = rng.choice([12, 14, 16, 18, 20])
            self.k = k
            rmin, rmax = 120, 480
            self.rings = [dict(r=rmin + (rmax - rmin) * i / (k - 1), gap=math.radians(rng.uniform(34, 48)),
                               a0=rng.uniform(0, 2 * math.pi), w=rng.choice([-1, 1]) * rng.uniform(0.8, 1.8) * (1 + i * 0.03),
                               alive=True, col=self.theme[2][i % len(self.theme[2])], t_break=None) for i in range(k)]
            x, y, r = CX, CY, 18
            vx, vy = rng.uniform(-260, 260), rng.uniform(-120, 120)
        else:
            self.k = 0; self.rings = []
            self.R = 430
            x, y, r = CX + rng.uniform(-60, 60), CY - 150, 14
            vx, vy = rng.uniform(-420, 420), 0
        self.split_frames = []
        if self.mode == "split":
            self._split(rng, T0, T1, dt)
            return
        t = 0.0; bounce_i = 0; done_t = None; last_esc = T0
        target = (T1 - 1.2 - T0) / max(1, self.k)
        steps = int(DUR * FPS * 8)
        for s in range(steps):
            if T0 <= t <= T1 and done_t is None:
                vy += self.g * dt
                x += vx * dt; y += vy * dt
                dx, dy = x - CX, y - CY; d = math.hypot(dx, dy) or 1e-6
                if self.mode == "escape":
                    inner = next((R for R in self.rings if R["alive"]), None)
                    if inner is None:
                        done_t = t
                    elif d + r >= inner["r"] - 6:
                        ang = math.atan2(dy, dx) % (2 * math.pi)
                        a = (inner["a0"] + inner["w"] * (t - T0)) % (2 * math.pi)
                        rel = (ang - a) % (2 * math.pi)
                        if rel < inner["gap"] and d + r < inner["r"] + 30:
                            if d > inner["r"]:
                                inner["alive"] = False; inner["t_break"] = t; last_esc = t
                                self.sfx.append((t, PENTA[min(9, sum(not q["alive"] for q in self.rings) % 10)] * 2, 0.9))
                        elif not (self.fail and sum(q["alive"] for q in self.rings) == 1) and t - last_esc > max(0.3, (T1 - 0.8 - t) / max(1, sum(q["alive"] for q in self.rings))) * 1.15 and d + r >= inner["r"] - 6:
                            inner["alive"] = False; inner["t_break"] = t; last_esc = t
                            self.sfx.append((t, PENTA[min(9, sum(not q["alive"] for q in self.rings) % 10)] * 2, 0.9))
                        else:
                            nx, ny = dx / d, dy / d
                            vn = vx * nx + vy * ny
                            if vn > 0:
                                vx -= 2 * vn * nx; vy -= 2 * vn * ny
                                sp = math.hypot(vx, vy); boost = max(1.0, 650 / max(sp, 1))
                                vx *= 1.01 * min(boost, 1.25); vy *= 1.01 * min(boost, 1.25)
                                self.sfx.append((t, PENTA[bounce_i % 10], 0.55)); bounce_i += 1
                                left = sum(q["alive"] for q in self.rings); due = (T1 - 1.0 - t) / max(1, left)
                                if t - last_esc > min(target, max(0.25, due)) * 0.45: inner["gap"] = min(math.radians(220), inner["gap"] + math.radians(22))
                            x, y = CX + nx * (inner["r"] - 6 - r), CY + ny * (inner["r"] - 6 - r)
                else:
                    if d + r >= self.R:
                        nx, ny = dx / d, dy / d
                        vn = vx * nx + vy * ny
                        if vn > 0:
                            vx -= 2 * vn * nx; vy -= 2 * vn * ny
                            if self.step is not None:
                                r = min(self.R - 2, r + self.step)
                            else:
                                rate = bounce_i / max(0.5, t - T0); need = (self.R - 40 - r) / max(1.0, rate * max(0.3, T1 - 0.1 - t))
                                r = min(self.R - 2, r + max(1.5, min(14.0, need * rng.uniform(0.65, 0.95))))
                            sp = math.hypot(vx, vy)
                            if sp < 700: vx, vy = vx * 700 / sp, vy * 700 / sp
                            self.sfx.append((t, PENTA[bounce_i % 10], 0.6)); bounce_i += 1
                        x, y = CX + nx * (self.R - r - 0.5), CY + ny * (self.R - r - 0.5)
                        if r >= self.R - (14 if self.step is not None else 40): done_t = t
            if s % 8 == 0:
                self.frames.append((x, y, r, [q["alive"] for q in self.rings], sum(not q["alive"] for q in self.rings), done_t))
            t += dt
        self.done_t = done_t
        self.bounces = bounce_i


    def _split(self, rng, T0, T1, dt):
        self.target = rng.choice([50, 64, 80, 100]); self.k = self.target
        R, r = self.R, 13
        balls = [[CX + rng.uniform(-40, 40), CY - 200, rng.uniform(-380, 380), 0.0, 0]]
        t, last, done_t, steps = 0.0, 0.0, None, int(DUR * FPS * 8)
        for st in range(steps):
            if T0 <= t <= T1 and done_t is None:
                born = []
                for b in balls:
                    b[3] += self.g * dt; b[0] += b[2] * dt; b[1] += b[3] * dt
                    dx, dy = b[0] - CX, b[1] - CY; d = math.hypot(dx, dy) or 1e-6
                    if d + r >= R:
                        nx, ny = dx / d, dy / d; vn = b[2] * nx + b[3] * ny
                        if vn > 0:
                            b[2] -= 2 * vn * nx; b[3] -= 2 * vn * ny
                            sp = math.hypot(b[2], b[3])
                            if sp < 650: b[2], b[3] = b[2] * 650 / sp, b[3] * 650 / sp
                            n_ = len(balls) + len(born)
                            gap = max(0.02, (T1 - 1.2 - t) / max(1, self.target - n_))
                            if n_ < self.target and t - last >= gap * 0.9:
                                a = math.atan2(b[3], b[2]) + rng.uniform(-0.6, 0.6); sp = math.hypot(b[2], b[3])
                                born.append([b[0], b[1], sp * math.cos(a), sp * math.sin(a), n_]); last = t
                                self.sfx.append((t, PENTA[n_ % 10], 0.5))
                        b[0], b[1] = CX + nx * (R - r - 0.5), CY + ny * (R - r - 0.5)
                balls += born
                if len(balls) >= self.target: done_t = t
            if st % 8 == 0:
                self.split_frames.append([(b[0], b[1], b[4]) for b in balls])
                self.frames.append((CX, CY, r, [], len(balls), done_t))
            t += dt
        self.done_t = done_t; self.bounces = len(balls)


class Video:
    def __init__(self, n):
        self.n = n
        self.s = Sim(n)
        th = self.s.theme
        bg = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(bg)
        for y in range(H):
            k = y / H
            d.line([(0, y), (W, y)], fill=tuple(int(th[0][i] + (th[1][i] - th[0][i]) * k) for i in range(3)))
        self.bg = bg.convert("RGBA")
        self.trail = []

    def frame(self, t):
        s = self.s
        i = min(len(s.frames) - 1, int(t * FPS))
        x, y, r, alive, esc, done = s.frames[i]
        f = self.bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        T0 = 0.3
        if s.mode == "escape":
            for q, a in zip(s.rings, alive):
                rr = q["r"]
                if a:
                    ang = math.degrees(q["a0"] + q["w"] * max(0, t - T0))
                    gap = math.degrees(q["gap"])
                    d.arc([CX - rr, CY - rr, CX + rr, CY + rr], ang + gap, ang + 360, fill=q["col"], width=9)
                elif q["t_break"] is not None and t - q["t_break"] < 0.6:
                    k = (t - q["t_break"]) / 0.6
                    rr2 = rr * (1 + 0.25 * k)
                    col = q["col"] + (int(255 * (1 - k)),)
                    d.ellipse([CX - rr2, CY - rr2, CX + rr2, CY + rr2], outline=col, width=max(1, int(9 * (1 - k))))
        elif s.mode == "split":
            d.ellipse([CX - s.R, CY - s.R, CX + s.R, CY + s.R], outline=s.theme[2][0], width=10)
            pal = s.theme[2]
            for bx, by, bi in s.split_frames[i]:
                d.ellipse([bx - r, by - r, bx + r, by + r], fill=pal[bi % len(pal)] + (255,))
        else:
            R = s.R
            col = s.theme[2][0]
            d.ellipse([CX - R, CY - R, CX + R, CY + R], outline=col, width=10)
        # trail
        if s.trail and s.mode != "split":
            for j in range(1, 10):
                ii = max(0, i - j * 2)
                tx, ty, tr = s.frames[ii][:3]
                a = int(110 * (1 - j / 10))
                d.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=(255, 255, 255, a))
        bcol = (255, 255, 255) if s.mode == "escape" else s.theme[2][1 % len(s.theme[2])]
        if s.mode != "split":
            d.ellipse([x - r, y - r, x + r, y + r], fill=bcol + (255,))
        f.alpha_composite(ov)
        # HUD
        if s.mode == "escape":
            hook = f"Can 1 ball escape {s.k} rings?"
            counter = f"RINGS LEFT: {s.k - esc}"
        elif s.mode == "split":
            hook = f"Every bounce = 1 new ball. Can it reach {s.target}?"
            counter = f"BALLS: {esc}"
        else:
            hook = "Every bounce makes it bigger – can it fill the circle?"
            if getattr(s, "step", None):
                full = s.R - 14
                counter = f"FILLED: {min(100, int(100 * (r / full) ** 2))}%"
                if done is None or t < done:
                    rule = C.text_sprite(f"EVERY BOUNCE: RADIUS +{s.step:g} PX", C.F_BLACK, 50, (255, 230, 80), 3)
                    C.paste(f, rule, W // 2, 1505, center=True)
                    nb = sum(1 for (st, _, _) in s.sfx if st <= t)
                    C.paste(f, C.text_sprite(f"BOUNCES: {nb}", C.F_BOLD, 54, (255, 255, 255), 3), W // 2, 1720, center=True)
            else:
                counter = f"FILLED: {min(100, int(100 * r / (s.R - 40)))}%"
        if done is None and not (s.mode == "escape" and t > DUR - 2.2):
            spr = C.block_sprite(hook, C.F_BLACK, 940, 84, 52, (255, 255, 255), 2, 3)
            sc = 1.0 if t < 2.5 else 0.72
            C.paste(f, spr, W // 2, 300 if t < 2.5 else 250, alpha=1.0, scale=sc, center=True)
        cs = C.text_sprite(counter, C.F_BLACK, 96, (255, 255, 255), 4)
        C.paste(f, cs, W // 2, 1600, center=True)
        if done is None and s.mode == "escape" and t > DUR - 2.2:
            k = C.ease_out((t - DUR + 2.2) / 0.5)
            C.paste(f, C.text_sprite("SO CLOSE!", C.F_BLACK, 150, (255, 120, 120), 6), W // 2, 330, alpha=k, scale=0.7 + 0.3 * k, center=True)
            C.paste(f, C.text_sprite("Rematch tomorrow?", C.F_BOLD, 64, (255, 255, 255)), W // 2, 470, alpha=C.clamp((t - DUR + 1.6) * 2), center=True)
        if done is not None and t > done + 0.3:
            k = C.ease_out((t - done - 0.3) / 0.6)
            msg = "ESCAPED!" if s.mode == "escape" else (f"{s.target} BALLS!" if s.mode == "split" else "FULL!")
            if s.mode == "grow" and getattr(s, "step", None) and t > done + 0.9:
                C.paste(f, C.text_sprite(f"Full after {s.bounces} bounces!", C.F_BLACK, 64, (255, 255, 255), 3), W // 2, 1720, center=True)
            sp = C.text_sprite(msg, C.F_BLACK, 150, (255, 230, 80), 6)
            C.paste(f, sp, W // 2, 330, alpha=k, scale=0.7 + 0.3 * k, center=True)
            if t > done + 0.9:
                C.paste(f, C.text_sprite("Did you guess it?", C.F_BOLD, 64, (255, 255, 255)), W // 2, 470, alpha=C.clamp((t - done - 0.9) * 2), center=True)
        return f


def make(ep, out, preview=None):
    v = Video(ep["n"])
    s = v.s
    C.render(v.frame, DUR, out, ["playful", "nature", "dark"][ep["n"] % 3], ep["n"], preview, sfx=None if preview else s.sfx)
    if s.mode == "escape":
        T = [f"Can 1 Ball Escape {s.k} Spinning Rings? 🟡", f"{s.k} Rings, 1 Ball – Can It Escape? 😮", f"Will The Ball Escape All {s.k} Rings? 🌀",
             f"1 Ball, {s.k} Rings – How Many Can It Break? 🔊", f"Can It Break {s.k} Rings Before Time Runs Out? 🟡", f"{s.k} Rings Left… Will It Escape? 😮",
             f"How Many Of {s.k} Rings Can It Break? 🤔", f"Find The Gap: 1 Ball vs {s.k} Rings 👀", f"Trapped Behind {s.k} Rings – Any Way Out? 🌀",
             f"Guess: Does It Get Through {s.k} Rings? 🟡", f"Ring By Ring – Can It Clear All {s.k}? 🔊", f"The Ball Wants Out: {s.k} Rings To Go 😬",
             f"{s.k} Gaps To Find Before The End ⏱️", f"Will The Last Of {s.k} Rings Hold? 😱"]
        desc = f"One ball, {s.k} spinning rings, one gap in each. Can it break out? Watch till the end 👇\n\nComputer physics simulation made by The Bounce Lab.\n\n#shorts #satisfying #oddlysatisfying #physics #simulation #bouncelab"
    elif s.mode == "split":
        T = [f"Every Bounce Makes 1 New Ball – Can It Reach {s.target}? 🟡", f"1 Ball Becomes {s.target}? Every Bounce Splits It 😮",
             f"How Fast Does 1 Ball Become {s.target}? 🌀", f"Each Bounce = New Ball – {s.target} Before Time Runs Out? 🔊",
             f"1 Ball, Then 2, Then… {s.target}? 👀", f"Guess How Many Balls At The End – {s.target}? 🤔", f"It Starts With 1 Ball – Does It Hit {s.target}? 🟡",
             f"Count The Balls: Can They Reach {s.target}? 🔢", f"When Will There Be {s.target} Balls? ⏱️", f"Ball Multiplier: From 1 To {s.target}? 😮",
             f"More Bounces, More Balls – Goal: {s.target} 🌀", f"Too Many Balls? Target {s.target} 😬"]
        desc = f"Every time a ball hits the wall, a new ball is born. Can 1 ball become {s.target} before time runs out? Guess in the comments 👇\n\nComputer physics simulation made by The Bounce Lab.\n\n#shorts #satisfying #oddlysatisfying #physics #simulation #bouncelab"
    else:
        T = ["Every Bounce Makes It Bigger – Can It Fill The Circle? 🟡", "Can 1 Ball Fill The Whole Circle? 😮", "It Grows With Every Bounce – Will It Fill 100%? 🌀", "How Many Bounces To Fill The Circle? 🔊",
             "Bigger After Every Bounce – Can It Reach 100%? 🟡", "Guess The Bounce Count Before It Fills Up 😮", "1 Tiny Ball, 1 Huge Circle – Will It Fill It? 🌀",
             "Each Bounce = Bigger Ball – How Long Until It's Full? 🔊", "Can A Growing Ball Fill The Circle In 20 Seconds? 🟡", "From Tiny To Full – Count The Bounces 😮", "How Big Can 1 Ball Get? Watch Every Bounce 😮", "Guess: Full Circle Or Not? 🟡", "The Ball Never Stops Growing – What Happens? 🌀",
             "Less Space After Every Bounce 😬 Will It Fill Up?", "Count Along: Bounces Until It's Full 🔢", "Small Ball, Big Plan – Can It Fill The Ring? 🟡",
             "Watch The Space Disappear – Full Or Not? 🌀", "When Does The Ball Touch Every Side? 🤔", "It Gets Faster To Fill… Or Does It? 👀", "Does It Reach The Edge? Growing Ball 🔊"]
        desc = (f"Every bounce makes the ball's radius grow by exactly {s.step:g} px. " if getattr(s, "step", None) else "Every bounce makes the ball grow. ") + "How many bounces until it fills the circle? Guess in the comments 👇\n\nComputer physics simulation made by The Bounce Lab.\n\n#shorts #satisfying #oddlysatisfying #physics #simulation #bouncelab"
    title = T[(ep["n"] + ep.get("tshift", 0)) % len(T)] + " #shorts"
    return {"title": title[:100], "description": desc,
            "tags": ["satisfying", "oddly satisfying", "physics simulation", "bouncing ball", "ball escape", "simulation"], "kids": "no"}
