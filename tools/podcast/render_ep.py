import json, math, sys, subprocess
import numpy as np, soundfile as sf, cairocffi as cairo

W, H, FPS = 1920, 1080, 30
BG = (0.055, 0.078, 0.125)
PANEL = (0.09, 0.12, 0.18)
GRID = (0.2, 0.24, 0.32)
WHITE = (0.96, 0.97, 0.99)
MUTED = (0.62, 0.67, 0.76)
ALEX = (0.18, 0.77, 0.71)   # teal  – renter
SAM = (1.0, 0.62, 0.11)     # orange – buyer
FONT = "DM Sans"
BIG = "Anton"

TL = json.load(open("src/timeline.json"))
SIM = json.load(open("src/sim.json"))
SERS = {k: v["series"] for k, v in SIM.items()}
SER = SERS["base"]
audio, SR = sf.read("voice.wav", dtype="float32")
DUR = len(audio) / SR
NF = int(DUR * FPS)

# scene blocks: consecutive lines with same scene
blocks = []
for ln in TL:
    if blocks and blocks[-1]["scene"] == ln["scene"]:
        blocks[-1]["end"] = ln["end"]; blocks[-1]["lines"].append(ln)
    else:
        blocks.append({"scene": ln["scene"], "start": ln["start"], "end": ln["end"], "lines": [ln]})
for i, b in enumerate(blocks):
    b["show_from"] = 0 if i == 0 else b["start"] - 0.15
    b["show_to"] = blocks[i + 1]["start"] - 0.15 if i + 1 < len(blocks) else DUR

def val_at(key, yr, ser=None):
    ser = ser or SER
    yr = max(0, min(30, yr)); a = int(math.floor(yr)); b = min(30, a + 1); f = yr - a
    return ser[a][key] * (1 - f) + ser[b][key] * f

# crossover year
cross = None
for y in range(30):
    d0 = SER[y]["owner"] - SER[y]["renter"]; d1 = SER[y + 1]["owner"] - SER[y + 1]["renter"]
    if d0 < 0 <= d1:
        cross = y + (-d0) / (d1 - d0); break

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def money(v):
    if v >= 1e6: return f"${v/1e6:.2f}M"
    return f"${v/1000:,.0f}K" if v >= 10000 else f"${v:,.0f}"

def font(cr, size, bold=True, fam=FONT):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)

def text(cr, s, x, y, size, col=WHITE, a=1.0, align="l", bold=True, fam=FONT):
    font(cr, size, bold, fam); xb, yb, ew, eh, xa, ya = cr.text_extents(s)
    if align == "c": x -= ew / 2 + xb
    elif align == "r": x -= ew + xb
    cr.set_source_rgba(*col, a); cr.move_to(x, y); cr.show_text(s)
    return ew

def rrect(cr, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

def card(cr, x, y, w, h, col=PANEL, a=1.0, r=22):
    rrect(cr, x, y, w, h, r); cr.set_source_rgba(*col, a); cr.fill()

# ---------- scenes (cr, local time lt, alpha a, block b) ----------
def sc_hook(cr, lt, a, b):
    d = b["end"] - b["start"]
    items = [(0.0, "$400,000 HOUSE", WHITE, 100), (0.28, "BUY  vs  RENT", WHITE, 130), (0.62, "30 YEARS LATER:", MUTED, 56)]
    y = 270
    for t0, s, col, sz in items:
        k = ease((lt - t0 * d) / 0.5)
        if k > 0:
            if s.startswith("BUY"):
                font(cr, sz, True, BIG); w1 = cr.text_extents("BUY")[4]; w2 = cr.text_extents("  vs  ")[4]; w3 = cr.text_extents("RENT")[4]
                x0 = W / 2 - (w1 + w2 + w3) / 2
                text(cr, "BUY", x0, y + 40 * (1 - k), sz, SAM, a * k, fam=BIG)
                text(cr, "  vs  ", x0 + w1, y + 40 * (1 - k), sz, MUTED, a * k, fam=BIG)
                text(cr, "RENT", x0 + w1 + w2, y + 40 * (1 - k), sz, ALEX, a * k, fam=BIG)
            else:
                text(cr, s, W / 2, y + 40 * (1 - k), sz, col, a * k, "c", fam=BIG)
        y += sz + 45
    k = ease((lt - 0.72 * d) / 0.5)
    if k > 0:
        gap = SER[30]["owner"] - SER[30]["renter"]
        text(cr, f"${gap*k:,.0f} GAP", W / 2, y + 40, 110, (1, 0.85, 0.3), a * k, "c", fam=BIG)

def host_card(cr, x, y, col, name, role, sub, k, a):
    card(cr, x, y + 60 * (1 - k), 640, 380, PANEL, a * k)
    cr.new_path(); cr.set_source_rgba(*col, a * k); cr.arc(x + 320, y + 120 + 60 * (1 - k), 70, 0, 2 * math.pi); cr.fill()
    text(cr, name[0], x + 320, y + 148 + 60 * (1 - k), 80, BG, a * k, "c", fam=BIG)
    text(cr, name, x + 320, y + 270 + 60 * (1 - k), 64, WHITE, a * k, "c", fam=BIG)
    text(cr, role, x + 320, y + 325 + 60 * (1 - k), 34, col, a * k, "c")
    text(cr, sub, x + 320, y + 365 + 60 * (1 - k), 26, MUTED, a * k, "c", bold=False)

def sc_hosts(cr, lt, a, b):
    host_card(cr, 230, 180, ALEX, "ALEX", "RENTS + INVESTS", "invests every dollar saved", ease(lt / 0.6), a)
    l2 = b["lines"][1]["start"] - b["start"] if len(b["lines"]) > 1 else 0.8
    host_card(cr, 1050, 180, SAM, "SAM", "BUYS THE HOUSE", "$400K home, 30-yr mortgage", ease((lt - l2 + 0.3) / 0.6), a)
    text(cr, "THE MONEY FORK", W / 2, 690, 54, WHITE, a * ease((lt - l2) / 0.6), "c", fam=BIG)

def bar_row(cr, x, y, label, amount, maxv, col, k, a, w=1100):
    text(cr, label, x, y + 38, 34, WHITE, a)
    bx = x + 420; bw = w * (amount / maxv) * k
    if k > 0: rrect(cr, bx, y, max(bw, 6), 54, 12); cr.set_source_rgba(*col, a); cr.fill()
    if k > 0: text(cr, f"${amount*k:,.0f}", bx + bw + 20, y + 40, 38, col, a)

def sc_day1(cr, lt, a, b):
    text(cr, "DAY ONE: CASH TO BUY", 240, 220, 56, SAM, a, fam=BIG)
    bar_row(cr, 240, 300, "20% down payment", 80000, 92000, SAM, ease((lt - 1.5) / 0.8), a, 900)
    bar_row(cr, 240, 390, "Closing costs (3%)", 12000, 92000, (0.95, 0.45, 0.2), ease((lt - 3.3) / 0.8), a, 900)
    k = ease((lt - 4.8) / 0.6)
    cr.set_source_rgba(*GRID, a * k); cr.rectangle(240, 480, 1440, 3); cr.fill()
    text(cr, "TOTAL UPFRONT", 240, 560, 44, WHITE, a * k, fam=BIG)
    text(cr, "$92,000", 1680, 570, 90, SAM, a * k, "r", fam=BIG)

def sc_day1b(cr, lt, a, b):
    text(cr, "NET WORTH ON DAY ONE", W / 2, 200, 56, WHITE, a, "c", fam=BIG)
    base = 680; maxh = 330
    for i, (nm, v, col, note) in enumerate([("SAM", 56000, SAM, "house value minus 6% selling cost & loan"), ("ALEX", 92000, ALEX, "$92,000 invested in an index fund")]):
        k = ease((lt - (3.5 if i == 0 else 6.8)) / 0.9)
        x = 520 if i == 0 else 1100; h = maxh * v / 92000 * k
        rrect(cr, x, base - h, 300, h + 1, 16); cr.set_source_rgba(*col, a); cr.fill()
        text(cr, money(v * k) if k > 0 else "", x + 150, base - h - 25, 64, col, a, "c", fam=BIG)
        text(cr, nm, x + 150, base + 55, 46, WHITE, a, "c", fam=BIG)
        text(cr, note, x + 150, base + 92, 24, MUTED, a * min(1, k * 2), "c", bold=False)

STACK = [("Mortgage (6.5%)", 2023, SAM), ("Property tax", 367, (0.95, 0.45, 0.2)), ("Maintenance", 333, (0.85, 0.33, 0.33)), ("Insurance", 150, (0.75, 0.5, 0.85))]

def monthly_stack(cr, lt_m, lt_m2, a, show_rent=0.0, show_diff=0.0):
    text(cr, "REAL MONTHLY COST", W / 2, 200, 60, WHITE, a, "c", fam=BIG)
    x0, y0, scale = 330, 300, 1080 / 3000
    # Sam stacked bar
    text(cr, "SAM", x0 - 30, y0 + 70, 44, SAM, a, "r", fam=BIG)
    cx = x0; tot = 0
    for j, (nm, v, col) in enumerate(STACK):
        k = ease(lt_m / 0.8) if j == 0 else ease((lt_m2 - [3.0, 5.0, 7.0][j - 1]) / 0.6)
        if k <= 0: continue
        w = v * scale * k
        cr.rectangle(cx, y0, w, 110); cr.set_source_rgba(*col, a); cr.fill()
        if k > 0.6:
            text(cr, nm + ("" if j == 0 else f" ${v}"), cx + 12, y0 + 150 + (j % 2) * 40, 26, col, a * (k - 0.6) / 0.4, bold=False)
            if w > 70: text(cr, f"${v:,}", cx + 12, y0 + 70, 34 if j == 0 else 26, BG, a * (k - 0.6) / 0.4)
        cx += w; tot += v * k
    if lt_m2 > 9.2:
        k = ease((lt_m2 - 9.2) / 0.6)
        text(cr, f"${2873:,}/mo", cx + 20, y0 + 72, 60, SAM, a * k, fam=BIG)
    # Alex rent bar
    if show_rent > 0:
        y1 = y0 + 300
        text(cr, "ALEX", x0 - 30, y1 + 70, 44, ALEX, a * show_rent, "r", fam=BIG)
        w = 2200 * scale * show_rent
        cr.rectangle(x0, y1, w, 110); cr.set_source_rgba(*ALEX, a); cr.fill()
        text(cr, "Rent", x0 + 12, y1 + 150, 26, ALEX, a * show_rent, bold=False)
        text(cr, "$2,200", x0 + 12, y1 + 70, 34, BG, a * show_rent)
        if show_diff > 0:
            dx0 = x0 + 2200 * scale; dw = 673 * scale
            cr.set_dash([14, 10]); cr.set_line_width(4); cr.set_source_rgba(*ALEX, a * show_diff)
            cr.rectangle(dx0, y1, dw * show_diff, 110); cr.stroke(); cr.set_dash([])
            text(cr, "+$673 INVESTED", dx0 + dw + 24, y1 + 72, 52, ALEX, a * show_diff, fam=BIG)
            text(cr, "every month", dx0 + dw + 24, y1 + 112, 28, MUTED, a * show_diff, bold=False)

def blk(name):
    return [b for b in blocks if b["scene"] == name][0]

def sc_monthly(cr, lt, a, b): monthly_stack(cr, lt, -1, a)
def sc_monthly2(cr, lt, a, b): monthly_stack(cr, 5, lt, a)
def sc_monthly3(cr, lt, a, b):
    l2 = b["lines"][1]["start"] - b["start"]
    monthly_stack(cr, 5, 20, a, ease(lt / 0.7), ease((lt - l2 - 0.5) / 0.8))

CH = dict(x=260, y=190, w=1300, h=520)
def chart(cr, a, yr_to, labels=True, chips=0.0, cross_k=0.0, end_k=0.0, ser=None, ghost=0.0, vmax=1.4e6, crossy=None):
    ser = ser or SER
    x, y, w, h = CH["x"], CH["y"], CH["w"], CH["h"]
    if crossy is None: crossy = cross if ser is SER else None
    font(cr, 24, False)
    for v in range(0, int(vmax) + 1, 200000 if vmax <= 1.6e6 else 400000):
        yy = y + h - h * v / vmax
        cr.set_source_rgba(*GRID, a * 0.6); cr.rectangle(x, yy, w, 1.5); cr.fill()
        text(cr, "$0" if v == 0 else (f"${v/1e6:.1f}M" if v >= 1e6 else f"${v//1000}K"), x - 16, yy + 8, 22, MUTED, a, "r", bold=False)
    for yr in range(0, 31, 5):
        xx = x + w * yr / 30
        text(cr, f"{yr}", xx, y + h + 38, 24, MUTED, a, "c", bold=False)
    text(cr, "YEARS", x + w, y + h + 74, 22, MUTED, a, "r")
    for key, col in (("renter", ALEX), ("owner", SAM)):
        cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        if ghost > 0:
            cr.new_path()
            for i in range(61):
                yr = 30 * i / 60; px = x + w * yr / 30; py = y + h - h * val_at(key, yr) / vmax
                (cr.move_to if i == 0 else cr.line_to)(px, py)
            cr.set_source_rgba(*col, a * ghost); cr.set_line_width(3); cr.stroke(); cr.set_line_width(7)
        cr.new_path(); n = max(2, int(yr_to * 8) + 1)
        for i in range(n):
            yr = yr_to * i / (n - 1); px = x + w * yr / 30; py = y + h - h * val_at(key, yr, ser) / vmax
            (cr.move_to if i == 0 else cr.line_to)(px, py)
        cr.set_source_rgba(*col, a); cr.stroke()
        if labels and yr_to > 0.05:
            v = val_at(key, yr_to, ser); px = x + w * yr_to / 30; py = y + h - h * v / vmax
            cr.new_path(); cr.arc(px, py, 11, 0, 2 * math.pi); cr.set_source_rgba(*col, a); cr.fill()
            off = -22 if (key == "owner") == (val_at("owner", yr_to, ser) >= val_at("renter", yr_to, ser)) else 44
            text(cr, money(v), px + 20, py + off, 36, col, a, fam=BIG)
    # legend
    for lx, col, s in ((x, ALEX, "ALEX  rents + invests"), (x + 470, SAM, "SAM  owns the house")):
        cr.new_path(); cr.arc(lx + 10, y - 50, 10, 0, 2 * math.pi); cr.set_source_rgba(*col, a); cr.fill()
        text(cr, s, lx + 30, y - 40, 30, col, a)
    if chips > 0:
        cx = 1640
        for i, s in enumerate(["Rent +3.5%/yr", "Home value +3.5%/yr", "Stocks 7%/yr avg", "Mortgage 6.5% fixed", "Costs: tax, upkeep, insurance"]):
            k = ease(chips * 5 - i)
            card(cr, cx, 200 + i * 86, 250, 66, PANEL, a * k, 16)
            text(cr, s, cx + 125, 242 + i * 86, 21, WHITE, a * k, "c")
    if cross_k > 0 and crossy:
        px = x + w * crossy / 30; py = y + h - h * val_at("owner", crossy, ser) / vmax
        cr.set_source_rgba(1, 0.85, 0.3, a * cross_k); cr.set_line_width(4)
        cr.new_path(); cr.arc(px, py, 26 + 8 * (1 - cross_k), 0, 2 * math.pi); cr.stroke()
        text(cr, f"CROSSOVER ≈ YEAR {math.ceil(crossy - 0.01):.0f}", (px + 40) if crossy < 9 else (px - 30), py + 85, 40, (1, 0.85, 0.3), a * cross_k, "l" if crossy < 9 else "r", fam=BIG)

def chart_scene(target_from, target_to, chips=False, cross=False):
    def f(cr, lt, a, b):
        k = ease(lt / 2.6)
        chart(cr, a, target_from + (target_to - target_from) * k, True, ease(lt / 3.0) if chips else 0.0, ease((lt - 1.0) / 0.8) if cross else (1.0 if target_from >= 11 else 0.0))
    return f

def bullet_cards(items, title, tcol=WHITE):
    def f(cr, lt, a, b):
        text(cr, title, W / 2, 230, 64, tcol, a, "c", fam=BIG)
        for i, (col, big, small) in enumerate(items):
            k = ease((lt - i * 1.6) / 0.6)
            y = 300 + i * 170
            card(cr, 360, y + 30 * (1 - k), 1200, 140, PANEL, a * k)
            cr.set_source_rgba(*col, a * k); rrect(cr, 360, y + 30 * (1 - k), 14, 140, 7); cr.fill()
            text(cr, big, 410, y + 62 + 30 * (1 - k), 44, col, a * k, fam=BIG)
            text(cr, small, 410, y + 110 + 30 * (1 - k), 28, MUTED, a * k, bold=False)
    return f

def sc_cta(cr, lt, a, b):
    k = ease(lt / 0.6)
    text(cr, "WHICH PATH ARE YOU ON?", W / 2, 330, 110, WHITE, a * k, "c", fam=BIG)
    for i, (s, col) in enumerate((("RENT", ALEX), ("BUY", SAM))):
        kk = ease((lt - 0.6 - i * 0.3) / 0.5)
        x = 620 + i * 380
        card(cr, x, 420, 300, 130, col, a * kk, 26)
        text(cr, s, x + 150, 510, 76, BG, a * kk, "c", fam=BIG)
    text(cr, "Comment your answer below", W / 2, 620, 36, MUTED, a * k, "c", bold=False)
    l2 = b["lines"][1]["start"] - b["start"]
    k2 = ease((lt - l2) / 0.6)
    text(cr, "Simplified simulation with constant average returns. Real markets go up and down. Not financial advice.", W / 2, 700, 24, MUTED, a * k2, "c", bold=False)

SCENES = {
    "hook": sc_hook, "hosts": sc_hosts, "day1": sc_day1, "day1b": sc_day1b,
    "monthly": sc_monthly, "monthly2": sc_monthly2, "monthly3": sc_monthly3,
    "chart0": chart_scene(0, 0, chips=True), "chart5": chart_scene(0, 5), "chart10": chart_scene(5, 10),
    "chart10b": chart_scene(10, 12, cross=True), "chart20": chart_scene(12, 20), "chart30": chart_scene(20, 30),
    "takeaway": bullet_cards([(SAM, "STAY 10+ YEARS", "Buying tends to win – fixed payment, growing equity"), (ALEX, "MOVE BEFORE YEAR ~10", "Renting + investing usually comes out ahead")], "SO WHO WINS?"),
    "takeaway2": bullet_cards([((1, 0.85, 0.3), "HOME GROWTH < 3.5%?", "The owner's lead shrinks fast"), ((1, 0.85, 0.3), "RENTER SPENDS THE DIFFERENCE?", "Then the renter never catches up"), ((0.9, 0.4, 0.4), "NEXT EPISODE", "Same race – with a market crash in year 3")], "THE FINE PRINT"),
    "cta": sc_cta,
}

# ---------- audio envelope ----------
spf = SR / FPS
def chunk_rms(fi, nb=24):
    s = int(fi * spf); seg = audio[s:s + int(spf * 2)]
    if len(seg) < nb: return np.zeros(nb)
    parts = np.array_split(seg, nb)
    return np.array([float(np.sqrt(np.mean(p * p))) for p in parts])

def cur_line(t):
    for ln in TL:
        if ln["start"] - 0.05 <= t <= ln["end"] + 0.05: return ln
    return None

def sub_chunks(ln):
    words = ln["text"].split(); chunks = []; cur = ""
    for wd in words:
        if len(cur) + len(wd) + 1 > 78 and cur: chunks.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    if cur: chunks.append(cur)
    tot = sum(len(c) for c in chunks); out = []; t = ln["start"]
    for c in chunks:
        d = (ln["end"] - ln["start"]) * len(c) / tot; out.append((t, t + d, c)); t += d
    return out
SUBS = {ln["i"]: sub_chunks(ln) for ln in TL}

def draw_bottom(cr, t, fi):
    ln = cur_line(t)
    # speaker pills
    env = chunk_rms(fi)
    for spk, x, col, name, role in (("A", 60, ALEX, "ALEX", "renter"), ("S", 1500, SAM, "SAM", "owner")):
        active = ln is not None and ln["spk"] == spk
        card(cr, x, 930, 360, 110, PANEL, 1.0, 55)
        cr.new_path(); cr.set_source_rgba(*col, 1.0 if active else 0.35); cr.arc(x + 55, 985, 38, 0, 2 * math.pi); cr.fill()
        text(cr, name[0], x + 55, 1000, 40, BG, 1.0, "c", fam=BIG)
        text(cr, name, x + 108, 978, 30, WHITE if active else MUTED, 1.0, fam=BIG)
        text(cr, role, x + 108, 1010, 22, col if active else MUTED, 1.0, bold=False)
        bx = x + 205
        for j in range(12):
            v = env[j * 2] if active else 0.0
            hh = 6 + min(60, v * 260)
            rrect(cr, bx + j * 12, 985 - hh / 2, 7, hh, 3.5); cr.set_source_rgba(*col, 0.95 if active else 0.25); cr.fill()
    # subtitles
    if ln:
        for (s0, s1, c) in SUBS[ln["i"]]:
            if s0 - 0.02 <= t <= s1 + 0.02:
                font(cr, 38, True); ew = cr.text_extents(c)[2]
                col = ALEX if ln["spk"] == "A" else SAM
                card(cr, W / 2 - ew / 2 - 30, 815, ew + 60, 70, (0, 0, 0), 0.55, 18)
                text(cr, c, W / 2, 863, 38, WHITE, 1.0, "c")
                cr.set_source_rgba(*col, 1); rrect(cr, W / 2 - ew / 2 - 30, 815, 8, 70, 4); cr.fill()
                break

def header(cr):
    text(cr, "THE MONEY FORK", 60, 80, 36, WHITE, 0.9, fam=BIG)
    text(cr, "Rent vs Buy · 30-year simulation", 60, 116, 24, MUTED, 0.9, bold=False)
    text(cr, "EP. 1", W - 60, 80, 32, (1, 0.85, 0.3), 0.9, "r", fam=BIG)

def frame(fi, surf):
    t = fi / FPS
    cr = cairo.Context(surf)
    cr.set_source_rgb(*BG); cr.paint()
    # subtle vignette glow
    g = cairo.RadialGradient(W / 2, 420, 50, W / 2, 420, 1100)
    g.add_color_stop_rgba(0, 0.13, 0.18, 0.28, 0.55); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(g); cr.paint()
    for b in blocks:
        if b["show_from"] - 0.3 <= t <= b["show_to"] + 0.3:
            a = min(1.0, (t - (b["show_from"] - 0.3)) / 0.3, ((b["show_to"] + 0.3) - t) / 0.3)
            if a > 0: SCENES[b["scene"]](cr, max(0.0, t - b["start"]), max(0.0, min(1.0, a)), b)
    header(cr)
    draw_bottom(cr, t, fi)


# ===== episode scenes (appended to render.py) =====
GOLD = (1, 0.85, 0.3)

def kt(b, i, word):
    i = min(i, len(b["lines"]) - 1)
    ln = b["lines"][i]; p = ln["text"].find(word)
    frac = p / max(1, len(ln["text"])) if p >= 0 else 0.0
    return ln["start"] - b["start"] + frac * (ln["end"] - ln["start"])

def crossover(ser):
    for y in range(30):
        d0 = ser[y]["owner"] - ser[y]["renter"]; d1 = ser[y + 1]["owner"] - ser[y + 1]["renter"]
        if d0 < 0 <= d1: return y + (-d0) / (d1 - d0)
    return None

def sc_hook(cr, lt, a, b):
    l0 = b["lines"][0]; d = l0["end"] - l0["start"]
    items = [(0.0, "$400,000 HOUSE", WHITE, 100), (0.28, "BUY  vs  RENT", WHITE, 130), (0.62, "30 YEARS LATER:", MUTED, 56)]
    y = 270
    for t0, s, col, sz in items:
        k = ease((lt - t0 * d) / 0.5)
        if k > 0:
            if s.startswith("BUY"):
                font(cr, sz, True, BIG); w1 = cr.text_extents("BUY")[4]; w2 = cr.text_extents("  vs  ")[4]; w3 = cr.text_extents("RENT")[4]
                x0 = W / 2 - (w1 + w2 + w3) / 2
                text(cr, "BUY", x0, y + 40 * (1 - k), sz, SAM, a * k, fam=BIG)
                text(cr, "  vs  ", x0 + w1, y + 40 * (1 - k), sz, MUTED, a * k, fam=BIG)
                text(cr, "RENT", x0 + w1 + w2, y + 40 * (1 - k), sz, ALEX, a * k, fam=BIG)
            else:
                text(cr, s, W / 2, y + 40 * (1 - k), sz, col, a * k, "c", fam=BIG)
        y += sz + 45
    k = ease((lt - 0.72 * d) / 0.5)
    if k > 0:
        gap = SER[30]["owner"] - SER[30]["renter"]
        text(cr, f"${gap*k:,.0f} GAP", W / 2, y + 40, 110, GOLD, a * k, "c", fam=BIG)
    if len(b["lines"]) > 1:
        k = ease((lt - kt(b, 1, "flips")) / 0.5)
        if k > 0:
            card(cr, W / 2 - 330, 700, 660, 70, (0.9, 0.35, 0.35), a * k * 0.9, 35)
            text(cr, "...UNTIL THE WINNER FLIPS", W / 2, 750, 40, WHITE, a * k, "c", fam=BIG)

def sc_rules(cr, lt, a, b):
    text(cr, "THE GROUND RULES", W / 2, 200, 64, WHITE, a, "c", fam=BIG)
    items = [(0, "four hundred", "HOUSE  $400,000", "same home for both", WHITE),
             (0, "twenty two", "RENT  $2,200/mo", "same kind of place", ALEX),
             (1, "mortgage", "MORTGAGE  6.5%", "30-year fixed, 20% down", SAM),
             (1, "three and", "HOME VALUE  +3.5%/yr", "long-term style growth", SAM),
             (2, "rent also", "RENT  +3.5%/yr", "rises every year", ALEX),
             (2, "seven", "STOCKS  7%/yr avg", "broad index fund", ALEX)]
    for i, (li, w, big, small, col) in enumerate(items):
        k = ease((lt - kt(b, li, w)) / 0.5)
        x = 230 + (i % 2) * 750; y = 270 + (i // 2) * 150
        card(cr, x, y + 25 * (1 - k), 710, 125, PANEL, a * k)
        cr.set_source_rgba(*col, a * k); rrect(cr, x, y + 25 * (1 - k), 12, 125, 6); cr.fill()
        text(cr, big, x + 40, y + 62 + 25 * (1 - k), 44, col, a * k, fam=BIG)
        text(cr, small, x + 40, y + 102 + 25 * (1 - k), 26, MUTED, a * k, bold=False)
    k = ease((lt - kt(b, 3, "Whoever")) / 0.5)
    if k > 0:
        card(cr, 230, 730 - 20 * (1 - k), 1460, 66, GOLD, a * k * 0.95, 33)
        text(cr, "RULE: WHOEVER HAS THE CHEAPER MONTH INVESTS THE DIFFERENCE", W / 2, 775 - 20 * (1 - k), 34, BG, a * k, "c", fam=BIG)

def sc_day1(cr, lt, a, b):
    text(cr, "DAY ONE: CASH TO BUY", 240, 220, 56, SAM, a, fam=BIG)
    bar_row(cr, 240, 300, "20% down payment", 80000, 92000, SAM, ease((lt - kt(b, 0, "eighty")) / 0.8), a, 900)
    bar_row(cr, 240, 390, "Closing costs (3%)", 12000, 92000, (0.95, 0.45, 0.2), ease((lt - kt(b, 0, "closing")) / 0.8), a, 900)
    k = ease((lt - kt(b, 0, "Ninety")) / 0.6)
    cr.set_source_rgba(*GRID, a * k); cr.rectangle(240, 480, 1440, 3); cr.fill()
    text(cr, "TOTAL UPFRONT", 240, 560, 44, WHITE, a * k, fam=BIG)
    text(cr, "$92,000", 1680, 570, 90, SAM, a * k, "r", fam=BIG)
    k = ease((lt - kt(b, 1, "isn't gone")) / 0.5)
    if k > 0: text(cr, "“It's in the house.”", 240, 660, 40, SAM, a * k, bold=False)

def sc_day1b(cr, lt, a, b):
    text(cr, "NET WORTH ON DAY ONE", W / 2, 200, 56, WHITE, a, "c", fam=BIG)
    base = 680; maxh = 330
    for i, (nm, v, col, note, t0) in enumerate([("SAM", 56000, SAM, "house value minus 6% selling cost & loan", kt(b, 0, "fifty six")),
                                                ("ALEX", 92000, ALEX, "$92,000 invested in an index fund", kt(b, 1, "straight"))]):
        k = ease((lt - t0) / 0.9)
        x = 520 if i == 0 else 1100; h = maxh * v / 92000 * k
        if k > 0:
            rrect(cr, x, base - h, 300, h + 1, 16); cr.set_source_rgba(*col, a); cr.fill()
            text(cr, money(v * k), x + 150, base - h - 25, 64, col, a, "c", fam=BIG)
        text(cr, nm, x + 150, base + 55, 46, WHITE, a, "c", fam=BIG)
        text(cr, note, x + 150, base + 92, 24, MUTED, a * min(1, k * 2), "c", bold=False)
    k = ease((lt - kt(b, 1, "thirty six")) / 0.5)
    if k > 0: text(cr, "ALEX +$36K", 1480, 420, 56, ALEX, a * k, fam=BIG)

def monthly_stack2(cr, a, th, tot_t, lt, show_rent=0.0, show_diff=0.0):
    text(cr, "REAL MONTHLY COST", W / 2, 200, 60, WHITE, a, "c", fam=BIG)
    x0, y0, scale = 330, 300, 1080 / 3000
    text(cr, "SAM", x0 - 30, y0 + 70, 44, SAM, a, "r", fam=BIG)
    cx = x0
    for j, (nm, v, col) in enumerate(STACK):
        k = ease((lt - th[j]) / 0.6)
        if k <= 0: continue
        w = v * scale * k
        cr.rectangle(cx, y0, w, 110); cr.set_source_rgba(*col, a); cr.fill()
        if k > 0.6:
            text(cr, nm + ("" if j == 0 else f" ${v}"), cx + 12, y0 + 150 + (j % 2) * 40, 26, col, a * (k - 0.6) / 0.4, bold=False)
            if w > 70: text(cr, f"${v:,}", cx + 12, y0 + 70, 34 if j == 0 else 26, BG, a * (k - 0.6) / 0.4)
        cx += w
    k = ease((lt - tot_t) / 0.6)
    if k > 0: text(cr, "$2,873/mo", cx + 20, y0 + 72, 60, SAM, a * k, fam=BIG)
    if show_rent > 0:
        y1 = y0 + 300
        text(cr, "ALEX", x0 - 30, y1 + 70, 44, ALEX, a * show_rent, "r", fam=BIG)
        w = 2200 * scale * show_rent
        cr.rectangle(x0, y1, w, 110); cr.set_source_rgba(*ALEX, a); cr.fill()
        text(cr, "Rent", x0 + 12, y1 + 150, 26, ALEX, a * show_rent, bold=False)
        text(cr, "$2,200", x0 + 12, y1 + 70, 34, BG, a * show_rent)
        if show_diff > 0:
            dx0 = x0 + 2200 * scale; dw = 673 * scale
            cr.set_dash([14, 10]); cr.set_line_width(4); cr.set_source_rgba(*ALEX, a * show_diff)
            cr.rectangle(dx0, y1, dw * show_diff, 110); cr.stroke(); cr.set_dash([])
            text(cr, "+$673 INVESTED", dx0 + dw + 24, y1 + 72, 52, ALEX, a * show_diff, fam=BIG)
            text(cr, "every month", dx0 + dw + 24, y1 + 112, 28, MUTED, a * show_diff, bold=False)

def sc_monthly(cr, lt, a, b): monthly_stack2(cr, a, [kt(b, 0, "mortgage"), 1e9, 1e9, 1e9], 1e9, lt)
def sc_monthly2(cr, lt, a, b):
    monthly_stack2(cr, a, [-5, kt(b, 0, "Property"), kt(b, 0, "Maintenance"), kt(b, 0, "insurance")], kt(b, 1, "real cost"), lt)
def sc_monthly3(cr, lt, a, b):
    monthly_stack2(cr, a, [-5, -5, -5, -5], -5, lt, ease(lt / 0.7), ease((lt - kt(b, 0, "invest")) / 0.8))

UNREC = [("Interest", 408142, SAM), ("Property tax", 230761, (0.95, 0.45, 0.2)), ("Maintenance", 209783, (0.85, 0.33, 0.33)),
         ("Insurance", 85636, (0.75, 0.5, 0.85)), ("Buy + sell fees", 79363, (0.55, 0.55, 0.65))]
def unrec_bars(cr, a, ks, rent_k, note_k):
    text(cr, "MONEY YOU NEVER GET BACK  (30 YEARS)", W / 2, 200, 56, WHITE, a, "c", fam=BIG)
    x0, y0, sc = 330, 290, 1180 / 1.45e6
    text(cr, "SAM", x0 - 30, y0 + 70, 44, SAM, a, "r", fam=BIG)
    cx = x0; tot = 0
    for j, (nm, v, col) in enumerate(UNREC):
        k = ks[j]
        if k <= 0: continue
        w = v * sc * k; cr.rectangle(cx, y0, w, 110); cr.set_source_rgba(*col, a); cr.fill()
        if k > 0.6:
            text(cr, f"{nm} ${v/1000:.0f}K", cx + 8, y0 + 150 + (j % 2) * 38, 24, col, a * (k - 0.6) / 0.4, bold=False)
        cx += w; tot += v * k
    if all(k >= 0.99 for k in ks):
        text(cr, "$1.01M", cx + 20, y0 + 74, 64, SAM, a, fam=BIG)
    if rent_k > 0:
        y1 = y0 + 300
        text(cr, "ALEX", x0 - 30, y1 + 70, 44, ALEX, a * rent_k, "r", fam=BIG)
        w = 1362839 * sc * rent_k; cr.rectangle(x0, y1, w, 110); cr.set_source_rgba(*ALEX, a); cr.fill()
        text(cr, "Rent over 30 years", x0 + 12, y1 + 150, 24, ALEX, a * rent_k, bold=False)
        text(cr, "$1.36M", x0 + w + 20, y1 + 74, 64, ALEX, a * rent_k, fam=BIG)
    if note_k > 0:
        text(cr, "Both lose money to housing – just in different places.", W / 2, 790, 34, GOLD, a * note_k, "c")

def sc_unrecov(cr, lt, a, b):
    ws = ["interest", "property tax", "maintenance", "insurance", "fees"]
    ks = [ease((lt - kt(b, 2, w)) / 0.6) for w in ws]
    unrec_bars(cr, a, ks, 0.0, 0.0)
def sc_unrecov2(cr, lt, a, b):
    unrec_bars(cr, a, [1] * 5, ease(lt / 0.8), ease((lt - kt(b, 1, "neither")) / 0.6))

# ----- monthly cost over time -----
def mcost(y):
    pay = SIM["base"]["pay"]; val = 400000 * 1.035 ** y; ins = 1800 * 1.03 ** y
    own = (pay if y < 30 else 0) + val * 0.021 / 12 + ins / 12
    return 2200 * 1.035 ** y, own

def sc_whyflip(cr, lt, a, b):
    x, y, w, h = 260, 200, 1300, 500; vmax = 7000
    text(cr, "MONTHLY HOUSING COST OVER TIME", x, y - 40, 40, WHITE, a, fam=BIG)
    for v in range(0, 7001, 1000):
        yy = y + h - h * v / vmax
        cr.set_source_rgba(*GRID, a * 0.6); cr.rectangle(x, yy, w, 1.5); cr.fill()
        text(cr, f"${v:,}", x - 16, yy + 8, 22, MUTED, a, "r", bold=False)
    for yr in range(0, 32, 5):
        text(cr, f"{yr}", x + w * yr / 31, y + h + 38, 24, MUTED, a, "c", bold=False)
    t12 = kt(b, 3, "year twelve"); t31 = kt(b, 4, "thirty one")
    if lt < t12: R = 1 + 1 * ease(lt / max(1, t12))
    elif lt < t31: R = 2 + 10 * ease((lt - t12) / 2.5)
    else: R = 12 + 19 * ease((lt - t31) / 3.0)
    for idx, col, lab in ((0, ALEX, "ALEX rent"), (1, SAM, "SAM all-in cost")):
        cr.new_path(); n = max(2, int(R * 6) + 1)
        for i in range(n):
            yr = R * i / (n - 1)
            if yr > 30 and idx == 1: yr2 = yr
            v = mcost(min(30, yr))[idx] if not (idx == 1 and yr >= 30) else mcost(30)[1]
            if idx == 1 and 29.999 < yr: v = mcost(30)[1]
            px = x + w * yr / 31; py = y + h - h * v / vmax
            (cr.move_to if i == 0 else cr.line_to)(px, py)
        cr.set_source_rgba(*col, a); cr.set_line_width(7); cr.stroke()
        v = mcost(min(30, R))[idx]; px = x + w * R / 31; py = y + h - h * v / vmax
        cr.new_path(); cr.arc(px, py, 10, 0, 2 * math.pi); cr.set_source_rgba(*col, a); cr.fill()
        text(cr, f"${v:,.0f}", px + 18, py + (-18 if idx == 0 else 40), 34, col, a, fam=BIG)
    for lx, col, s in ((x + 650, ALEX, "ALEX  rent"), (x + 950, SAM, "SAM  all-in cost")):
        cr.new_path(); cr.arc(lx + 10, y - 50, 10, 0, 2 * math.pi); cr.set_source_rgba(*col, a); cr.fill()
        text(cr, s, lx + 30, y - 40, 28, col, a)
    if R >= 11.5:
        k = ease((lt - t12 - 1.5) / 0.6); px = x + w * 11.6 / 31; py = y + h - h * 3260 / vmax
        cr.new_path(); cr.set_source_rgba(*GOLD, a * k); cr.set_line_width(4); cr.arc(px, py, 26, 0, 2 * math.pi); cr.stroke()
        text(cr, "RENT GETS MORE EXPENSIVE", px - 30, py + 80, 34, GOLD, a * k, "r", fam=BIG)
    if R >= 30.5:
        k = ease((lt - t31 - 2.5) / 0.6)
        text(cr, "MORTGAGE PAID OFF", x + w - 10, y + h - h * 2400 / vmax + 70, 34, SAM, a * k, "r", fam=BIG)

def wbanner(cr, a, k0, num, title, sub):
    card(cr, 760, 32, 980, 86, (0.9, 0.35, 0.35), a * k0, 43)
    text(cr, f"WHAT IF #{num}:  {title}", 1250, 90, 44, WHITE, a * k0, "c", fam=BIG)
    text(cr, sub, 1740, 150, 22, GOLD, a * k0, "r")

def whatif(num, title, sub, key):
    ser = SERS[key]; cy = crossover(ser); vmax = 1.8e6 if key == "rate4" else 1.4e6
    def f(cr, lt, a, b):
        wbanner(cr, a, ease(lt / 0.5), num, title, sub + "   ·   faint lines = base case")
        dur = b["end"] - b["start"]; R = 30 * ease((lt - 0.8) / max(3, dur * 0.55))
        chart(cr, a, max(0.01, R), True, 0.0, (ease((lt - dur * 0.35) / 0.8) if (cy and R >= cy) else 0.0), ser=ser, ghost=0.18, vmax=vmax, crossy=cy)
    return f

def sc_wmove(cr, lt, a, b):
    wbanner(cr, a, ease(lt / 0.5), 4, "SELL AFTER 5 YEARS", "new job, new city, growing family")
    R = 5 * ease((lt - 0.8) / 3.0)
    chart(cr, a, max(0.01, R), True)
    k = ease((lt - kt(b, 1, "ahead")) / 0.6)
    if k > 0:
        card(cr, 560, 300, 820, 120, PANEL, a * k * 0.95, 24)
        text(cr, "SELL AT YEAR 5:  RENTER +$24K", 970, 378, 52, ALEX, a * k, "c", fam=BIG)

def sc_life(cr, lt, a, b):
    text(cr, "WHAT THE SPREADSHEET CAN'T SHOW", W / 2, 200, 60, WHITE, a, "c", fam=BIG)
    cols = [(ALEX, "RENTING BUYS", ["Flexibility to move", "No surprise repair bills", "Less money tied up"], 0),
            (SAM, "OWNING BUYS", ["Stability, no rent hikes", "Freedom to renovate", "Same school, same street"], 1)]
    for ci, (col, head, items, li) in enumerate(cols):
        k = ease((lt - kt(b, li, "") ) / 0.6)
        x = 250 + ci * 740
        card(cr, x, 260 + 30 * (1 - k), 680, 420, PANEL, a * k)
        text(cr, head, x + 40, 330 + 30 * (1 - k), 52, col, a * k, fam=BIG)
        for i, s in enumerate(items):
            text(cr, "– " + s, x + 40, 410 + i * 70 + 30 * (1 - k), 34, WHITE, a * k)
    k = ease((lt - kt(b, 2, "close in money")) / 0.6)
    if k > 0: text(cr, "Close in money?  Pick what fits your life.", W / 2, 760, 38, GOLD, a * k, "c", fam=BIG)

SCORE = [("Base case", "base", "OWNER", "after year 11"), ("4% mortgage rate", "rate4", "OWNER", "by a lot"),
         ("Home grows only 2%", "appr2", "OWNER", "barely, after year 26"), ("Renter spends the difference", "spend", "OWNER", "by a lot"),
         ("Sell after 5 years", None, "RENTER", "+$24K")]
def sc_score(cr, lt, a, b):
    text(cr, "THE SCOREBOARD", W / 2, 190, 64, WHITE, a, "c", fam=BIG)
    hdr_y = 250
    for x, s in ((300, "SCENARIO"), (1000, "RENTER"), (1230, "OWNER"), (1470, "WINNER")):
        text(cr, s, x, hdr_y, 24, MUTED, a)
    trig = [kt(b, 0, "Base case"), kt(b, 0, "Lower interest"), kt(b, 0, "Slow home"), kt(b, 1, "Renter spends"), kt(b, 1, "moving")]
    for i, (nm, key, win, note) in enumerate(SCORE):
        k = ease((lt - trig[i]) / 0.5); y = 280 + i * 100
        if k <= 0: continue
        card(cr, 270, y + 20 * (1 - k), 1500, 84, PANEL, a * k, 16)
        text(cr, nm, 300, y + 54 + 20 * (1 - k), 34, WHITE, a * k)
        if key:
            s = SERS[key][30]; r, o = s["renter"], s["owner"]
        else:
            r, o = SER[5]["renter"], SER[5]["owner"]
        text(cr, money(r), 1000, y + 54 + 20 * (1 - k), 36, ALEX, a * k, fam=BIG)
        text(cr, money(o), 1230, y + 54 + 20 * (1 - k), 36, SAM, a * k, fam=BIG)
        col = SAM if win == "OWNER" else ALEX
        text(cr, win, 1470, y + 48 + 20 * (1 - k), 34, col, a * k, fam=BIG)
        text(cr, note, 1470, y + 76 + 20 * (1 - k), 20, MUTED, a * k, bold=False)

def sc_check(cr, lt, a, b):
    text(cr, "SO... SHOULD YOU BUY OR RENT?", W / 2, 200, 60, WHITE, a, "c", fam=BIG)
    cols = [(SAM, "BUY IF", ["You'll stay 10+ years", "You get a decent rate", "You can handle repairs"], 0),
            (ALEX, "RENT IF", ["You might move soon", "Buying would stretch you", "You'll invest every month"], 1)]
    for ci, (col, head, items, li) in enumerate(cols):
        x = 250 + ci * 740
        k = ease((lt - kt(b, li, "")) / 0.6)
        card(cr, x, 250 + 30 * (1 - k), 680, 380, PANEL, a * k)
        text(cr, head, x + 40, 320 + 30 * (1 - k), 56, col, a * k, fam=BIG)
        for i, s in enumerate(items):
            kk = ease((lt - kt(b, li, "") - 0.8 - i * 1.2) / 0.5)
            text(cr, "– " + s, x + 40, 400 + i * 70 + 30 * (1 - k), 34, WHITE, a * kk)
    k = ease((lt - kt(b, 2, "invests the difference")) / 0.6)
    if k > 0:
        card(cr, 250, 680 - 20 * (1 - k), 1420, 90, GOLD, a * k, 45)
        text(cr, "THE REAL WINNER: WHOEVER INVESTS THE DIFFERENCE", W / 2, 740 - 20 * (1 - k), 40, BG, a * k, "c", fam=BIG)

def sc_cta(cr, lt, a, b):
    k = ease(lt / 0.6)
    card(cr, W / 2 - 520, 190, 1040, 90, (0.9, 0.35, 0.35), a * k, 45)
    text(cr, "NEXT EPISODE: A MARKET CRASH IN YEAR 3", W / 2, 250, 44, WHITE, a * k, "c", fam=BIG)
    k1 = ease((lt - kt(b, 1, "Which path")) / 0.6)
    text(cr, "WHICH PATH ARE YOU ON?", W / 2, 400, 100, WHITE, a * k1, "c", fam=BIG)
    for i, (s, col) in enumerate((("RENT", ALEX), ("BUY", SAM))):
        kk = ease((lt - kt(b, 1, "Rent or") - i * 0.3) / 0.5)
        x = 620 + i * 380
        card(cr, x, 450, 300, 120, col, a * kk, 26)
        text(cr, s, x + 150, 535, 72, BG, a * kk, "c", fam=BIG)
    text(cr, "Comment your answer – and the next decision we should split", W / 2, 640, 32, MUTED, a * k1, "c", bold=False)
    k2 = ease((lt - kt(b, 2, "simplified")) / 0.6)
    text(cr, "Simplified simulation with constant average returns. Real markets go up and down. Not financial advice.", W / 2, 720, 24, MUTED, a * k2, "c", bold=False)

SCENES = {
    "hook": sc_hook, "hosts": sc_hosts, "rules": sc_rules, "day1": sc_day1, "day1b": sc_day1b,
    "monthly": sc_monthly, "monthly2": sc_monthly2, "monthly3": sc_monthly3,
    "unrecov": sc_unrecov, "unrecov2": sc_unrecov2,
    "chart0": chart_scene(0, 0, chips=True), "chart5": chart_scene(0, 5), "chart10": chart_scene(5, 10),
    "chart10b": chart_scene(10, 12, cross=True), "chart20": chart_scene(12, 20), "chart30": chart_scene(20, 30),
    "whyflip": sc_whyflip,
    "w_rate": whatif(1, "4% MORTGAGE RATE", "instead of 6.5%  ·  payment ~$1,530/mo", "rate4"),
    "w_appr": whatif(2, "HOME GROWS ONLY 2%", "instead of 3.5% a year", "appr2"),
    "w_spend": whatif(3, "RENTER SPENDS THE DIFFERENCE", "nothing invested monthly", "spend"),
    "w_move": sc_wmove, "life": sc_life, "score": sc_score, "check": sc_check, "cta": sc_cta,
}


MAIN_MODE = True
if __name__ == "__main__":
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    mode = sys.argv[1]
    if mode == "stills":
        for tt in [float(x) for x in sys.argv[2:]]:
            frame(int(tt * FPS), surf); surf.write_to_png(f"still_{tt:06.1f}.png")
        sys.exit()
    if mode == "seg":
        f0, f1, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fi in range(f0, f1):
            frame(fi, surf); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
            if fi % 600 == 0: print(fi, "/", f1, flush=True)
        ff.stdin.close(); ff.wait(); print("done", out)
