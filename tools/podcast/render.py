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
        text(cr, f"CROSSOVER ≈ YEAR {math.ceil(crossy - 0.01):.0f}", px - 30, py + 85, 40, (1, 0.85, 0.3), a * cross_k, "r", fam=BIG)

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

#__MAIN__
if __name__ == "__main__":
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for tt in [float(x) for x in sys.argv[2:]]:
            frame(int(tt * FPS), surf); surf.write_to_png(f"still_{tt:06.1f}.png")
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", "voice.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "probe_rent_vs_buy.mp4"], stdin=subprocess.PIPE)
    for fi in range(NF):
        frame(fi, surf); surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
        if fi % 300 == 0: print(fi, "/", NF, flush=True)
    ff.stdin.close(); ff.wait(); print("done")
