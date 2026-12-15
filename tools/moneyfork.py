"""The Money Fork – podcast-clip Shorts (15.12.2026, Nutzer: vorerst nur 2 Shorts/Tag statt 1 Short + 1 Folge).
Alex (teal) und Sam (orange) streiten über eine Geldentscheidung; Kokoro-Stimmen, Chart wächst, Zahlen werden berechnet.
Backlog: data/moneyfork.json. Modelle: $MF_MODELS (Standard /home/claude/kokoro_models), werden bei Bedarf geladen."""
import os, json, subprocess, math, numpy as np, soundfile as sf
import cairocffi as cairo

SW, SH, FPS = 1080, 1920, 30
BG = (0.055, 0.078, 0.125); WHITE = (0.95, 0.96, 0.98); MUTED = (0.62, 0.67, 0.78)
ALEX = (0.18, 0.77, 0.71); SAM = (1.0, 0.62, 0.11); GOLD = (1.0, 0.85, 0.3)
BIG, FONT = "Anton", "Poppins"
SR = 24000
MD = os.environ.get("MF_MODELS", "/home/claude/kokoro_models")
URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
_K = None

def kokoro():
    global _K
    if _K is None:
        os.makedirs(MD, exist_ok=True)
        for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
            p = os.path.join(MD, f)
            if not os.path.exists(p) or os.path.getsize(p) < 1e6:
                subprocess.run(["curl", "-sSL", "--retry", "3", "-o", p, URL + f], check=True)
        from kokoro_onnx import Kokoro
        _K = Kokoro(os.path.join(MD, "kokoro-v1.0.onnx"), os.path.join(MD, "voices-v1.0.bin"))
    return _K

def cap(p):
    p = p.lower(); return p[:1].upper() + p[1:]

def money(v):
    return f"${v/1e6:.2f}M" if v >= 1e6 else f"${v:,.0f}"

def say_money(v):
    if v >= 1e6: return f"{v/1e6:.1f} million dollars"
    if v >= 1e4: return f"{round(v/1000):,} thousand dollars"
    return f"{round(v, -2):,.0f} dollars"

def series(p, years):
    v = float(p.get("lump", 0)); r = p["rate"] / 12; out = [v]
    for mo in range(years * 12):
        v = v * (1 + r) + p.get("monthly", 0)
        if mo % 12 == 11: out.append(v)
    return np.array(out)

def script(sc):
    A, B = series(sc["a"], sc["years"]), series(sc["b"], sc["years"])
    wa = A[-1] >= B[-1]; W, L = (A[-1], B[-1]) if wa else (B[-1], A[-1])
    wn, ln_ = ("Alex", "Sam") if wa else ("Sam", "Alex")
    loser = f"{ln_} has {say_money(L)}." if L > 0 else f"{ln_} has nothing invested."
    lines = [("A", sc["hook"], "hook"), ("S", sc["b"]["say"], "b"), ("A", sc["a"]["say"], "a"),
             ("S", f"So we ran it for {sc['years']} years.", "run"),
             ("A", f"{wn} ends up with {say_money(W)}. {loser}", "reveal"),
             ("S", sc["twist"], "twist"), ("A", "Which fork would you take? A or B?", "cta")]
    return lines, A, B

def tts(lines):
    k = kokoro(); V = {"A": "af_heart", "S": "am_michael"}
    parts = [np.zeros(int(0.25 * SR), np.float32)]; t = 0.25; tl = []; prev = None
    for spk, txt, tag in lines:
        s, sr = k.create(txt, voice=V[spk], speed=1.12, lang="en-us"); assert sr == SR
        if prev: gap = 0.12 if spk == prev else 0.22; parts.append(np.zeros(int(gap * SR), np.float32)); t += gap
        tl.append(dict(spk=spk, text=txt, tag=tag, start=t, end=t + len(s) / SR))
        parts.append(s.astype(np.float32)); t += len(s) / SR; prev = spk
    parts.append(np.zeros(int(2.2 * SR), np.float32))
    a = np.concatenate(parts); a = a / max(1e-6, np.abs(a).max()) * 0.9
    return a, tl

# ---------- drawing ----------
def font(cr, size, fam=FONT, bold=True):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)

def text(cr, s, x, y, size, col=WHITE, a=1.0, align="c", fam=FONT):
    font(cr, size, fam); e = cr.text_extents(s)[4]
    xx = x - e / 2 if align == "c" else (x - e if align == "r" else x)
    cr.set_source_rgba(0, 0, 0, 0.55 * a); cr.move_to(xx + 3, y + 4); cr.show_text(s)
    cr.set_source_rgba(*col, a); cr.move_to(xx, y); cr.show_text(s)

def wrap(cr, s, size, maxw, fam=FONT):
    font(cr, size, fam); out, cur = [], ""
    for w in s.split():
        tst = (cur + " " + w).strip()
        if cr.text_extents(tst)[4] > maxw and cur: out.append(cur); cur = w
        else: cur = tst
    return out + [cur]

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

def rrect(cr, x, y, w, h, r):
    cr.new_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

def make(ep, out, preview=None):
    sc = ep["scenario"]; n = ep.get("n", 0)
    lines, A, B = script(sc)
    titles = [f"{sc['q']} 🎙️", f"{sc['q']} (We Ran The Numbers)", f"{sc['q']} – Which Fork Would You Take?"]
    W_ = max(A[-1], B[-1]); gap = abs(A[-1] - B[-1])
    meta = {"title": (titles[(n + ep.get("tshift", 0)) % len(titles)] + " #shorts")[:100],
            "description": (f"Alex: {cap(sc['a']['pick'])}. Sam: {cap(sc['b']['pick'])}. After {sc['years']} years the gap is {money(gap)}. "
                            f"Which fork would you take, A or B? 👇\n\nAssumptions: {sc['src']}. Simplified simulation, not financial advice. "
                            "Voices are AI-generated.\n\n#personalfinance #investing #money #podcast"),
            "tags": ["personal finance", "money podcast", "investing", "money decisions", "compound interest", "the money fork"], "kids": "no"}
    if out == "/tmp/_meta_only": return meta
    audio, tl = tts(lines); DUR = len(audio) / SR
    tmp = out + ".voice.wav"; sf.write(tmp, audio, SR)
    hop = SR // FPS; env = np.array([np.sqrt(np.mean(audio[i:i + hop] ** 2)) for i in range(0, len(audio), hop)]); env /= max(1e-6, env.max())
    T = {l["tag"]: l for l in tl}
    g0, g1 = T["run"]["start"], T["reveal"]["start"] + 0.4   # chart grows between "we ran it" and the reveal
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, SW, SH)
    bgs = cairo.ImageSurface(cairo.FORMAT_RGB24, SW, SH); cb = cairo.Context(bgs)
    cb.set_source_rgb(*BG); cb.paint()
    g = cairo.RadialGradient(SW / 2, 820, 60, SW / 2, 820, 1150); g.add_color_stop_rgba(0, 0.13, 0.18, 0.30, 0.8); g.add_color_stop_rgba(1, 0, 0, 0, 0); cb.set_source(g); cb.paint()
    qlines = wrap(cb, sc["q"].upper(), 92, 960, BIG)
    mx = max(A.max(), B.max(), 1)

    def frame(t):
        cr = cairo.Context(s); cr.set_source_surface(bgs); cr.paint()
        cur = next((l for l in tl if l["start"] - 0.05 <= t < l["end"] + 0.15), None)
        e = env[min(len(env) - 1, int(t * FPS))]
        # header
        text(cr, "THE MONEY FORK", SW / 2, 120, 44, GOLD, 1, fam=BIG)
        cr.set_source_rgba(1, 0.25, 0.25, 0.9 if int(t * 2) % 2 == 0 else 0.5); cr.new_path(); cr.arc(SW / 2 - 205, 106, 9, 0, 6.3); cr.fill()
        k = ease(t / 0.35)
        for i, q in enumerate(qlines[:3]):
            text(cr, q, SW / 2, 250 + i * 100 + 30 * (1 - k), 92, WHITE, k, fam=BIG)
        y0 = 250 + len(qlines[:3]) * 100 + 30
        # speakers
        for j, (nm, col, side, key) in enumerate((("ALEX", ALEX, "A", "a"), ("SAM", SAM, "S", "b"))):
            cx = 290 + j * 500; cy = y0 + 150; act = cur is not None and cur["spk"] == side
            r = 92 + (14 * e if act else 0)
            if act:
                cr.set_source_rgba(*col, 0.22); cr.new_path(); cr.arc(cx, cy, r + 26, 0, 6.3); cr.fill()
            cr.set_source_rgba(*col, 1 if act else 0.55); cr.new_path(); cr.arc(cx, cy, r, 0, 6.3); cr.fill()
            text(cr, nm[0], cx, cy + 34, 96, BG, 1, fam=BIG)
            text(cr, nm, cx, cy + 165, 52, col, 1 if act else 0.6, fam=BIG)
            if act:  # audio bars
                for b in range(7):
                    h = 10 + 60 * e * (0.5 + 0.5 * math.sin(t * 17 + b * 1.7)) ** 2
                    cr.set_source_rgba(*col, 0.9); rrect(cr, cx - 77 + b * 22, cy + 205 - h / 2 + 18, 12, h, 6); cr.fill()
            st = T[key]["start"]
            if t > st:
                ka = ease((t - st) / 0.3)
                tag = ("A  " if key == "a" else "B  ") + sc[key]["pick"]
                for i, l in enumerate(wrap(cr, tag, 40, 440)[:2]):
                    text(cr, l, cx, cy + 285 + i * 48 + 20 * (1 - ka), 40, WHITE, ka)
        # chart
        cy0, ch_h, cx0, cw = y0 + 590, 330, 120, 840
        if t > g0 - 0.3:
            ka = ease((t - g0 + 0.3) / 0.4)
            cr.set_source_rgba(1, 1, 1, 0.07 * ka); rrect(cr, cx0 - 40, cy0 - 70, cw + 80, ch_h + 200, 28); cr.fill()
            p = ease((t - g0) / (g1 - g0)); Y = sc["years"]; yr = p * Y
            text(cr, f"YEAR {int(round(yr))}", cx0, cy0 - 20, 38, MUTED, ka, "l", BIG)
            for j, (ser, col, nm) in enumerate(((A, ALEX, "A"), (B, SAM, "B"))):
                pts = []
                for x in np.linspace(0, yr, 60):
                    v = np.interp(x, np.arange(Y + 1), ser)
                    pts.append((cx0 + cw * x / Y, cy0 + ch_h - ch_h * v / mx))
                cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
                cr.set_source_rgba(*col, ka); cr.new_path(); cr.move_to(*pts[0])
                for q in pts[1:]: cr.line_to(*q)
                cr.stroke()
                cr.new_path(); cr.arc(*pts[-1], 14, 0, 6.3); cr.fill()
                v = np.interp(yr, np.arange(Y + 1), ser)
                text(cr, f"{nm}  {money(v)}", cx0 + 10 + j * 440, cy0 + ch_h + 85, 58, col, ka, "l", BIG)
        # gap reveal
        if t > g1:
            kg = ease((t - g1) / 0.4)
            text(cr, f"{money(gap * kg)} GAP", SW / 2, cy0 + ch_h + 255, 104, GOLD, kg, fam=BIG)
        # subtitles
        if cur is not None:
            col = ALEX if cur["spk"] == "A" else SAM
            words = cur["text"].split(); dur = cur["end"] - cur["start"]
            chunks = [l for l in wrap(cr, cur['text'], 66, 960)]
            chunks = [' '.join(chunks[i:i+1]) for i in range(len(chunks))]
            idx = min(len(chunks) - 1, int((t - cur["start"]) / max(0.01, dur) * len(chunks)))
            text(cr, chunks[max(0, idx)], SW / 2, 1790, 66, WHITE, 1)
            cr.set_source_rgba(*col, 1); rrect(cr, SW / 2 - 60, 1820, 120, 10, 5); cr.fill()
        if T["cta"]["start"] - 0.1 < t:
            kc = ease((t - T["cta"]["start"]) / 0.3)
            text(cr, "A OR B? COMMENT BELOW", SW / 2, 1690, 64, GOLD, kc * (0.75 + 0.25 * math.sin(t * 8)), fam=BIG)
        s.flush()
        return s

    if preview is not None:
        ps = []
        for tt in preview or []:
            p = f"{out}_{tt:05.1f}.png"; frame(tt).write_to_png(p); ps.append(p)
        os.remove(tmp); return ps
    # quiet procedural music bed under the voices
    import common as C
    mus = out + ".mus.wav"; C.music(mus, DUR, "playful" if n % 2 else "dark", seed=n)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{SW}x{SH}", "-r", str(FPS), "-i", "-",
                           "-i", tmp, "-i", mus, "-filter_complex", "[2:a]volume=0.13[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "128k", "-shortest", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        ff.stdin.write(bytes(frame(i / FPS).get_data()))
    ff.stdin.close(); ff.wait(); os.remove(tmp); os.remove(mus)
    return meta
