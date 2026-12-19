"""Shared helpers: frame writer (ffmpeg), procedural royalty-free music, text sprites."""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FI = "/usr/share/fonts/opentype/inter/"
FG = "/usr/share/fonts/truetype/google-fonts/"
F_BLACK = FI + "InterDisplay-Black.otf"
F_SEMI = FI + "Inter-SemiBold.otf"
F_BOLD = FG + "Poppins-Bold.ttf"
F_MED = FG + "Poppins-Medium.ttf"

_fc = {}
def font(path, size):
    k = (path, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_io(x):
    x = clamp(x); return x * x * (3 - 2 * x)

def text_sprite(text, path, size, color, stroke=0, stroke_fill=(0, 0, 0)):
    f = font(path, size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    img = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((4 - l, 4 - t), text, font=f, fill=color, stroke_width=stroke, stroke_fill=stroke_fill)
    return img

def fit_size(text, path, max_w, start, minimum):
    for s in range(int(start), int(minimum) - 1, -2):
        if font(path, s).getlength(text) <= max_w:
            return s
    return minimum

def wrap(text, path, size, max_w):
    f = font(path, size); lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) <= max_w: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def block_sprite(text, path, max_w, start, minimum, color, max_lines=2, stroke=0, align="center", lh=1.05):
    for s in range(int(start), int(minimum) - 1, -2):
        lines = wrap(text, path, s, max_w)
        if len(lines) <= max_lines and max(font(path, s).getlength(l) for l in lines) <= max_w: break  # 19.12.: auch lange Einzelwörter müssen passen
    f = font(path, s); h = int(s * lh)
    img = Image.new("RGBA", (max_w + 20, h * len(lines) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        w = f.getlength(ln); x = (max_w - w) / 2 + 10 if align == "center" else 10
        d.text((x, 10 + i * h), ln, font=f, fill=color, stroke_width=stroke, stroke_fill=(0, 0, 0))
    bb = img.getbbox()
    return img.crop(bb) if bb else img

def shadowed(spr, r=10, off=(0, 6), alpha=170):
    pad = r * 3
    out = Image.new("RGBA", (spr.width + 2 * pad, spr.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, alpha), (pad + off[0], pad + off[1]), spr)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(r)))
    out.alpha_composite(spr, (pad, pad))
    return out

def paste(frame, spr, x, y, alpha=1.0, scale=1.0, center=True):
    if alpha <= 0.003 or spr is None: return
    if abs(scale - 1.0) > 1e-3:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda p: int(p * alpha)))
    if center: x, y = x - spr.width / 2, y - spr.height / 2
    frame.alpha_composite(spr, (int(round(x)), int(round(y))))

def fmt_num(v):
    a = abs(v)
    if a >= 1e12: s = f"{v/1e12:.1f}T"
    elif a >= 1e9: s = f"{v/1e9:.1f}B"
    elif a >= 1e6: s = f"{v/1e6:.1f}M"
    elif a >= 1e4: s = f"{v/1e3:.0f}K"
    else: s = f"{v:,.0f}"
    return s.replace(".0T", "T").replace(".0B", "B").replace(".0M", "M")

# ---------------- music ----------------
NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
MOODS = {
    # root, scale degrees for chords (semitones), bpm, brightness
    "dark":    ("A", [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -2, 2]], 84, 0.55),
    "nature":  ("D", [[0, 4, 7], [-3, 0, 4], [5, 9, 12], [-5, -1, 2]], 76, 0.8),
    "tension": ("E", [[0, 3, 7], [1, 5, 8], [-2, 2, 5], [0, 3, 7]], 96, 0.6),
    "epic":    ("C", [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -1, 2]], 90, 0.7),
    "playful": ("G", [[0, 4, 7], [5, 9, 12], [-3, 0, 4], [7, 11, 14]], 112, 0.9),
}

def music(path, duration, mood="dark", seed=0, sr=44100):
    """Procedural ambient/pulse track. Fully self-generated -> no licensing issues."""
    rng = np.random.default_rng(seed)
    root, chords, bpm, bright = MOODS[mood]
    base = 220.0 * 2 ** ((NOTE[root] - 9) / 12)  # around A3
    n = int(duration * sr); t = np.arange(n) / sr
    out = np.zeros((n, 2))
    beat = 60.0 / bpm; bar = beat * 4
    order = list(range(len(chords)))
    if seed % 2: order = order[1:] + order[:1]
    def tone(f, dur, kind="pad"):
        m = int(dur * sr); tt = np.arange(m) / sr
        if kind == "pad":
            w = sum(np.sin(2 * np.pi * f * k * tt + rng.random() * 6) / k ** (2.2 - bright) for k in range(1, 6))
            w += 0.5 * np.sin(2 * np.pi * f * 1.003 * tt)
            env = np.minimum(1, tt / 0.9) * np.minimum(1, (dur - tt) / 0.9)
        else:  # pluck
            w = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)
            env = np.exp(-tt * 6) * np.minimum(1, tt / 0.005)
        return w * env
    pos, ci = 0.0, 0
    while pos < duration:
        ch = chords[order[ci % len(order)]]
        d = min(bar * 2, duration - pos)
        s = int(pos * sr)
        for j, semi in enumerate(ch):
            f = base * 2 ** (semi / 12)
            w = tone(f, d + 0.8) * 0.09
            m = min(len(w), n - s)
            pan = 0.35 + 0.3 * j / 2
            out[s:s + m, 0] += w[:m] * (1 - pan); out[s:s + m, 1] += w[:m] * pan
        # bass
        wb = tone(base / 2 * 2 ** (ch[0] / 12), d + 0.5) * 0.12
        m = min(len(wb), n - s); out[s:s + m] += wb[:m, None]
        # arpeggio plucks
        steps = int(d / (beat / 2))
        for k in range(steps):
            st = s + int(k * beat / 2 * sr)
            if st >= n: break
            semi = ch[k % 3] + 12 * (1 if k % 4 >= 2 else 0)
            w = tone(base * 2 ** (semi / 12) * 2, 0.6, "pluck") * (0.05 + 0.02 * (k % 2 == 0))
            m = min(len(w), n - st)
            out[st:st + m, k % 2] += w[:m]
        pos += d; ci += 1
    # soft kick on beats (subtle drive)
    kick_t = np.arange(int(0.25 * sr)) / sr
    kick = np.sin(2 * np.pi * (60 + 80 * np.exp(-kick_t * 30)) * kick_t) * np.exp(-kick_t * 14) * 0.22
    b = 0.0
    while b < duration:
        st = int(b * sr); m = min(len(kick), n - st)
        if m > 0 and b > bar: out[st:st + m] += kick[:m, None]
        b += beat
    # simple reverb-ish echo
    for dl, g in ((0.19, 0.25), (0.37, 0.15)):
        k = int(dl * sr); out[k:] += out[:-k] * g
    fade = np.minimum(1, t / 1.0) * np.minimum(1, (duration - t) / 1.5)
    out *= fade[:, None]
    out /= max(1e-6, np.abs(out).max()) / 0.6
    data = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(data.tobytes())
    return path

class Writer:
    """Pipe RGB frames to ffmpeg with an audio track; atomic rename on success."""
    def __init__(self, out, duration, mood, seed, sfx=None):
        self.out, self.tmp = out, out + ".tmp.mp4"
        self.wav = out + ".wav"
        music(self.wav, duration + 0.5, mood, seed)
        if sfx: add_sfx(self.wav, sfx)
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", self.wav, "-shortest",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", self.tmp], stdin=subprocess.PIPE)
    def write(self, img):
        self.p.stdin.write(img.convert("RGB").tobytes())
    def close(self):
        self.p.stdin.close(); ok = self.p.wait() == 0
        os.remove(self.wav)
        if ok: os.replace(self.tmp, self.out)
        return ok

def add_sfx(path, events, sr=44100):
    """Mix short tones into a wav. events: list of (time_s, freq_hz, volume 0..1)."""
    with wave.open(path, "rb") as wf:
        data = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).reshape(-1, 2).astype(np.float64) / 32767
    data *= 0.6
    tt = np.arange(int(0.35 * sr)) / sr
    for t0, f, v in events:
        st = int(t0 * sr)
        if st >= len(data): continue
        w = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt * 11) * np.minimum(1, tt / 0.003) * v * 0.5
        m = min(len(w), len(data) - st); data[st:st + m] += w[:m, None]
    data /= max(1.0, np.abs(data).max() / 0.95)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((data * 32767).astype(np.int16).tobytes())

def render(frame_fn, duration, out, mood, seed, preview_times=None, sfx=None):
    """frame_fn(t)->RGBA image. If preview_times given, save PNGs instead of a video."""
    if preview_times is not None:
        paths = []
        for t in preview_times:
            p = f"{out}_{t:05.1f}.png"; frame_fn(t).convert("RGB").save(p); paths.append(p)
        return paths
    w = Writer(out, duration, mood, seed, sfx)
    for k in range(int(duration * FPS)):
        w.write(frame_fn(k / FPS))
    return w.close()

def rrect(frame, box, radius, fill=None, outline=None, width=0):
    """Alpha-correct rounded rectangle (ImageDraw on RGBA would overwrite alpha)."""
    x0, y0, x1, y1 = [int(v) for v in box]; pad = width + 2
    lay = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([pad, pad, pad + x1 - x0, pad + y1 - y0], radius, fill=fill, outline=outline, width=width)
    frame.alpha_composite(lay, (x0 - pad, y0 - pad))
