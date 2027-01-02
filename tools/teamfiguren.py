"""Nico und Otto spielen in allen Spiel-Shorts mit (Nutzer 26.12.2026, 11:09: «das sieht super aus, bau das überall ein, nur Spot It läuft so weiter, ab heute»).
Das Spiel laeuft verkleinert oben, die Figuren stehen darunter und reagieren auf den ECHTEN Ablauf: Tipp am Anfang, Fuehrungswechsel, Ausscheiden, Ergebnis.
Regeln: Spiel ab Bild 1, hoechstens 3 Woerter pro Satz, Loesung nie vor der Aufloesung. Nur echte Laender.
Vorschau: python3 tools/teamfiguren.py KANAL NUMMER ORDNER [t1,t2,...]"""
import functools, glob, hashlib, math, os, random, sys, types
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import glowkit as K, startbild as SB
from glowkit import W, H, FPS
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/team/")
MODUL = dict(pixelcut="pixelcut_viel", trackball="kugel_folgen", country="country_doppel", kingdom="kingdom_karte", bounce="bounce_mehr", marble="marble_faecher", brainweather="missing")
DUELL = range(25, 10 ** 6); MARBLE2 = {18}; TEIL = range(39, 10 ** 6); RENNEN = {19}; BILD = {20}; WEICHE = range(21, 31); FELD = range(31, 10 ** 6); LAND2 = range(12, 10 ** 6); BALL2 = range(18, 10 ** 6)                                                                 # Kingdom ab 25 nur noch Duelle (Ja von Gzim 27.12. 13:48; Test 59,3 % angesehen). MARBLE2 und TEIL sind noch Tests: nicht ausweiten ohne Ja
modul = lambda ch, n: "marble_farben" if ch == "marble" and n in FELD else "kingdom_duell" if ch == "kingdom" and n in DUELL else "marble_weiche" if ch == "marble" and n in WEICHE else "marble_bild" if ch == "marble" and n in BILD else "marble_rennen" if ch == "marble" and n in RENNEN else "marble_duell" if ch == "marble" and n in MARBLE2 else "teil_passt" if ch == "brainweather" and n in TEIL else "country_duell" if ch == "country" and n in LAND2 else "kugel_ab" if ch == "trackball" and n in BALL2 else MODUL[ch]
basis = lambda ch, n: 2 * n if ch == "kingdom" and n not in DUELL else n                      # Kingdom: nur die Karte mit echten Laendern (gerade Nummern)
ORT = dict(nico=(270, 1092), otto=(790, 1152)); KOPF = dict(nico=1360, otto=1315); RAND = dict(nico=(255, 191, 26), otto=(96, 72, 176))

# ---------------- Stimme (Kokoro, gratis). Fertige Saetze liegen in assets/team/stimme, das Modell wird nur fuer neue Saetze geholt
STIMME = dict(nico=("af_sky", 1.13, 1.12), otto=("am_onyx", .94, 1.0)); _k = None
def stimme(w, text):
    """Seit 27.12.2026 (Gzim: «klarer und motivierter, sie klingen so depri»): Gemini-Stimmen Leda (Nico) und Fenrir (Otto) in assets/team/stimme_neu. Neue Saetze: ki/stimme + Workflow «Gemini-Stimme»; Kokoro nur als Notbehelf"""
    import soundfile as sf
    f = A + "stimme_neu/" + w + "_" + hashlib.md5(text.encode()).hexdigest()[:12] + ".ogg"
    if os.path.exists(f): return sf.read(f)[0]
    print("ACHTUNG alte Stimme:", w, text, file=sys.stderr)
    f = A + "stimme/" + w + "_" + hashlib.md5(text.encode()).hexdigest()[:12] + ".ogg"
    if not os.path.exists(f):
        global _k
        if _k is None:
            import subprocess
            try: from kokoro_onnx import Kokoro
            except ImportError: subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "kokoro-onnx"], check=True); from kokoro_onnx import Kokoro
            d = "/home/claude/block/"; os.makedirs(d, exist_ok=True)
            for x in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
                if not os.path.exists(d + x): subprocess.run(["curl", "-sfL", "-o", d + x + ".t", "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/" + x], check=True); os.replace(d + x + ".t", d + x)
            _k = Kokoro(d + "kokoro-v1.0.onnx", d + "voices-v1.0.bin")
        v, p, sp = STIMME[w]; s, _ = _k.create(text, voice=v, speed=sp / p, lang="en-us"); s = np.interp(np.arange(0, len(s) - 1, p), np.arange(len(s)), s); i = np.nonzero(np.abs(s) > .012)[0]; s = s[max(0, i[0] - 300):i[-1] + 700]; sf.write(f, s / np.abs(s).max() * .8, 24000)
    return sf.read(f)[0]


@functools.lru_cache(None)
def bild(w, m, a, o):
    p = f"{A}s/{w}_{m}_{a}_{o}.png"
    if not os.path.exists(p): return None
    i = cv2.imread(p, -1).astype(np.float32); al = i[..., 3:] / 255; return np.dstack([i[..., 2::-1] * al, al * 255])


@functools.lru_cache(None)
def blase(w, text):
    ft = ImageFont.truetype(A + "LilitaOne.ttf", 54 if len(text) < 14 else 46); q = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), text, font=ft); bw, bh = q[2] - q[0] + 56, 82
    im = Image.new("RGBA", (bw + 8, bh + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = bw // 2 + 4; d.polygon([(cx - 20, bh - 2), (cx + 20, bh - 2), (cx, bh + 28)], fill=(255, 255, 255, 255)); d.rounded_rectangle((3, 3, bw + 4, bh + 3), 28, fill=(255, 255, 255, 255), outline=RAND[w] + (255,), width=6); d.text((cx, bh / 2 + 3), text, font=ft, fill=(27, 27, 47, 255), anchor="mm"); return np.asarray(im)


# ---------------- Drehbuch: Liste (Zeit, wer, Text oder None, Stimmung, Halten)
def wette(rg, opt, win, lead, ende, raus=None, ruf=str.title):
    """Beide tippen auf eine Seite. opt = Namen, lead(t) = Index der Fuehrung oder None, raus(i) = Zeit des Ausscheidens"""
    i = list(range(len(opt))); z = rg.random(); a = win if z < .38 else None; b = win if .38 <= z < .76 else None
    if a is None: a = rg.choice([x for x in i if x != win and x != b])
    if b is None: b = rg.choice([x for x in i if x not in (win, a)] or [x for x in i if x != a])
    E = [(0.0, "nico", opt[a] + "!", "rat", 1.5), (1.0, "otto", opt[b] + ".", "stolz", 1.6)]; pick = dict(nico=a, otto=b); neu = False; letzt = 3.0; alt = lead(2.6); go = ["Go go go!", "Come on!", "Yes, yes!"]; ach = ["Hey!", "Oh no!", "Wait, what?!"]; rg.shuffle(go); rg.shuffle(ach); ob = ["Of course.", "Too easy.", "I told you."]; rg.shuffle(ob); q = 2.8; tot = set()
    while q < ende - 1.9:
        q += 1 / 15
        if raus:
            for w in ("nico", "otto"):
                r = raus(pick[w])
                if w not in tot and r and q >= r:
                    if q - letzt < 1.3: break
                    tot.add(w); letzt = q
                    if w == "otto": E.append((q, "otto", "Impossible.", "schock", 1.6)); E.append((q + .9, "nico", "Ha ha!", "jubel", 1.4))
                    else:
                        E.append((q, "nico", "My country!", "schock", 1.3)); L = lead(q + .1)
                        if q < ende - 5 and L is not None and L != pick["otto"]: pick["nico"] = L; neu = True; tot.discard("nico"); E += [(q + 1.5, "nico", opt[L] + "!", "rat", 1.3), (q + 2.5, "otto", "Cheater.", "skeptisch", 1.5)]; letzt = q + 3
        l = lead(q)
        if l is None or l == alt: continue
        if q - letzt < 2.3: continue
        w = next((w for w in ("nico", "otto") if pick[w] == l and w not in tot), None); v = next((w for w in ("nico", "otto") if pick[w] == alt and w not in tot), None); alt = l
        if w == "nico" and go: E.append((q, w, go.pop(), "jubel", 1.5)); letzt = q
        elif w == "otto" and ob: E.append((q, w, ob.pop(), "stolz", 1.5)); letzt = q
        elif v == "nico" and ach: E.append((q, v, ach.pop(), "schock", 1.4)); letzt = q
        elif v == "otto": E.append((q, v, None, "skeptisch", 1.5)); letzt = q
    if pick["nico"] == win: E += [(ende + .02, "nico", "I won!", "jubel", 9), (ende + .75, "otto", "Cheater." if neu else "Lucky.", "skeptisch", 9)]
    elif pick["otto"] == win: E += [(ende + .02, "otto", "Told you.", "stolz", 9), (ende + .02, "nico", None, "traurig", 9), (ende + .85, "nico", "Again!", "rat", 9)]
    else: E += [(ende + .02, "nico", "What?!", "schock", 9), (ende + .02, "otto", None, "schock", 9), (ende + .7, "otto", "Impossible.", "schock", 9)]
    return E


def d_pixelcut(v, rg):
    import pixelcut_viel as P, pixelcut_glow as G
    nm = v.name.replace("_", " "); F = [x for x in ("A potato?!", "A sandwich?!", "My grandma?!", "A sock?!", "A dinosaur?!", "Spaghetti?!", "A toilet?!", "A robot?!", "Cheese?!", "A banana?!", "My teacher?!", "A shoe?!")]; f = rg.sample(F, 3); o = rg.sample(["Nope.", "No.", "Not even close.", "Really?", "Try again."], 3)
    E = [(0.0, "otto", "Watch closely.", "stolz", 1.5)]
    for t, a, b in zip((2.0, 5.3, 8.7), f, o): E += [(t, "nico", a, "rat", 1.5), (t + 1.15, "otto", b, "skeptisch", 1.5)]
    ant = G.NAME.get(v.name, "A " + nm.upper()).capitalize(); return E + [(11.3, "nico", "Wait, wait!", "rat", 1.2), (P.TR + .15, "nico", ant + "!", "schock", 9), (P.TR + .15, "otto", None, "stolz", 9)]


def d_trackball(v, rg):
    r = v.R; z = [x["num"][x["z"]] for x in r]; f = rg.choice([k for k in range(1, r[1]["nb"] + 1) if k != z[1]])
    ab = hasattr(v, "ab"); fa = "It's " + "AB"[int(r[1]["num"][r[1]["z"]] == 1)] + "!" if ab else f"Number {f}!"
    if getattr(v, "kurz", 0): return [(0.0, "otto", "Follow the red!", "stolz", 1.3), (r[0]["move"] + 1.0, "nico", "Easy!", "jubel", 1.4), (r[0]["ask"] + .1, "nico", "I know it!", "rat", 1.1), (r[0]["tr"] + .05, "nico", "Yes!", "jubel", .9), (r[1]["move"] + 1.2, "nico", "Whoa!", "schock", 1.8), (r[1]["ask"] + .1, "nico", fa, "rat", 1.1), (r[1]["ask"] + .5, "otto", None, "skeptisch", .7), (r[1]["tr"] + .05, "nico", "What?!", "schock", .9), (r[1]["tr"] + .05, "otto", None, "stolz", .9),
        (r[2]["move"] + 1.3, "nico", "I'm dizzy!", "schock", 2.2), (r[2]["ask"] + .1, "otto", "Which one?", "skeptisch", 1.3), (r[2]["ask"] + .5, "nico", None, "traurig", .9), (r[2]["tr"] + .1, "otto", "Did you see?", "stolz", 9), (r[2]["tr"] + .1, "nico", None, "schock", 9)]
    return [(0.0, "otto", "Follow the red!", "stolz", 1.3), (r[0]["move"] + 1.0, "nico", "Easy!", "jubel", 1.4), (r[0]["ask"] + .2, "nico", "I know it!", "rat", 1.5), (r[0]["tr"] + .05, "nico", "Yes!", "jubel", 1.2), (r[1]["move"] + 1.2, "nico", "Whoa!", "schock", 1.8), (r[1]["ask"] + .1, "nico", fa, "rat", 1.6), (r[1]["ask"] + 1.0, "otto", "Sure?", "skeptisch", .9), (r[1]["tr"] + .05, "nico", "What?!", "schock", 1.2), (r[1]["tr"] + .05, "otto", None, "stolz", 1.2),
            (r[2]["move"] + 1.3, "nico", "I'm dizzy!", "schock", 2.2), (r[2]["ask"] + .1, "otto", "Which one?", "skeptisch", 1.6), (r[2]["ask"] + .5, "nico", None, "traurig", 1.4), (r[2]["tr"] + .1, "otto", "Did you see?", "stolz", 9), (r[2]["tr"] + .1, "nico", None, "schock", 9)]


def d_brainweather(v, rg):
    if hasattr(v, "R"):                                                         # Welches Teil passt: Nico und Otto waehlen verschieden, Nico hat 1 oder 2 von 3
        g = [r["gut"] for r in v.R]; ok = rg.choice([o for o in ([True, False, True], [True, False, False], [False, True, True], [True, True, False]) if len({x if y else 1 - x for x, y in zip(g, o)}) > 1]); E = []; J = rg.sample(["Yes!", "Easy!", "I knew it!"], 3); S = ["What?!", "Oh no!"]
        for i, r in enumerate(v.R):
            a = r["gut"] if ok[i] else 1 - r["gut"]; E += [(r["start"] + (.0 if i == 0 else .12), "nico", f"Piece {'AB'[a]}!", "rat", 1.3), (r["start"] + 1.15, "otto", f"{'AB'[1 - a]}.", "stolz", 1.4)]
            if ok[i]: E += [(r["tr"] + .25, "nico", J[i], "jubel", .85 if i < 2 else 9), (r["tr"] + .25, "otto", None, "skeptisch", .85 if i < 2 else 9)]
            else: E += [(r["tr"] + .2, "nico", S.pop(), "schock", .9 if i < 2 else 9), (r["tr"] + .25, "otto", None, "stolz", .85 if i < 2 else 9)]
        return E
    r = v.rounds; return [(0.0, "otto", "Look closely!", "stolz", 1.4), (r[0]["ask"] + .3, "nico", "Easy!", "jubel", 1.5), (r[0]["tr"] + .1, "nico", "I knew it!", "jubel", 1.1), (r[1]["start"] + .4, "otto", "Eight now.", "stolz", 1.4), (r[1]["ask"] + .3, "nico", "Uhhh...", "traurig", 1.8), (r[1]["ask"] + 1.8, "otto", "Tick tock.", "skeptisch", 1.6), (r[1]["tr"] + .1, "nico", "Oh no!", "schock", 1.1),
                              (r[2]["start"] + .4, "otto", "Twelve now.", "stolz", 1.4), (r[2]["ask"] + .3, "nico", "I forgot!", "schock", 1.8), (r[2]["ask"] + 2.0, "otto", "And you?", "skeptisch", 1.8), (r[2]["tr"] + .15, "nico", "That one!", "rat", 9), (r[2]["tr"] + .15, "otto", None, "stolz", 9)]


def erst(z):
    """Fuehrung oder None bei Gleichstand"""
    o = np.sort(z)[::-1]; return int(np.argmax(z)) if len(o) < 2 or o[0] > o[1] else None


def d_country(v, rg):
    import country_doppel as M
    if hasattr(v, "links"): return duell(v, rg)
    return wette(rg, [x[0].title() for x in v.f], v.win, lambda t: erst(v.z[int(t * 30)]), M.END)


def d_kingdom(v, rg):
    import kingdom_karte as M
    if hasattr(v, "win") and hasattr(v, "own0"): return duell(v, rg)
    q = lambda t: v.z[int(np.searchsorted(v.ts, t + 1e-6))]; big = [i for i in range(len(v.N)) if v.N[i] not in ("GUYANA", "SURINAME")]
    def raus(i): k = np.nonzero(v.z[:, i] == 0)[0]; return float(v.ts[k[0] - 1]) + .3 if len(k) else None
    E = wette(rg, [x.title() for x in v.N], v.win, lambda t: erst(q(t)), M.END, raus); return E


def duell(v, rg):
    """2 Laender: Nico nimmt eins, Otto das andere, Saetze haengen am echten Prozentstand. Nicos Zahl steht links ueber Nico"""
    ende = v.end if hasattr(v, "end") else __import__("kingdom_duell").END; mar = hasattr(v, "fe"); ku = hasattr(v, "zahl"); hi, lo = (.56, .44) if mar else (.60, .40) if ku else (.62, .38)
    a = 0 if ku else rg.randrange(2); v.links = a; N = [x.title() for x in v.N]; s = v.z[:, a] / np.maximum(1, v.z.sum(1)); E = [(0.0, "nico", N[a] + "!", "rat", 1.5), (1.0, "otto", N[1 - a] + ".", "stolz", 1.6)]; letzt = 1.6; gut = ["Yes, yes!", "Go go go!", "Come on!"]; ach = ["My color!" if mar else "My country!", "Oh no!", "Hey!"]; ob = ["Of course.", "Too easy."]; st = 0
    for i in range(75, int((ende - 1.6) * 30)):
        q = i / 30
        if q - letzt < 2.2: continue
        if s[i] > hi and st != 1 and gut: E.append((q, "nico", gut.pop(), "jubel", 1.6)); E.append((q + .5, "otto", None, "skeptisch", 1.4)); st = 1; letzt = q
        elif s[i] < lo and st != -1 and ach: E.append((q, "nico", ach.pop(), "schock", 1.6)); E.append((q + 1.1, "otto", ob.pop() if ob else None, "stolz", 1.5)); st = -1; letzt = q + 1.1
        elif abs(s[i] - .5) < .03 and st and abs(s[i] - s[i - 30]) > (.01 if mar else .03): E.append((q, "nico", "Wait, what?!" if st > 0 else "Yes!", "schock" if st > 0 else "jubel", 1.4)); st = 0; letzt = q
    if a == v.win: return E + [(ende + .02, "nico", "I won!", "jubel", 9), (ende + .75, "otto", "Lucky.", "skeptisch", 9)]
    return E + [(ende + .02, "otto", "Told you.", "stolz", 9), (ende + .02, "nico", None, "traurig", 9), (ende + .85, "nico", "Again!", "rat", 9)]


def d_marble(v, rg):
    if hasattr(v, "links"): return duell(v, rg)
    return wette(rg, [x[0].title() for x in v.fb], v.win, lambda t: erst(v.z[min(int(t * 30), v.fe)]), v.end)


def d_bounce(v, rg):
    if v.a == "duo": return wette(rg, [x[0].title() for x in v.paar], v.sieger, lambda t: erst(v.z[int(t * 30)]), v.end)
    zahl = (lambda t: int(v.z[int(t * 30)][0])) if v.a == "drei" else (lambda t: (int(v.cnt[int(t * 30)]) + 1) // 2); hoch = rg.random() < .35
    a = rg.choice((400, 500, 1000)) if hoch else rg.choice((10, 20, 30, 50)); b = int(round(v.num * rg.uniform(.75, 1.25) / 10) * 10); E = [(0.0, "nico", f"{a} balls!", "rat", 1.5), (1.1, "otto", f"{b}.", "stolz", 1.6)]; T = np.arange(2.5, v.end - 1, 1 / 30); x = next((t for t in T if zahl(t) > a), None)
    if x: E += [(x, "nico", "Oh no!", "schock", 1.8), (x + 1.2, "otto", "Too low.", "stolz", 1.6)]
    h = next((t for t in T if zahl(t) >= v.num * .5 and (not x or t > x + 3.2)), None)
    if h: E.append((h, "nico", "So many!", "schock" if not hoch else "jubel", 1.8))
    if abs(a - v.num) < abs(b - v.num): return E + [(v.end + .02, "nico", "I won!", "jubel", 9), (v.end + .7, "otto", "Lucky.", "skeptisch", 9)]
    return E + [(v.end + .02, "otto", "Told you.", "stolz", 9), (v.end + .02, "nico", None, "traurig" if not hoch else "schock", 9), (v.end + .8, "nico", "Again!", "rat", 9)]


class Video:
    def __init__(self, ch, n):
        import importlib, inspect
        self.look = SB.look(ch, n); self.ort = dict(ORT); M = importlib.import_module(modul(ch, n)); b = basis(ch, n)
        if hasattr(M, "anordnung"): M.anordnung((self.look or {}).get("oben"))      # immer setzen, sonst bleibt die Anordnung der vorigen Folge haengen
        self.v = M.Video(b, dict(n=b)) if len(inspect.signature(M.Video.__init__).parameters) > 2 else M.Video(b); self.dur = self.v.dur; rg = random.Random(f"{ch}{n}"); E = sorted(globals()["d_" + ch](self.v, rg), key=lambda e: e[0])
        self.s = .74 if ch == "bounce" else .775; self.oy = 20; self.ch = ch; self.L = []; self.M = dict(nico=[], otto=[]); frei = 0.0
        for t, w, text, mood, hold in E:
            if text:
                t = max(t, frei); s = stimme(w, text)
                if t > self.dur - .25: continue
                if t + len(s) / 24000 > self.dur - .02 and t > self.dur - .5: continue
                b = t + len(s) / 24000; e = [float(np.sqrt((s[i:i + 800] ** 2).mean())) for i in range(0, len(s), 800)]; m = max(e); self.L.append(dict(w=w, text=text, a=t, b=b, env=[x / m for x in e], s=s)); frei = b + .06
            self.M[w].append((t, mood, t + hold))
        self.bl = {w: sorted(rg.uniform(.9, self.dur) for _ in range(int(self.dur / 2.6))) for w in ORT}; w, h = int(W * self.s), int(H * self.s); self.w, self.h = w, h; self.x = (W - w) // 2
        a = np.ones((h, w), np.float32); r = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 46, 0, 1); a *= r[None]; a[-70:] *= np.linspace(1, 0, 70)[:, None]; self.al = np.repeat(a[..., None], 3, 2); self.fest = ch not in ("pixelcut", "brainweather")
        if self.look: SB.anwenden(self, self.look)
        elif self.fest: self.grund = self.breit(self.leer())

    def leer(self):
        """Hintergrund ohne Spielfeld: Farbverlauf aus den Ecken des echten Hintergrunds"""
        b = self.v.bg; z = b.copy(); z[380:1560] = 0; o, u = b[60:120].mean((0,)), b[1700:1760].mean((0,)); y = np.clip((np.arange(H) - 90) / 1640, 0, 1)[:, None, None]; m = cv2.GaussianBlur((o[None] * (1 - y) + u[None] * y).astype(np.float32), (0, 0), 25); return np.clip(m * 1.0, 0, 255).astype(np.uint8)

    def breit(self, b): g = cv2.resize(b, (self.w, self.h), interpolation=cv2.INTER_AREA); return cv2.copyMakeBorder(g, self.oy, H - self.oy - self.h, self.x, W - self.x - self.w, cv2.BORDER_REPLICATE)

    def figur(self, f, w, t):
        m, t0 = "idle", 0.0
        for a, k, b in self.M[w]:
            if a <= t < b: m, t0 = k, a
            elif a <= t and b <= t: m, t0 = "idle", b
        env = 0.0
        for l in self.L:
            if l["w"] == w and l["a"] <= t < l["b"]: i = min(int((t - l["a"]) * 30), len(l["env"]) - 1); env = l["env"][i]
        o = 2 if env > .62 else 1 if env > .22 else 0
        if not env and any(x <= t < x + .11 for x in self.bl[w]) and t - t0 > .2 and t > .5: o = 3
        ai = int(t * (7 if m == "jubel" else 4)) % 2; i = bild(w, m, ai, o); i = bild(w, m, 0, o) if i is None else i; u = t - t0; pop = math.exp(-u * 9) * math.cos(u * 26) if u < .8 and t0 > 0 else 0; ph = 0 if w == "nico" else 1.7
        hop = abs(math.sin(t * 9)) * 26 if m == "jubel" else 0; zit = math.sin(t * 70) * 2.2 if m == "schock" and u < .7 else 0; an = math.radians(1.3 * math.sin(t * 2.3 + ph) + (1.6 * env * math.sin(t * 13))); sy = 1 + .05 * pop + .008 * math.sin(t * 4 + ph) + .02 * env; sx = 1 - .04 * pop
        hh, ww = i.shape[:2]; cx, y = self.ort[w]; c, s = math.cos(an), math.sin(an); px, py = ww / 2, hh * .98; M = np.float32([[c * sx, -s * sy, px + zit - c * sx * px + s * sy * py], [s * sx, c * sy, py - hop - s * sx * px - c * sy * py]]); i = cv2.warpAffine(i, M, (ww, hh)); x0 = cx - ww // 2; h2 = min(hh, H - y); a0, a1 = max(0, -x0), min(ww, W - x0); R = f[y:y + h2, x0 + a0:x0 + a1]; q = i[:h2, a0:a1]; R[:] = np.clip(R * (1 - q[..., 3:] / 255) + q[..., :3], 0, 255).astype(np.uint8)

    def frame(self, t):
        put = K.put
        tx = (self.look or {}).get("text", {})
        def ohne(f, s, size, col, cy, *a, **k):
            s, col = tx.get(s, (s, col)); return None if cy > 1580 else put(f, s, size, col, cy, *a, **k)      # Schlusszeilen ganz unten wuerden hinter den Figuren liegen
        K.put = ohne
        try: g = self.v.frame(t)
        finally: K.put = put
        if self.fest: f = self.grund.copy(); g = cv2.resize(g, (self.w, self.h), interpolation=cv2.INTER_AREA); R = f[self.oy:self.oy + self.h, self.x:self.x + self.w]; R[:] = (R * (1 - self.al) + g * self.al).astype(np.uint8)
        else:                                                                    # Hintergrund aendert sich mit: Raender aus dem Bild selbst, einzelne Teilchen am Rand weggefiltert
            g = cv2.resize(g, (self.w, self.h), interpolation=cv2.INTER_AREA); e = np.concatenate([g[:, 2:3], g[:, -3:-2]], 1); e = np.stack([cv2.blur(cv2.medianBlur(np.ascontiguousarray(e[:, k:k + 1]).repeat(3, 1), 151)[:, 1:2], (1, 61)).reshape(-1, 3) for k in (0, 1)], 1).astype(np.uint8)
            z = cv2.resize(e, (self.w, self.h), interpolation=cv2.INTER_LINEAR); z = cv2.copyMakeBorder(z, self.oy, H - self.oy - self.h, self.x, W - self.x - self.w, cv2.BORDER_REPLICATE); f = z; R = f[self.oy:self.oy + self.h, self.x:self.x + self.w]; R[:] = (R * (1 - self.al) + g * self.al).astype(np.uint8)
        for w in ("nico", "otto"): self.figur(f, w, t)
        for l in self.L:
            if l["a"] <= t + 1e-6 < l["b"] + .45 and not any(o["w"] == l["w"] and l["a"] < o["a"] <= t for o in self.L):
                b = blase(l["w"], l["text"]); u = t - l["a"]; z = min(1, .55 + u * 5.5) if t > .1 else 1; z *= 1 + .06 * math.exp(-u * 8); bw = b.shape[1] / 2; K.blit(f, b, min(W - bw - 12, max(bw + 12, self.ort[l["w"]][0])), KOPF[l["w"]] - 52, min(1, (l["b"] + .45 - t) / .12), z)
        return f

    def audio(self, path):
        import soundfile as sf
        self.v.audio(path); o, sr = sf.read(path); o = np.atleast_2d(o.T).T; o = np.repeat(o, 2, 1) if o.shape[1] == 1 else o; v = np.zeros(len(o))
        for l in self.L: s = np.interp(np.arange(int(len(l["s"]) * sr / 24000)) * 24000 / sr, np.arange(len(l["s"])), l["s"]); i = int(l["a"] * sr); s = s[:len(v) - i]; v[i:i + len(s)] += s
        n = int(.09 * sr); e = np.convolve(np.abs(v), np.ones(n) / n, "same"); d = 1 - .6 * np.clip(e / .05, 0, 1); o = o * d[:, None] * .8 + v[:, None] * .95; o = np.tanh(o * 1.05); sf.write(path, o * min(1, .93 / np.abs(o).max()), sr)


TITEL = dict(pixelcut=["Nico Guesses Wrong 3 Times – Can You Do Better? 🔪", "What Is It? Beat Nico Before The Last Cut 🔪", "Nico Has No Idea… Do You? 🤔", "Otto Knows It. Nico Doesn't. You? 🔪", "Guess It Before Nico Does 👀"], trackball=["Nico Lost The Ball In Level 2 – Did You? 👀", "Can You Beat Nico? Follow The Red Ball 🔴", "Nico Got Dizzy In Level 3 😵", "Better Eyes Than Nico? 3 Levels 👁️", "Otto Says Nobody Beats Level 3 ⚡"],
             country=["Nico vs Otto: {A}, {B}, {C} Or {D}? {e}", "Who Do You Trust: Nico Or Otto? {e}", "Nico And Otto Pick A Country – You? {e}", "Pick Your Country Before Nico Does {e}", "{A} vs {B} vs {C} vs {D}: Nico Bets Against Otto {e}"], kingdom=["Nico vs Otto: Which Country Takes The Map? 🌎", "Nico Picks A Country… Will It Survive? 🗺️", "12 Countries, 1 Map – Who Are You Picking? 🌎", "Nico And Otto Bet On South America 🌎", "Did Nico Pick The Wrong Country? 👀"],
             bounce=["Nico vs Otto: Who Is Right? 🏀", "How Many Balls? Beat Nico And Otto 🔢", "Nico's Guess Was Way Off 😂", "1 Ball Becomes How Many? Nico Or Otto 👀", "Guess Better Than Nico 🌀"], marble=["Nico vs Otto: {A}, {B} Or {C}? 🎯", "First Bin To 100 – Nico Or Otto? 🏁", "Nico Picked A Bin. Good Idea? 👀", "Pick {A}, {B} Or {C} Before Nico Does ⏱️", "Otto Is Sure. Nico Too. Who's Right? 🔥"],
             brainweather=["Nico Forgot It… Did You? 🧠", "Better Memory Than Nico? 3 Rounds 🧠", "What's Missing? Beat Nico 👀", "Nico Gives Up In Round 3 – You Too? 🧠", "Can You Remember All 12? Nico Can't 😅"])


def make(ch, ep, out, preview=None):
    import importlib
    n = ep["n"]; M = importlib.import_module(modul(ch, n)); b = basis(ch, n); m = M.make(dict(ep, n=b), out, True); d = {}
    if ch == "country" and n not in LAND2: import country as CO; f = [x[0] for x in M.wahl(b)]; d = dict(zip("ABCD", [x.title() for x in f]), e="".join(CO.emoji(x) for x in f))
    if ch == "marble" and n not in MARBLE2 and n not in RENNEN and n not in BILD and n not in WEICHE and n not in FELD: d = dict(zip("ABC", [M.MM.FARB[i][0].title() for i in M.MM.TRIO[(b * 3 + 1) % len(M.MM.TRIO)]]))
    T = TITEL[ch]
    if ch == "bounce" and M.art(b) == "duo": p = M.paar(b); d = dict(A=p[0][0].title(), B=p[1][0].title()); T = ["Nico vs Otto: {A} Or {B}? 🎨", "Pick {A} Or {B} – Nico Or Otto? 👀", "{A} vs {B}: Who Do You Trust? 🏀", "Nico Bets On A Color… You? 🎨", "{A} Or {B}? Otto Is Sure 😎"]
    k = (n + ep.get("tshift", 0)) % 15                                         # 5 Figuren-Titel, dann 10 Spiel-Titel mit Zusatz: das Google-Programm haelt gleiche Titel innert 3 Tagen fuer «schon da»
    t = (T[k].format(**d) if k < 5 and modul(ch, n) == MODUL[ch] else m["title"].replace(" #shorts", "")[:78].rstrip() + (" | Nico & Otto", " | Nico vs Otto", " | With Nico & Otto")[n // 6 % 3]) + " #shorts"
    if preview is None: K.render(Video(ch, n), out)
    k, _, r = m["description"].partition("\n\n"); return dict(m, title=t[:100], description=f"{k}\n\nWith Nico and Otto, our two 3D cartoon characters.\n\n{r}")


def fuer(ch): return types.SimpleNamespace(make=functools.partial(make, ch), MODUL=MODUL[ch])


if __name__ == "__main__":
    ch, n, d = sys.argv[1], int(sys.argv[2]), sys.argv[3]; v = Video(ch, n); print(ch, n, round(v.dur, 2), [(round(l["a"], 1), l["w"][0], l["text"]) for l in v.L])
    for t in [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else (): cv2.imwrite(f"{d}/{ch}_{t:05.2f}.png", v.frame(min(t, v.dur - .04))[..., ::-1])
    if len(sys.argv) <= 4: K.render(v, f"{d}/{ch}_{n}.mp4")
