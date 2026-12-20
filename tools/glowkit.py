"""Gemeinsame Helfer fuer den neuen Stil (marble_glow, country_glow): Physik-Bibliothek, Text, Leuchten, Klang, Export."""
import ctypes, math, os, subprocess, sys, tempfile, wave
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
W, H, FPS = 1080, 1920, 30
D = ctypes.c_double; PD = ctypes.POINTER(D)
ptr = lambda a: a.ctypes.data_as(PD)
def arr(x): return np.ascontiguousarray(np.array(x, np.float64))

_libs = {}
def lib():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sim2d.c"); so = os.path.join(tempfile.gettempdir(), f"sim2d_{int(os.path.getmtime(src))}.so")
    if not os.path.exists(so): tmp = f"{so}.{os.getpid()}"; subprocess.run(["gcc", "-O2", "-ffp-contract=off", "-shared", "-fPIC", "-o", tmp, src, "-lm"], check=True); os.replace(tmp, so)
    if so not in _libs: _libs[so] = ctypes.CDLL(so)
    return _libs[so]

def _draw():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "draw.c"); so = os.path.join(tempfile.gettempdir(), f"draw_{int(os.path.getmtime(src))}.so")
    if not os.path.exists(so): tmp = f"{so}.{os.getpid()}"; subprocess.run(["gcc", "-O3", "-march=native", "-ffp-contract=off", "-shared", "-fPIC", "-o", tmp, src], check=True); os.replace(tmp, so)
    L = ctypes.CDLL(so); V, Z, I = ctypes.c_void_p, ctypes.c_long, ctypes.c_int; L.blit_rgba.argtypes = [V, Z, V, Z, I, I, ctypes.c_float]; L.darken.argtypes = [V, Z, V, I, I]; F = ctypes.c_float
    L.box_rgb.argtypes = [V, Z, V, I, I, F, F, F, F]; L.argmax_k.argtypes = [V, I, Z, V]; L.karte.argtypes = [V, Z, I, I, V, V, V, V, V, V] + [F] * 6; L.voronoi.argtypes = [V, Z, I, V, I, V]; return L
_L = _draw()

REIHE = None
def merke(ep):
    """20.12.2026 (Nutzer: fast gleiche Folgen hintereinander): Platz in der Sendereihenfolge aus Datum + Slot, damit aufeinanderfolgende Shorts nie dieselbe Farbwelt haben"""
    global REIHE
    import datetime as dt
    REIHE = None if len(ep.get("date", "")) < 10 else dt.date.fromisoformat(ep["date"][:10]).toordinal() * 4 + (3 if ep.get("slot4") else 0 if ep.get("slot3") else 1 if ep.get("slot2") else 2)
def farbe(n, m):
    """Farbwelt 0..m-1: nach Sendereihenfolge, sonst nach Nummer"""
    return n % m if REIHE is None else REIHE * 3 % m

def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def ints(c): return tuple(int(max(0, min(255, v))) for v in c)

_txt, _fit = {}, {}
def text(s, size, col, st=0, maxw=1000):
    k = (s, maxw, size)
    if k not in _fit: _fit[k] = C.fit_size(s, C.F_BLACK, maxw, size, min(30, int(size * .6)))
    size = _fit[k]; key = (s, size, col, st)
    if key not in _txt: _txt[key] = np.asarray(C.text_sprite(s, C.F_BLACK, size, col, st))
    return _txt[key]

def blit(f, sp, cx, cy, a=1.0, sc=1.0):
    """RGBA-Bild mittig einsetzen (beschnitten)."""
    if a <= .004: return
    if abs(sc - 1) > .004: sp = cv2.resize(sp, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
    h, w = sp.shape[:2]; x, y = int(round(cx - w / 2)), int(round(cy - h / 2)); x0, y0 = max(0, x), max(0, y)
    if x + w <= 0 or y + h <= 0 or x >= f.shape[1] or y >= f.shape[0]: return
    sp = sp[y0 - y:f.shape[0] - y, x0 - x:f.shape[1] - x]
    if not sp.size or sp.shape[0] < 1: return
    R = f[y0:y0 + sp.shape[0], x0:x0 + sp.shape[1]]; _L.blit_rgba(R.ctypes.data, R.strides[0], sp.ctypes.data, sp.strides[0], R.shape[0], R.shape[1], a / 255)

def put(f, s, size, col, cy, st=6, a=1.0, sc=1.0, cx=W / 2, maxw=1000): blit(f, text(s, size, col, st, maxw), cx, cy, a, sc)

_pan = {}
def panel(f, x0, y0, x1, y1, r=34, k=.45):
    R = f[y0:y1, x0:x1]; key = (R.shape[0], R.shape[1], x1 - x0, y1 - y0, r, round(k, 3))
    if key not in _pan:
        m = np.zeros(R.shape[:2], np.uint8); cv2.rectangle(m, (r, 0), (x1 - x0 - r, y1 - y0), 255, -1); cv2.rectangle(m, (0, r), (x1 - x0, y1 - y0 - r), 255, -1)
        for p in ((r, r), (x1 - x0 - r - 1, r), (r, y1 - y0 - r - 1), (x1 - x0 - r - 1, y1 - y0 - r - 1)): cv2.circle(m, p, r, 255, -1, cv2.LINE_AA)
        if len(_pan) > 150: _pan.clear()
        _pan[key] = np.ascontiguousarray(1 - m.astype(np.float32) / 255 * (1 - k)).astype(np.float32)
    _L.darken(R.ctypes.data, R.strides[0], _pan[key].ctypes.data, R.shape[0], R.shape[1])

_lut = {}
def tint(R, a, col, b):
    """wie addWeighted(R, a, einfarbige Flaeche, b): ueber eine Tabelle, gleiches Ergebnis"""
    key = (a, tuple(int(c) for c in col), b)
    if key not in _lut:
        if len(_lut) > 2000: _lut.clear()
        g = np.repeat(np.arange(256, dtype=np.uint8)[None, :, None], 3, 2); _lut[key] = cv2.addWeighted(g, a, np.full_like(g, col), b, 0)
    cv2.LUT(R, _lut[key], dst=R)

def sphere(tex, S, yaw=0.0):
    """Textur (S x S, RGB) als beleuchtete Kugel, RGBA."""
    yy, xx = (np.mgrid[0:S, 0:S].astype(np.float32) + .5) / S * 2 - 1; rr = xx * xx + yy * yy; z = np.sqrt(np.clip(1 - rr, 0, 1))
    k = np.arcsin(np.clip(np.sqrt(rr), 0, 1)) / np.maximum(np.sqrt(rr), 1e-4) / (math.pi / 2) ; mx, my = ((xx * k * 1.0 + 1) / 2 * S).astype(np.float32), ((yy * k * 1.0 + 1) / 2 * S).astype(np.float32)
    t = cv2.remap(tex, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    l = np.clip(-.42 * xx - .58 * yy + .70 * z, 0, 1); sh = (.42 + .72 * l)[..., None]; rim = np.clip((rr - .72) / .28, 0, 1)[..., None] ** 2; o = t * sh * (1 - .42 * rim)
    bounce = np.clip(.5 * xx + .7 * yy - .25, 0, 1)[..., None] * rim; o += 120 * bounce
    s1 = np.exp(-(((xx + .36) / .26) ** 2 + ((yy + .46) / .17) ** 2) * 1.6)[..., None]; o = o * (1 - .85 * s1) + 255 * .85 * s1
    al = np.clip((1 - np.sqrt(rr)) * S / 2 + .5, 0, 1) * 255; return np.dstack([np.clip(o, 0, 255), al]).astype(np.uint8)

def shadow(r, a=.55):
    S = int(r * 3.2); yy, xx = np.mgrid[0:S, 0:S] - S / 2; d = np.hypot(xx, yy) / r; z = np.zeros((S, S, 4), np.uint8); z[..., 3] = np.clip((1.35 - d) / .7, 0, 1) ** 1.5 * 255 * a; return z

def background(top, bot, cy=.45):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.clip(np.hypot(xx - W / 2, yy - H * cy) / 1150, 0, 1)[..., None]; b = np.array(top, np.float32) * (1 - d) + np.array(bot, np.float32) * d
    return np.clip(b + np.random.default_rng(1).uniform(-1.2, 1.2, (H, W, 1)), 0, 255).astype(np.uint8)

PENTA = [0, 2, 4, 7, 9]
def note(i, base=261.63): return base * 2 ** ((12 * (i // 5) + PENTA[i % 5]) / 12)

class Sound:
    def __init__(self, dur, seed=0, sr=44100): self.sr, self.dur, self.o, self.rg = sr, dur, np.zeros((int((dur + 4) * sr), 2)), np.random.default_rng(seed)
    def add(self, t, w, pan=0.0):
        i = int(max(0, t) * self.sr); w = w[:max(0, len(self.o) - i)]; self.o[i:i + len(w), 0] += w * math.cos((pan + 1) * math.pi / 4); self.o[i:i + len(w), 1] += w * math.sin((pan + 1) * math.pi / 4)
    def bell(self, t, f, d, v, pan=0.0, hard=1.0):
        x = np.arange(int(d * self.sr)) / self.sr; self.add(t, v * np.minimum(1, x / .002) * (np.sin(math.tau * f * x) * np.exp(-x * 5.5 / d) + .34 * hard * np.sin(math.tau * f * 3.93 * x) * np.exp(-x * 17 / d) + .12 * hard * np.sin(math.tau * f * 9.1 * x) * np.exp(-x * 36 / d)), pan)
    def thump(self, t, v=.45, f=52):
        q = np.arange(int(.28 * self.sr)) / self.sr; self.add(t, v * np.sin(math.tau * (f * q + 9 * (1 - np.exp(-q * 22)))) * np.exp(-q * 13))
    def hat(self, t, v=.04, d=.05):
        n = np.diff(self.rg.normal(size=int(d * 4 * self.sr)), prepend=0); self.add(t, v * n * np.exp(-np.arange(len(n)) / self.sr / d * 2.2))
    def down(self, t, v=.28):
        q = np.arange(int(.55 * self.sr)) / self.sr; self.add(t, v * np.sin(math.tau * (330 * q - 230 * q * q)) * np.exp(-q * 5))
    def fanfare(self, t):
        for m, z in enumerate((0, 3, 5, 8, 10, 13)): self.bell(t + .06 + m * .075, note(z), 2.2, .24, (m - 2.5) / 4)
    def groove(self, t0, t1, bpm=112, v=1.0, tr=1.0):
        """leiser Antrieb: Bass + Takt, wird bis zum Schluss dichter"""
        b = 60 / bpm; n = int((t1 - t0) / (b / 2)); roots = (65.41, 98.0, 110.0, 87.31)
        for j in range(n):
            t = t0 + j * b / 2; u = j / max(1, n); bar = (j // 8) % 4
            if j % 2 == 0: self.thump(t, (.20 + .14 * u) * v)
            if j % 2 == 1 or u > .6: self.hat(t, (.012 + .018 * u) * v)
            q = np.arange(int(.21 * self.sr)) / self.sr; f = tr * roots[bar] * (2 if j % 4 == 3 else 1); self.add(t, v * (.07 + .05 * u) * (np.sin(math.tau * f * q) + .5 * np.sin(math.tau * 2 * f * q) + .22 * np.sin(math.tau * 3 * f * q)) * np.minimum(1, q / .004) * np.exp(-q * 9))
    def save(self, path):
        o = self.o[:int(self.dur * self.sr)].copy()
        for d, g in ((.19, .17), (.31, .10)): k = int(d * self.sr); o[k:, 0] += g * o[:-k, 1]; o[k:, 1] += g * o[:-k, 0]
        o = np.tanh(o * 2.1); o *= .93 / np.abs(o).max(); k = int(.12 * self.sr); o[-k:] *= np.linspace(1, 0, k)[:, None]
        with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(self.sr); w.writeframes((o * 32767).astype(np.int16).tobytes())

def render(v, out, crf=20):
    wav = out + ".wav"; v.audio(wav)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for i in range(int(round(v.dur * FPS))): p.stdin.write(v.frame(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(out + ".tmp.mp4", out); os.remove(wav)

def cli(Video, info):
    n = int(sys.argv[2]); v = Video(n); print(info(v))
    if len(sys.argv) > 3:
        for t in [float(x) for x in sys.argv[3].split(",")]: cv2.imwrite(f"{sys.argv[1]}_{t:05.2f}.png", v.frame(t)[..., ::-1])
    else: render(v, sys.argv[1])
