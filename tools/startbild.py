"""Eigenes Startbild pro Folge (Test, Auftrag Gzim 31.12.2026: «das Startbild muss anders aussehen», Kanaele mit 0-Aufrufe-Aussetzern, Spot It nie).
Nur das Aussehen: Hintergrund mit Muster, Titelworte, Plaetze von Nico und Otto, Ringfarbe, Rahmen, Anordnung. Spiel, Takt, Laenge und Physik bleiben gleich.
Neue Folge = neuer Eintrag in LOOK. Ohne Eintrag sieht alles aus wie bisher."""
import math
import cv2, numpy as np
from glowkit import W, H
Wt = (255, 255, 255); Y = (255, 225, 80)
# bg = (innen, aussen, Musterfarbe), m = Muster, tausch = Otto links, text = {alter Titel: (neuer, Farbe)}
PW = "WHICH PIECE FITS?"; C1, C2 = "PICK A COLOR", "MOST BALLS WINS"; L1, L2 = "PICK A COUNTRY!", "WHO TAKES THE MAP?"
LOOK = {
    ("brainweather", 51): dict(bg=((255, 128, 66), (196, 44, 30), (255, 168, 90)), m="strahlen", rahmen=(255, 225, 80), text={}),
    ("brainweather", 52): dict(bg=((128, 70, 214), (52, 18, 112), (156, 104, 236)), m="punkte", tausch=1, oben=1, rahmen=(255, 255, 255), text={PW: ("A OR B?", Y)}),
    ("brainweather", 53): dict(bg=((40, 190, 176), (6, 92, 104), (96, 220, 200)), m="streifen", rahmen=(255, 96, 150), text={PW: ("FILL THE GAP!", Wt)}),
    ("brainweather", 54): dict(bg=((74, 160, 66), (16, 70, 34), (120, 194, 84)), m="karo", tausch=1, oben=1, rahmen=(255, 146, 40), text={PW: ("WHAT'S MISSING?", Y)}),
    ("bounce", 43): dict(bg=((255, 190, 60), (232, 112, 20), (255, 214, 110)), m="strahlen", tausch=1, scheibe=(30, 18, 52), ring=(255, 246, 214), text={C1: ("GREEN OR PINK?", Wt), C2: ("MOST BALLS WINS", (150, 255, 214))}),
    ("bounce", 47): dict(bg=((40, 168, 220), (8, 70, 140), (96, 204, 244)), m="punkte", scheibe=(8, 22, 44), ring=(255, 120, 90), text={C1: ("YELLOW OR PURPLE?", Wt), C2: ("PICK ONE NOW", Y)}),
    ("bounce", 48): dict(bg=((150, 92, 232), (62, 24, 130), (178, 128, 246)), m="streifen", tausch=1, scheibe=(20, 12, 44), ring=(255, 225, 80), text={C1: ("RED OR BLUE?", Wt), C2: ("WHO FILLS IT?", Y)}),
    ("bounce", 49): dict(bg=((250, 112, 96), (160, 32, 52), (255, 150, 126)), m="wellen", scheibe=(38, 10, 24), ring=(190, 255, 236), text={C1: ("GREEN OR PINK?", Y), C2: ("YOUR CALL!", Wt)}),
    ("kingdom", 40): dict(bg=((38, 176, 160), (6, 84, 92), (84, 206, 186)), m="wellen", tausch=1, text={L1: ("COLOMBIA OR PARAGUAY?", Wt), L2: ("PICK ONE!", Y)}),
    ("kingdom", 41): dict(bg=((120, 84, 226), (46, 22, 116), (146, 116, 244)), m="karo", text={L1: ("WHO WINS THE MAP?", Y), L2: ("BOLIVIA OR CHILE", Wt)}),
    ("kingdom", 42): dict(bg=((236, 84, 120), (134, 20, 66), (250, 124, 150)), m="strahlen", tausch=1, text={L1: ("VENEZUELA OR BRAZIL?", Wt), L2: ("CHOOSE YOUR SIDE", Y)}),
    ("kingdom", 43): dict(bg=((250, 150, 60), (180, 66, 16), (255, 184, 104)), m="punkte", text={L1: ("CHOOSE YOUR SIDE!", Wt), L2: ("BOLIVIA OR ARGENTINA", Y)}),
    ("kingdom", 44): dict(bg=((120, 96, 82), (48, 34, 32), (146, 122, 104)), m="streifen", tausch=1, text={L1: ("BRAZIL OR PARAGUAY?", Y), L2: ("WHO TAKES IT ALL?", Wt)}),
    ("kingdom", 45): dict(bg=((64, 140, 240), (14, 48, 136), (110, 174, 255)), m="wellen", text={L1: ("WHICH SIDE WINS?", Y), L2: ("PERU OR BOLIVIA", Wt)}),
}
look = lambda ch, n: LOOK.get((ch, n))


def grund(l):
    """ganzes Bild 1080x1920: Verlauf plus ruhiges Muster"""
    a, b, c = (np.array(x, np.float32) for x in l["bg"]); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.clip(np.hypot(xx - W / 2, yy - 760) / 1250, 0, 1)[..., None]; f = a * (1 - d) + b * d; m = np.zeros((H, W), np.uint8); k = l["m"]
    if k == "strahlen": m[np.sin(np.arctan2(yy - 760, xx - W / 2) * 12) > 0] = 255
    elif k == "punkte":
        for i, y in enumerate(range(0, H + 90, 90)):
            for x in range(45 * (i % 2), W + 90, 90): cv2.circle(m, (x, y), 20, 255, -1, cv2.LINE_AA)
    elif k == "streifen": m[((xx + yy) % 150) < 75] = 255
    elif k == "karo": m[(xx // 135 + yy // 135) % 2 == 0] = 255
    elif k == "wellen": m[((yy + 22 * np.sin(xx / 60)) % 110) < 42] = 255
    m = cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32)[..., None] / 255 * .34 * (1 - .45 * d); return np.clip(f * (1 - m) + c * m, 0, 255).astype(np.uint8)


def anwenden(T, l):
    """T = teamfiguren.Video, nach dem Drehbuch: Hintergrund aussen und im verkleinerten Spiel nahtlos gleich"""
    v = T.v; g = grund(l); T.fest = True; T.grund = g; v.bg = cv2.resize(g[T.oy:T.oy + T.h, T.x:T.x + T.w], (W, H), interpolation=cv2.INTER_CUBIC)
    if "scheibe" in l:
        import bounce_mehr as B
        cv2.circle(v.bg, (B.CX, B.CY), B.RG + 8, l["scheibe"], -1, cv2.LINE_AA); v.ring = l["ring"]
    if "rahmen" in l: v.rahmen[..., :3] = l["rahmen"]
    if l.get("tausch"):
        T.ort = dict(nico=(810, T.ort["nico"][1]), otto=(290, T.ort["otto"][1]))
        if hasattr(v, "own0"): v.links = 1 - v.links                                # Kingdom: Nicos Zahl bleibt ueber Nico
