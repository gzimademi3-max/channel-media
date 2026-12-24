"""Spot It Fast (18.12.2026, Fable-Entscheid: Ersatz für The Money Fork auf demselben YouTube-Kanal).
Raster voller gleicher Emojis, eines ist anders. 3 Runden, jede grösser/kniffliger, Timer, dann Auflösung.
Emojis: Noto Color Emoji (SIL Open Font License)."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import common as C

W, H = C.W, C.H
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
# (common, odd) – similar-looking pairs, easy → hard
PAIRS = [("😀", "😃"), ("🙂", "🙃"), ("😊", "☺"), ("🐻", "🐨"), ("🍎", "🍅"), ("🌕", "🌝"), ("🐱", "🐯"), ("😐", "😑"),
         ("🍊", "🍑"), ("🐶", "🐺"), ("😴", "😪"), ("🍪", "🥯"), ("🐸", "🐲"), ("⚽", "🏐"), ("🌸", "💮"), ("🥝", "🍈"),
         ("😺", "😸"), ("🐥", "🐤"), ("🍩", "🥯"), ("🌲", "🌳"), ("🦊", "🐱"), ("😮", "😯"), ("🍋", "🍌"), ("🐟", "🐠"),
         ("😁", "😄"), ("🐹", "🐭"), ("🍓", "🍒"), ("🌻", "🌼"), ("🐼", "🐻"), ("😗", "😙"), ("🥚", "🥔"), ("🐳", "🐋")]
ROUNDS = [(5, 7, 4.0), (7, 10, 5.0), (9, 13, 6.0)]  # cols, rows, seconds
REVEAL, END = 1.5, 1.6
GRID_TOP, GRID_BOT = 560, 1560
THEMES = [((255, 214, 92), (255, 160, 60)), ((120, 210, 255), (90, 120, 255)), ((255, 140, 190), (190, 90, 230)), ((140, 235, 170), (40, 170, 140))]
_cache = {}

def emoji(ch, size):
    k = (ch, size)
    if k not in _cache:
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
        bb = im.getbbox() or (0, 0, 160, 160); im = im.crop(bb)
        sc = size / max(im.size); _cache[k] = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
    return _cache[k]


class Video:
    def __init__(self, n):
        self.n = n; rnd = random.Random(7300 + n)
        a, b = THEMES[n % len(THEMES)]; self.th = (a, b)
        bg = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(bg)
        for y in range(H):
            k = y / H; d.line([(0, y), (W, y)], fill=(int(16 + 10 * k), int(18 + 6 * k), int(36 + 14 * k), 255))
        self.bg = bg
        pool = list(range(len(PAIRS))); rnd.shuffle(pool)
        start = (n * 3) % len(PAIRS)
        HARD = {"😃", "😑", "😄", "😙", "😯", "😸", "🐤", "🌳", "🐋", "😪", "🐺", "🐨"}
        easy = [i for i, p in enumerate(PAIRS) if p[1] not in HARD]; hard = [i for i, p in enumerate(PAIRS) if p[1] in HARD]
        picks = [easy[(n * 2) % len(easy)], easy[(n * 2 + 7) % len(easy)], hard[(n * 5) % len(hard)]]
        self.rounds = []; t = 0.0; self.sfx = []
        for ri, (cols, rows, secs) in enumerate(ROUNDS):
            common, odd = PAIRS[picks[ri]]
            cell = min((W - 100) / cols, (GRID_BOT - GRID_TOP) / rows)
            gx0 = (W - cell * cols) / 2; gy0 = GRID_TOP + ((GRID_BOT - GRID_TOP) - cell * rows) / 2
            oc, orow = rnd.randrange(cols), rnd.randrange(rows)
            sz = int(cell * 0.82)
            grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ec, eo = emoji(common, sz), emoji(odd, sz)
            for r in range(rows):
                for c in range(cols):
                    e = eo if (c, r) == (oc, orow) else ec
                    grid.alpha_composite(e, (int(gx0 + c * cell + (cell - e.width) / 2), int(gy0 + r * cell + (cell - e.height) / 2)))
            R = dict(cols=cols, rows=rows, secs=secs, grid=grid, start=t, t_reveal=t + secs, end=t + secs + REVEAL,
                     cx=gx0 + (oc + 0.5) * cell, cy=gy0 + (orow + 0.5) * cell, cell=cell, odd=odd, common=common, pos=(oc + 1, orow + 1))
            for k in range(int(secs)): self.sfx.append((t + k + 0.02, 900 if secs - k > 1 else 1200, 0.18))
            self.sfx.append((R["t_reveal"], 1500, 0.45))
            self.rounds.append(R); t = R["end"]
        self.dur = t + END
        dim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.dim = dim

    def frame(self, t):
        f = self.bg.copy(); a, b = self.th
        R = next((r for r in self.rounds if t < r["end"]), self.rounds[-1]); ri = self.rounds.index(R)
        last = t >= self.rounds[-1]["end"]
        C.paste(f, C.text_sprite(f"ROUND {ri + 1}", C.F_BLACK, 104, a, 4), W // 2, 250, center=True)
        C.paste(f, C.text_sprite(f"FIND THE ODD ONE  •  {R['cols'] * R['rows']} EMOJIS", C.F_BOLD, 46, (255, 255, 255), 2), W // 2, 355, center=True)
        # board panel
        C.rrect(f, (30, GRID_TOP - 30, W - 30, GRID_BOT + 30), 40, fill=(255, 255, 255, 235))
        f.alpha_composite(R["grid"])
        if t < R["t_reveal"]:
            left = R["t_reveal"] - t; p = left / R["secs"]
            C.rrect(f, (120, 440, W - 120, 470), 15, fill=(255, 255, 255, 50))
            col = b if left > 1.5 else (255, 80, 80)
            C.rrect(f, (120, 440, 120 + int((W - 240) * p), 470), 15, fill=col + (255,))
            C.paste(f, C.text_sprite(str(int(math.ceil(left))), C.F_BLACK, 120, col, 4), W // 2, 1700, center=True, scale=1 + 0.08 * (1 - (left % 1)))
        else:
            k = C.ease_out((t - R["t_reveal"]) / 0.35)
            # dim everything except the answer
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.rectangle([30, GRID_TOP - 30, W - 30, GRID_BOT + 30], fill=(255, 255, 255, int(170 * k)))
            rr = R["cell"] * 0.62
            od.ellipse([R["cx"] - rr, R["cy"] - rr, R["cx"] + rr, R["cy"] + rr], fill=(0, 0, 0, 0))
            f.alpha_composite(ov)
            big = emoji(R["odd"], int(R["cell"] * 0.82 * (1 + 0.5 * k)))
            f.alpha_composite(big, (int(R["cx"] - big.width / 2), int(R["cy"] - big.height / 2)))
            ring = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring); rr2 = R["cell"] * (0.75 + 0.25 * k)
            rd.ellipse([R["cx"] - rr2, R["cy"] - rr2, R["cx"] + rr2, R["cy"] + rr2], outline=(240, 40, 60, 255), width=12)
            f.alpha_composite(ring)
            if not last:
                C.paste(f, C.text_sprite(f"HERE! Row {R['pos'][1]}, column {R['pos'][0]}", C.F_BLACK, 60, (90, 230, 130), 3), W // 2, 1700, center=True, alpha=k)
        if last:
            k = C.ease_out((t - self.rounds[-1]["end"]) / 0.35)
            C.rrect(f, (90, 1620, W - 90, 1800), 40, fill=(255, 255, 255, int(240 * k)))
            C.paste(f, C.text_sprite("How many did you find?", C.F_BLACK, 62, (20, 20, 30)), W // 2, 1675, alpha=k, center=True)
            C.paste(f, C.text_sprite("Comment 1/3, 2/3 or 3/3!", C.F_BOLD, 54, (200, 40, 60)), W // 2, 1755, alpha=k, center=True)
        C.paste(f, C.text_sprite("Spot It Fast", C.F_BOLD, 34, (210, 210, 225)), W // 2, H - 80, alpha=0.7, center=True)
        return f


def make(ep, out, preview=None):
    v = Video(ep["n"])
    if out != "/tmp/_meta_only":
        C.render(v.frame, v.dur, out, ["playful", "tension", "playful"][ep["n"] % 3], ep["n"], preview, sfx=None if preview else v.sfx)
    T = ["Can You Spot The Odd One In 5 Seconds? 👀", "Find The Different Emoji – 3 Rounds 🔍", "How Fast Can You Find It? Round 3 Is Tiny 🔍",
         "One Emoji Is Different – Can You Find It? 👀", "117 Emojis, 1 Is Different – Find It! 🔍", "Spot The Odd One Out Before Time Runs Out ⏱️",
         "Find The Odd Emoji – Can You Get 3/3? 👀", "Eye Test: Which Emoji Is Different? 🔍", "Can You Find It In 4 Seconds? Odd One Out 👀",
         "3 Rounds, 3 Odd Emojis – How Many Can You Find? 🔍", "Only Sharp Eyes Find All 3 – Odd One Out 👀", "Round 1 Easy, Round 3 Hard – Find The Odd Emoji ⏱️",
         "Which Emoji Doesn't Belong? 3 Rounds 🔍", "Find The 1 Different Emoji Fast ⏱️", "Odd One Out: Can You Beat The Timer? ⏱️",
         "Spot The Different Emoji – Score Yourself /3 👀", "Hidden In Plain Sight: Find The Odd Emoji 🔍", "Can Your Eyes Find It First? Odd One Out 👀",
         "Emoji Eye Test – 3 Rounds, Getting Harder 🔍", "Find It Before The Timer Hits Zero ⏱️", "1 Emoji Is Not Like The Others 👀",
         "Quick Eyes Test: Find The Odd Emoji 🔍", "Spot It Fast: 3 Grids, 3 Odd Emojis ⏱️", "Look Closely – Which Emoji Is Different? 👀",
         "Where Is It? One Emoji Breaks The Pattern 🔍", "Scan The Grid: Find The Stranger 👀", "Did You Find All 3 In Time? ⏱️", "The Third Grid Is The Hard One 🔍",
         "Almost The Same… Find The Difference 👀", "Who Finds It First – You Or Your Friend? ⏱️", "Can You See It Without Pausing? 👀", "One Of These Emojis Is An Impostor 🔍",
         "Your Eyes Will Skip Right Over It 👀", "Find The Odd Emoji, No Pausing ⏱️", "3 Grids To Solve – Where Do You Get Stuck? 🔍", "Top Left? Bottom Right? Find It Fast 👀",
         "Small Difference, Big Grid 🔍", "Is It Easier Than It Looks? Odd One Out 👀", "Race The Timer: 3 Emoji Grids ⏱️", "Which One Is Wrong? Emoji Puzzle 🔍",
         "Find The Odd One In The Crowd 👀", "The Answer Is Right In Front Of You 🔍", "Beat Round 3 If You Can ⏱️", "Puzzle Break: Find 3 Odd Emojis 🔍",
         "Too Easy? Wait For The Last Grid 👀", "Spot The Outsider In Every Grid 🔍",
         "One Tile Is Lying To You 🔍", "Scan Left To Right Or Just Stare? 👀", "Grid 3 Takes Longer Than You Think ⏱️", "Your First Look Is Probably Wrong 👀", "Same, Same, Same… Different 🔍", "Which Row Is It In? Find The Odd One 🔍", "Tap The Odd Emoji Before The Timer ⏱️", "How Many Seconds Did Grid 3 Take You? ⏱️", "Corner, Edge Or Middle? Find It 👀", "Everyone Finds Round 1. Round 3? 🔍", "Two Look Alike – One Grid, One Stranger 👀", "Zoom With Your Eyes: Odd One Out 🔍"]
    title = T[(ep["n"] + ep.get("tshift", 0)) % len(T)] + " #shorts"
    desc = ("One emoji in the grid is different. Can you find it before the timer runs out? 3 rounds, each one bigger. Comment your score (1/3, 2/3 or 3/3)! 👇\n\nDaily puzzle: quickadoo.com (link on our channel)\n\n"
            "Emoji: Noto Color Emoji (SIL Open Font License).\n\n#shorts #oddoneout #findthedifference #eyetest #puzzle")
    return {"title": title[:100], "description": desc, "tags": ["odd one out", "find the emoji", "eye test", "find the difference", "puzzle", "brain game"], "kids": "no"}
