"""Render BrainWeather '1% Series' Shorts (1080x1920, 30 fps).

Usage: python3 render.py episodes.json OUTDIR [--frames N ...]  (--frames: only save PNG previews at given seconds)
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = 24.0
REV0, REV_DT = 0.15, 3.3     # test: each statement gets 3.3 s with a timer  # 20.12. Nutzer: Hook sofort, kein Vorspiel
T_RES = REV0 + 5 * REV_DT    # result scale
T_LOOP = DUR - 0.6
F = "/usr/share/fonts/opentype/inter/"
G = "/usr/share/fonts/truetype/google-fonts/"
F_TITLE = F + "InterDisplay-Black.otf"
F_LABEL = F + "Inter-SemiBold.otf"
F_NUM = F + "InterDisplay-Black.otf"
F_FACT = G + "Poppins-Bold.ttf"
F_HANDLE = G + "Poppins-Medium.ttf"

BLUE = (11, 125, 255)
LIGHT = (133, 185, 248)
WHITE = (248, 248, 248)
GREY = (95, 115, 155)

LABEL_Y = 150
TITLE_TOP, TITLE_BOT = 230, 600
LINE_Y = 640
BOX_X, BOX_W, BOX_H, BOX_GAP, BOX_TOP = 70, 940, 160, 22, 690
FOOT_Y = 1670


def font(path, size):
    return ImageFont.truetype(path, size)


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def clamp(x):
    return min(max(x, 0.0), 1.0)


# ---------- sprites ----------
def text_sprite(text, path, size, color, tracking=0):
    f = font(path, size)
    if tracking:
        widths = [f.getlength(c) for c in text]
        w = int(sum(widths) + tracking * (len(text) - 1)) + 4
    else:
        w = int(f.getlength(text)) + 4
    asc, desc = f.getmetrics()
    img = Image.new("RGBA", (w, asc + desc + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if tracking:
        x = 0
        for c, cw in zip(text, widths):
            d.text((x, 0), c, font=f, fill=color)
            x += cw + tracking
    else:
        d.text((0, 0), text, font=f, fill=color)
    return img.crop(img.getbbox()) if img.getbbox() else img


def fit_lines(text, path, max_w, max_h, start, minimum, max_lines):
    words = text.split()
    for size in range(start, minimum - 1, -2):
        f = font(path, size)
        lines, cur = [], ""
        for w_ in words:
            trial = (cur + " " + w_).strip()
            if f.getlength(trial) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w_
        lines.append(cur)
        if len(lines) <= max_lines and all(f.getlength(l) <= max_w for l in lines):
            lh = int(size * 1.0)
            if lh * len(lines) <= max_h:
                return size, lines
    return minimum, lines


def title_sprite(title):
    size, lines = fit_lines(title.upper(), F_TITLE, 960, TITLE_BOT - TITLE_TOP, 150, 96, 2)
    if len(lines) > 2:
        size, lines = fit_lines(title.upper(), F_TITLE, 960, TITLE_BOT - TITLE_TOP, 150, 70, 3)
    f = font(F_TITLE, size)
    lh = int(size * 1.02)
    img = Image.new("RGBA", (W, lh * len(lines) + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        lw = f.getlength(l)
        d.text(((W - lw) / 2, i * lh), l, font=f, fill=WHITE)
    img = img.crop(img.getbbox())
    # soft shadow
    shadow = Image.new("RGBA", (img.width + 40, img.height + 40), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 200), (20, 26), img)
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    shadow.alpha_composite(img, (20, 20))
    return shadow


def fact_size(text):
    return fit_lines(text, F_FACT, 700, 120, 60, 40, 1)[0]


def fact_sprite(text, color, size):
    return text_sprite(text, F_FACT, size, color)


def box_sprite(highlight):
    pad = 30
    img = Image.new("RGBA", (BOX_W + 2 * pad, BOX_H + 2 * pad), (0, 0, 0, 0))
    if highlight:
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).rounded_rectangle((pad, pad, pad + BOX_W, pad + BOX_H), 30, outline=(40, 140, 255, 255), width=10)
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(img)
    fill = (16, 34, 70, 230) if highlight else (10, 18, 38, 215)
    outline = (80, 165, 255, 255) if highlight else (38, 70, 130, 255)
    d.rounded_rectangle((pad, pad, pad + BOX_W, pad + BOX_H), 30, fill=fill, outline=outline, width=4 if highlight else 3)
    return img, pad


def glow_line():
    img = Image.new("RGBA", (W, 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for x in range(60, W - 60):
        a = math.sin(math.pi * (x - 60) / (W - 120)) ** 1.5
        d.line((x, 30, x, 31), fill=(60, 150, 255, int(255 * a)))
    blur = img.filter(ImageFilter.GaussianBlur(8))
    blur.alpha_composite(img)
    blur.alpha_composite(img)
    return blur


def background(seed=7):
    rng = np.random.default_rng(seed)
    bw, bh = W + 90, H + 120
    y = np.linspace(0, 1, bh)[:, None]
    base = np.zeros((bh, bw, 3))
    top, mid, bot = np.array([4, 6, 14]), np.array([9, 20, 44]), np.array([3, 5, 12])
    t1 = np.clip(y / 0.45, 0, 1)
    t2 = np.clip((y - 0.45) / 0.55, 0, 1)
    col = (top * (1 - t1) + mid * t1) * (y <= 0.45) + (mid * (1 - t2) + bot * t2) * (y > 0.45)
    base += col[:, None, :]
    # clouds
    clouds = np.zeros((bh, bw))
    for scale, amp in ((24, 1.0), (60, 0.5), (140, 0.25)):
        n = rng.random((bh // scale + 2, bw // scale + 2))
        im = Image.fromarray((n * 255).astype(np.uint8)).resize((bw, bh), Image.BICUBIC)
        clouds += amp * (np.asarray(im) / 255.0)
    clouds = (clouds / 1.75) ** 2.2
    clouds = np.asarray(Image.fromarray((clouds * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))) / 255.0
    base += clouds[..., None] * np.array([18, 40, 90])
    # glow near top and soft vignette
    yy, xx = np.mgrid[0:bh, 0:bw]
    g = np.exp(-(((xx - bw * 0.72) / 420) ** 2 + ((yy - 760) / 380) ** 2))
    base += g[..., None] * np.array([10, 45, 110])
    v = np.clip(1 - 0.55 * (((xx - bw / 2) / (bw * 0.75)) ** 2 + ((yy - bh / 2) / (bh * 0.7)) ** 2), 0.35, 1)
    base *= v[..., None]
    return Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert("RGBA")


class Episode:
    def __init__(self, ep, bg):
        self.ep = ep
        self.bg = bg
        n = ep["n"]
        ch = ep.get("challenge")
        self.label = text_sprite(f"7-DAY CHALLENGE  •  #{n}" if ch else f"SELF TEST  •  #{n}", F_LABEL, 42, LIGHT, tracking=3)
        self.title = title_sprite(ep["title"])
        self.line = glow_line()
        self.box, self.pad = box_sprite(False)
        self.box_hi, _ = box_sprite(True)
        self.nums = [text_sprite(f"{5 - i}.", F_NUM, 118, BLUE) for i in range(5)]
        fs = min(fact_size(t) for t in ep["facts"])
        self.facts = [fact_sprite(t, WHITE, fs) for t in ep["facts"]]
        self.hidden = text_sprite("? ? ?", F_FACT, 54, GREY)
        self.handle = text_sprite("@BrainWeather", F_HANDLE, 44, LIGHT)
        nxt = n + 1
        self.cta = [text_sprite("FOLLOW", F_TITLE, 210, WHITE),
                    text_sprite(f"FOR #{nxt}", F_TITLE, 210, BLUE),
                    text_sprite("TOMORROW", F_TITLE, 150, WHITE)]
        self.cta_sub = text_sprite("Daily Self Test  •  @BrainWeather", F_HANDLE, 48, LIGHT)
        neg = any(w in ep["title"].lower() for w in ("never", "don't", "stop", "avoid", "keep you average"))
        self.prompt = text_sprite("+1 point if you DON'T do this" if neg else "+1 point if this fits you", F_FACT, 50, LIGHT)
        if ch:
            self.prompt = text_sprite("Could you do this for 7 days?", F_FACT, 50, LIGHT)
            self.res = [text_sprite("ARE YOU IN?", F_TITLE, 150, WHITE),
                        text_sprite("7 DAYS  •  5 RULES", F_TITLE, 96, BLUE),
                        text_sprite("Start today, not Monday", F_FACT, 64, WHITE),
                        text_sprite("Small steps count", F_FACT, 64, (170, 185, 215)),
                        text_sprite('Comment "Day 1"', F_FACT, 60, LIGHT),
                        text_sprite("Save it for day 7", F_HANDLE, 48, GREY)]
            return
        self.res = [text_sprite("YOUR SCORE?", F_TITLE, 150, WHITE),
                    text_sprite("5/5  =  ON FIRE", F_TITLE, 96, BLUE),
                    text_sprite("3–4  =  STRONG", F_FACT, 64, WHITE),
                    text_sprite("0–2  =  JUST STARTING", F_FACT, 64, (170, 185, 215)),
                    text_sprite("Comment your score 👇".replace(" 👇", ""), F_FACT, 60, LIGHT),
                    text_sprite("Try again ↻".replace(" ↻", "") , F_HANDLE, 48, GREY)]

    # -- helpers
    @staticmethod
    def paste(frame, spr, x, y, alpha=1.0, scale=1.0, center=False):
        if alpha <= 0:
            return
        if scale != 1.0:
            spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BICUBIC)
        if alpha < 1.0:
            spr = spr.copy()
            a = spr.getchannel("A").point(lambda p: int(p * alpha))
            spr.putalpha(a)
        if center:
            x, y = x - spr.width / 2, y - spr.height / 2
        frame.alpha_composite(spr, (int(round(x)), int(round(y))))

    def bg_frame(self, t, moving):
        if moving:
            ox = 45 + 30 * math.sin(t * 0.5)
            oy = 20 + 80 * (t / DUR)
        else:
            ox, oy = 45, 60
        return self.bg.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))

    def list_frame(self, t, shown, animated):
        fr = self.bg_frame(t, animated)
        # label + title + line
        if animated:
            la = clamp(0.5 + t / 0.3)
            ta, ts = 1.0, 1.0 + 0.14 * (1 - ease_out(t / 0.35))
            lw = ease_out(0.3 + t / 0.4)
        else:
            la, ta, ts, lw = 1, 1, 1.0, 1
        self.paste(fr, self.label, W / 2, LABEL_Y, la, center=True)
        self.paste(fr, self.title, W / 2, (TITLE_TOP + TITLE_BOT) / 2, ta, ts, center=True)
        if lw > 0:
            cw = int(W * lw)
            line = self.line.crop(((W - cw) // 2, 0, (W + cw) // 2, 60))
            self.paste(fr, line, (W - cw) / 2, LINE_Y - 30)
        # boxes
        for i in range(5):
            y = BOX_TOP + i * (BOX_H + BOX_GAP)
            if animated:
                p = ease_out((t + 0.12 - i * 0.06) / 0.35)
                dy, ba = 80 * (1 - p), p
            else:
                dy, ba = 0, 1
            if ba <= 0:
                continue
            rv = shown[i]  # reveal time (animated) or bool (static)
            flash = 0.0
            if animated and rv is not None and t >= rv:
                flash = clamp(1 - (t - rv) / 0.7)
            self.paste(fr, self.box, BOX_X - self.pad, y - self.pad + dy, ba)
            if flash > 0:
                self.paste(fr, self.box_hi, BOX_X - self.pad, y - self.pad + dy, ba * flash)
            cy = y + BOX_H / 2 + dy
            # number
            ns = 1.0
            if animated and rv is not None and t >= rv:
                ns = 1.0 + 0.35 * (1 - ease_out((t - rv) / 0.3))
            self.paste(fr, self.nums[i], 160, cy, ba, ns, center=True)
            # text
            if animated:
                if rv is not None and t >= rv:
                    p2 = ease_out((t - rv) / 0.3)
                    self.paste(fr, self.hidden, 250, cy - self.hidden.height / 2, ba * clamp(1 - (t - rv) / 0.1))
                    self.paste(fr, self.facts[i], 250 + 90 * (1 - p2), cy - self.facts[i].height / 2, ba * p2)
                else:
                    self.paste(fr, self.hidden, 250, cy - self.hidden.height / 2, ba)
            else:
                spr = self.facts[i] if rv else self.hidden
                self.paste(fr, spr, 250, cy - spr.height / 2, ba)
        self.paste(fr, self.handle, W / 2, FOOT_Y, 1, center=True)
        return fr

    def cta_frame(self, t, local, animated):
        fr = self.bg_frame(t, animated)
        s = 1.0 + (0.045 * math.sin(local * 2 * math.pi * 1.1) if animated else 0)
        pop = ease_out(local / 0.35) if animated else 1
        ys = [700, 920, 1110]
        for spr, y in zip(self.cta, ys):
            self.paste(fr, spr, W / 2, y, pop, s * (0.85 + 0.15 * pop), center=True)
        self.paste(fr, self.cta_sub, W / 2, 1290, pop, center=True)
        return fr

    def test_frame(self, t):
        reveals = [REV0 + i * REV_DT for i in range(5)]
        if t < T_RES:
            fr = self.list_frame(t, reveals, True)
            i = int((t - REV0) / REV_DT) if t >= REV0 else -1
            if 0 <= i < 5:
                lt = t - reveals[i]; y = BOX_TOP + i * (BOX_H + BOX_GAP) + BOX_H - 14
                d = ImageDraw.Draw(fr)
                frac = clamp(lt / REV_DT)
                d.rounded_rectangle((BOX_X + 30, y, BOX_X + 30 + (BOX_W - 60) * (1 - frac), y + 8), 4, fill=(80, 165, 255))
                self.paste(fr, self.prompt, W / 2, FOOT_Y + 75, clamp(lt / 0.3), center=True)
            return fr
        fr = self.bg_frame(t, True); lt = t - T_RES
        ys = [520, 760, 900, 1010, 1200, 1300]
        for k, (spr, y) in enumerate(zip(self.res, ys)):
            p = ease_out((lt - 0.25 * k) / 0.35)
            self.paste(fr, spr, W / 2, y, p, 0.9 + 0.1 * p, center=True)
        self.paste(fr, self.handle, W / 2, FOOT_Y, 1, center=True)
        if t >= T_LOOP:  # seamless loop back to the first frame
            return Image.blend(fr, self.list_frame(0.0, reveals, True), clamp((t - T_LOOP) / 0.6))
        return fr

    def frame(self, t):
        animated = self.ep["style"] == "animated"
        if self.ep.get("test", True):
            return self.test_frame(t)
        if animated:
            reveals = [0.15 + i * 1.5 for i in range(5)]
            if t < 9.4:
                return self.list_frame(t, reveals, True)
            cta = self.cta_frame(t, t - 9.4, True)
            if t < 9.7:
                base = self.list_frame(t, reveals, True)
                return Image.blend(base, cta, (t - 9.4) / 0.3)
            return cta
        else:
            if t < 4.0:
                shown = [True, True, False, False, False]
            elif t < 8.0:
                shown = [True, True, True, True, False]
            elif t < 10.0:
                shown = [True] * 5
            else:
                return self.cta_frame(t, t - 10.0, False)
            return self.list_frame(t, shown, False)



import common
_BG = None
def make(ep, out, preview=None):
    global _BG
    if _BG is None: _BG = background()
    global DUR, REV_DT, T_RES, T_LOOP
    ch = "challenge" in ep["title"].lower() or "7 days" in ep["title"].lower()
    # v4 (13.12., Fable): 7-day challenge format, shorter (16 s) – old 1% test stays 24 s
    DUR, REV_DT = (16.0, 2.6) if ch else (19.4, 3.3)  # 20.12. Nutzer: harter Schnitt max ~1.3 s nach dem Ergebnis (Retention-Analyse)
    T_RES = REV0 + 5 * REV_DT; T_LOOP = DUR - 0.6
    ep = dict(ep, style="animated", challenge=ch)
    e = Episode(ep, _BG)
    common.render(e.frame, DUR, out, "dark", ep["n"], preview)
    tags = ["self improvement", "discipline", "mindset", "habits", "confidence", "self test"]
    desc = ("Quick self test: give yourself 1 point for every statement that fits you. Just for fun – what's your score out of 5? Comment it 👇\n\n"
            "#shorts #selftest #selfimprovement #discipline #mindset #habits #brainweather")
    em = ep.get('emoji', '🔥'); tt = ep['title'].rstrip('.').rstrip('…')
    if tt.endswith(' If'): tt += '…'
    if ch:
        desc = (f"{tt}. 5 simple rules, 7 days. {ep.get('question', 'Comment "Day 1" if you are in 👇')}\n\n"
                "#shorts #7daychallenge #selfimprovement #habits #discipline #brainweather")
        tags = ["7 day challenge", "self improvement", "habits", "discipline", "mindset", "challenge"]
        T = [f"{tt} {em}", f"{tt} {em}", f"{tt} {em}"]
    else:
        T = [f"{tt} – What's Your Score? {em}", f"{tt} – Score Yourself /5 {em}", f"{tt} – Score Yourself /5 {em}"]
    return {"title": (T[(ep["n"] + ep.get("tshift", 0)) % 3] + " #shorts")[:100], "description": desc, "tags": tags, "kids": "no"}
