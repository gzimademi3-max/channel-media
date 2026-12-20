"""Track The Ball (18.12.2026, Fable-Entscheid: Ersatz für JarWorld auf demselben YouTube-Kanal).
Hütchenspiel in 3 Levels (3, 4, 5 Becher), jedes Level schneller. Zuschauer kommentieren ihre Antworten."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
import common as C

W, H = C.W, C.H
THEMES = [  # bg top, bg bottom, table, cup main, cup dark, accent
    ((18, 52, 40), (8, 22, 18), (22, 92, 62), (215, 45, 50), (140, 22, 30), (255, 215, 90)),
    ((22, 26, 58), (8, 10, 26), (36, 48, 110), (240, 190, 60), (170, 120, 20), (120, 220, 255)),
    ((46, 18, 60), (16, 6, 24), (82, 36, 110), (230, 232, 240), (150, 155, 175), (255, 120, 200)),
    ((60, 28, 14), (24, 10, 6), (120, 60, 30), (40, 150, 230), (20, 85, 150), (255, 230, 120)),
]
LEVELS = [(3, 6, 0.50), (4, 9, 0.40), (5, 13, 0.30)]  # cups, swaps, seconds per swap
SHOW, GUESS, REVEAL, END = 0.55, 1.7, 0.9, 1.0  # 20.12. Nutzer: harter Schnitt max ~1.3 s nach dem Ergebnis (Retention-Analyse)  # 20.12. Nutzer: Hook sofort, kein Vorspiel
BASE_Y = 1130

def cup_sprite(w, main, dark):
    s = 2; cw, ch = w * s, int(w * 1.15) * s
    im = Image.new("RGBA", (cw, ch + 40 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top, bot = int(cw * 0.22), int(cw * 0.04)
    # body with vertical shading stripes
    for x in range(bot, cw - bot):
        k = (x - bot) / (cw - 2 * bot)
        shade = 0.55 + 0.45 * math.sin(math.pi * min(1, k * 1.15))
        col = tuple(int(dark[i] + (main[i] - dark[i]) * shade) for i in range(3))
        y0 = int(ch * 0.06)
        # trapezoid: narrower at top
        xl = bot + (top - bot) * 0  # placeholder for readability
        d.line([(x, y0), (x, ch)], fill=col + (255,))
    mask = Image.new("L", im.size, 0); md = ImageDraw.Draw(mask)
    md.polygon([(top, int(ch * 0.06)), (cw - top, int(ch * 0.06)), (cw - bot, ch), (bot, ch)], fill=255)
    md.ellipse([top, int(ch * 0.06) - 14 * s, cw - top, int(ch * 0.06) + 14 * s], fill=255)
    md.ellipse([bot, ch - 18 * s, cw - bot, ch + 18 * s], fill=255)
    body = Image.new("RGBA", im.size, (0, 0, 0, 0)); body.paste(im, (0, 0), mask)
    d = ImageDraw.Draw(body)
    d.ellipse([top, int(ch * 0.06) - 14 * s, cw - top, int(ch * 0.06) + 14 * s], fill=tuple(min(255, c + 40) for c in main) + (255,))
    d.ellipse([bot, ch - 18 * s, cw - bot, ch + 18 * s], outline=tuple(max(0, c - 30) for c in dark) + (255,), width=5 * s)
    for k in (0.35, 0.6):  # decorative bands
        y = int(ch * k); xl = bot + (top - bot) * (1 - k);
        d.line([(xl + 6 * s, y), (cw - xl - 6 * s, y)], fill=(255, 255, 255, 70), width=6 * s)
    d.line([(int(cw * 0.3), int(ch * 0.15)), (int(cw * 0.22), int(ch * 0.9))], fill=(255, 255, 255, 80), width=10 * s)
    return body.resize((cw // s, body.height // s), Image.LANCZOS)

def ball_sprite(r):
    s = 3; im = Image.new("RGBA", (2 * r * s, 2 * r * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(r * s, 0, -1):
        k = i / (r * s); col = (int(150 + 105 * (1 - k) ** 0.6), int(20 + 60 * (1 - k) ** 3), int(30 + 60 * (1 - k) ** 3))
        off = int((1 - k) * r * s * 0.35)
        d.ellipse([r * s - i - off, r * s - i - off, r * s + i - off, r * s + i - off], fill=col + (255,))
    return im.resize((2 * r, 2 * r), Image.LANCZOS)


class Video:
    def __init__(self, n):
        self.n = n; rnd = random.Random(9000 + n)
        th = THEMES[n % len(THEMES)]; self.th = th
        bg = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(bg)
        for y in range(H):
            k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(th[0][i] + (th[1][i] - th[0][i]) * k) for i in range(3)) + (255,))
        d.ellipse([-200, BASE_Y - 120, W + 200, BASE_Y + 330], fill=th[2] + (255,))
        glow = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse([40, 220, W // 4 - 40, 330], fill=(255, 255, 255, 40))
        bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)).resize((W, H)))
        self.bg = bg
        self.ball = ball_sprite(42)
        self.shadow = Image.new("RGBA", (260, 60), (0, 0, 0, 0)); ImageDraw.Draw(self.shadow).ellipse([0, 0, 260, 60], fill=(0, 0, 0, 90))
        self.shadow = self.shadow.filter(ImageFilter.GaussianBlur(8))
        # build the levels
        self.levels = []; t = 0.0; self.sfx = []
        for li, (nc, ns, dt) in enumerate(LEVELS):
            cw = {3: 250, 4: 205, 5: 172}[nc]
            xs = [W / 2 + (i - (nc - 1) / 2) * (W - 120) / nc for i in range(nc)]
            spr = cup_sprite(cw, th[3], th[4])
            ball_slot = rnd.randrange(nc)
            swaps = []
            for k in range(ns):
                if rnd.random() < 0.55:
                    a = ball_slot; b = rnd.choice([x for x in range(nc) if x != a])
                else:
                    a, b = rnd.sample(range(nc), 2)
                swaps.append((a, b))
                if ball_slot == a: ball_slot = b
                elif ball_slot == b: ball_slot = a
            L = dict(nc=nc, xs=xs, spr=spr, swaps=swaps, dt=dt, start=t, slot0=None, final=ball_slot)
            # initial slot = reverse the swaps
            s0 = ball_slot
            for a, b in reversed(swaps):
                if s0 == a: s0 = b
                elif s0 == b: s0 = a
            L["slot0"] = s0
            L["t_shuffle"] = t + SHOW; L["t_guess"] = L["t_shuffle"] + ns * dt
            L["t_reveal"] = L["t_guess"] + GUESS; L["end"] = L["t_reveal"] + REVEAL
            for k in range(ns): self.sfx.append((L["t_shuffle"] + k * dt, 700 + 60 * li, 0.22))
            for k in range(3): self.sfx.append((L["t_guess"] + k * GUESS / 3, 1000, 0.18))
            self.sfx.append((L["t_reveal"], 1320, 0.45))
            self.levels.append(L); t = L["end"]
        self.dur = t + END

    def state(self, L, t):
        """cup slot positions (x, y offset, scale, z) for each slot-owner at time t; ball slot."""
        nc = L["nc"]; xs = L["xs"]
        # cups are identified by their starting slot; track current slot per cup
        cur = list(range(nc)); ball_cup = L["slot0"]
        pos = {c: (xs[c], 0.0, 1.0) for c in range(nc)}
        if t >= L["t_shuffle"]:
            k_done = min(len(L["swaps"]), int((t - L["t_shuffle"]) / L["dt"]))
            for a, b in L["swaps"][:k_done]:
                ca, cb = cur.index(a), cur.index(b); cur[ca], cur[cb] = b, a
            pos = {c: (xs[cur[c]], 0.0, 1.0) for c in range(nc)}
            if k_done < len(L["swaps"]):
                p = C.ease_io(((t - L["t_shuffle"]) % L["dt"]) / L["dt"])
                a, b = L["swaps"][k_done]; ca, cb = cur.index(a), cur.index(b)
                arc = 95 * min(1, abs(xs[a] - xs[b]) / 300 + 0.4)
                pos[ca] = (xs[a] + (xs[b] - xs[a]) * p, -arc * math.sin(math.pi * p), 1 - 0.08 * math.sin(math.pi * p))
                pos[cb] = (xs[b] + (xs[a] - xs[b]) * p, arc * 0.35 * math.sin(math.pi * p), 1 + 0.05 * math.sin(math.pi * p))
        return pos, ball_cup, cur

    def frame(self, t):
        f = self.bg.copy(); th = self.th
        L = next((l for l in self.levels if t < l["end"]), self.levels[-1])
        li = self.levels.index(L); nc = L["nc"]
        pos, ball_cup, cur = self.state(L, t)
        # lift amount of the ball cup
        lift = 0.0
        if t < L["t_shuffle"]:
            lift = 1.0 if t < L["start"] + 0.55 else 1 - C.ease_io((t - L["start"] - 0.55) / 0.4)
        elif t >= L["t_reveal"]:
            lift = C.ease_out((t - L["t_reveal"]) / 0.35)
        # header
        C.paste(f, C.text_sprite(f"LEVEL {li + 1}", C.F_BLACK, 110, th[5], 4), W // 2, 270, center=True)
        C.paste(f, C.text_sprite(f"{nc} CUPS  •  {len(L['swaps'])} SWAPS", C.F_BOLD, 50, (255, 255, 255), 2), W // 2, 380, center=True)
        if li == 0 and t < L["t_shuffle"] + 1.2:
            C.paste(f, C.text_sprite("Watch the red ball. Don't blink!", C.F_BOLD, 54, (255, 255, 255), 3), W // 2, 520, center=True)
        elif L["t_shuffle"] <= t < L["t_guess"] and li == 2:
            C.paste(f, C.text_sprite("FASTEST LEVEL!", C.F_BLACK, 64, (255, 90, 90), 3), W // 2, 520, center=True, scale=1 + 0.05 * math.sin(t * 12))
        # ball + cups, back to front
        order = sorted(range(nc), key=lambda c: pos[c][2])
        bx = L["xs"][L["slot0"] if t < L["t_shuffle"] else L["final"]]
        for c in order:
            x, dy, sc = pos[c]
            C.paste(f, self.shadow, int(x), BASE_Y + 10, alpha=0.8, center=True)
        if lift > 0:
            C.paste(f, self.ball, int(bx), BASE_Y - 42, center=True)
        for c in order:
            x, dy, sc = pos[c]
            spr = L["spr"]
            up = (lift * 230 if c == ball_cup else 0)
            if t >= L["t_reveal"] and c != ball_cup: up = 0
            img = spr if abs(sc - 1) < 1e-3 else spr.resize((int(spr.width * sc), int(spr.height * sc)), Image.BILINEAR)
            f.alpha_composite(img, (int(x - img.width / 2), int(BASE_Y + 25 - img.height + dy - up)))
        # guess phase: numbers + countdown
        if t >= L["t_guess"]:
            for s in range(nc):
                x = L["xs"][s]; good = t >= L["t_reveal"] and s == L["final"]
                col = (70, 220, 120) if good else (255, 255, 255)
                C.rrect(f, (x - 52, BASE_Y + 95, x + 52, BASE_Y + 199), 52, fill=(0, 0, 0, 150), outline=col + (255,), width=6)
                C.paste(f, C.text_sprite(str(s + 1), C.F_BLACK, 70, col), int(x), BASE_Y + 147, center=True)
        if L["t_guess"] <= t < L["t_reveal"]:
            p = (t - L["t_guess"]) / GUESS
            C.paste(f, C.text_sprite("WHICH CUP?", C.F_BLACK, 96, (255, 255, 255), 4), W // 2, 690, center=True, scale=1 + 0.04 * math.sin(t * 10))
            C.rrect(f, (190, 790, W - 190, 820), 15, fill=(255, 255, 255, 60))
            C.rrect(f, (190, 790, 190 + int((W - 380) * (1 - p)), 820), 15, fill=th[5] + (255,))
        if t >= L["t_reveal"] and t < L["end"]:
            C.paste(f, C.text_sprite(f"CUP {L['final'] + 1}!", C.F_BLACK, 110, (70, 220, 120), 4), W // 2, 700, center=True,
                    scale=0.8 + 0.2 * C.ease_out((t - L["t_reveal"]) / 0.3))
        if t >= self.levels[-1]["end"]:
            a = C.ease_out((t - self.levels[-1]["end"]) / 0.35)
            C.rrect(f, (90, 1450, W - 90, 1700), 40, fill=(255, 255, 255, int(235 * a)))
            C.paste(f, C.text_sprite("How many did you get?", C.F_BLACK, 66, (20, 20, 30)), W // 2, 1530, alpha=a, center=True)
            C.paste(f, C.text_sprite("Comment 1/3, 2/3 or 3/3!", C.F_BOLD, 56, (200, 40, 60)), W // 2, 1625, alpha=a, center=True)
        else:
            # progress dots for the 3 levels
            for i in range(3):
                col = th[5] if i <= li else (255, 255, 255)
                C.rrect(f, (W // 2 - 110 + i * 80 - 25, 1530, W // 2 - 110 + i * 80 + 25, 1545), 8, fill=col + ((255,) if i <= li else (90,)))
        C.paste(f, C.text_sprite("Track The Ball", C.F_BOLD, 34, (210, 210, 225)), W // 2, H - 150, alpha=0.7, center=True)
        return f


def make(ep, out, preview=None):
    v = Video(ep["n"])
    if out != "/tmp/_meta_only":
        C.render(v.frame, v.dur, out, ["tension", "playful", "dark"][ep["n"] % 3], ep["n"], preview, sfx=None if preview else v.sfx)
    T = ["Can You Track The Ball? Level 3 Gets Fast 👀", "3 Cups, 1 Ball – Where Is It? 👀", "Don't Blink: Which Cup Has The Ball? 👀",
         "Only Sharp Eyes Get 3/3 – Track The Ball 👀", "5 Cups, 13 Swaps – Can You Still Follow It? 👀", "Watch The Red Ball… Which Cup? 👀",
         "Level 1 Easy, Level 3 Impossible? Track The Ball 👀", "How Many Levels Can You Track? 👀", "Find The Ball After 13 Swaps 👀",
         "Can You Beat Level 3? Cup Game Challenge 👀", "Eyes On The Ball – 3 Levels, Getting Faster 👀", "Which Cup? Can You Survive Level 3? 👀",
         "Track The Red Ball – Can You Get 3/3? 👀", "Cup Game: Where Did The Ball Go? 👀", "Can You Follow 3 Cups? Then 5? 👀", "Keep Your Eyes On The Red Ball 👀",
         "The Cups Get Faster – Can You Keep Up? 👀", "3 Levels Of The Cup Game – Score Yourself 👀", "Ball Under Which Cup? Level 3 Is Fast 👀",
         "Can You Track It To The End? Cup Game 👀", "Cup Shuffle Challenge: 3 Levels 👀", "Is Your Eye Faster Than The Cups? 👀",
         "Where's The Ball? 3 Levels, No Rewind 👀", "Cup Game Speed Test – How Far Do You Get? 👀",
         "Where Did You Lose The Ball? 👀", "Stay Focused: 3 Rounds Of Cups 👀", "Which Level Beats You? Cup Game 👀", "Follow One Ball Through The Chaos 👀",
         "Left, Middle Or Right? Find The Ball 👀", "Your Eyes vs 3 Levels Of Cups 👀", "Can You Keep Track When It Speeds Up? 👀", "Pick A Cup Before The Reveal 👀",
         "Did You Get All 3 Cups Right? 👀", "Swap After Swap – Is The Ball Still There? 👀", "Focus Test: Follow The Red Ball 👀", "How Good Is Your Focus? 3 Cup Levels 👀",
         "One Ball, Too Many Swaps 👀", "Guess The Cup – Level 3 Is The Real Test 👀", "Look Away And You Lose The Ball 👀", "Final Level: Which Cup Is It? 👀",
         "Can You Win 3 Rounds In A Row? 👀", "Slow At First… Then Not 👀 Track The Ball", "Are You Sure It's That Cup? 👀", "The Ball Is Under One Of These Cups 👀",
         "Follow It With Your Finger – Does It Help? 👀", "Try It With A Friend: Who Tracks Longer? 👀",
         "The Ball Moves, Your Eyes Follow 👀", "Which Cup Would You Bet Your Pride On? 👀", "3 Cups Feel Easy. 5 Cups Don't. 👀", "Lost It At Level 2? Be Honest 👀", "The Red Ball Never Leaves The Cups 👀", "Can You Call It Before The Cup Lifts? 👀", "Every Swap Is A Chance To Lose It 👀", "Quick Hands, Quick Eyes – Cup Game 👀", "Middle Cup… Or Is It? 👀", "One Look Away Costs You The Round 👀", "How Long Can You Keep The Ball In Sight? 👀", "Cup Game: Trust Your Eyes Or Your Gut? 👀"]
    title = T[(ep["n"] + ep.get("tshift", 0)) % len(T)] + " #shorts"
    desc = ("Follow the red ball through 3 levels – each one faster than the last. Which cup was it? Comment your score (1/3, 2/3 or 3/3)! 👇\n\n"
            "Answers are revealed at the end of each level.\n\n#shorts #cupgame #eyetest #challenge #puzzle")
    return {"title": title[:100], "description": desc, "tags": ["cup game", "track the ball", "eye test", "shell game", "brain game", "challenge"], "kids": "no"}
