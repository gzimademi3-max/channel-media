"""Gemeinsamer Rahmen fuer Raten-Formate mit 3 Runden (Spot-It-Prinzip, Nutzer 23.12.2026):
Aufgabe ab Bild 1 klar, jede Runde neue Frage, Timer, Aufloesung kurz, harter Schnitt nach dem Ergebnis.
Genutzt von wim_menge (Which Is More), missing (Brain Weather), piece (Two Paths), plinko (Pick A Marble)."""
import math, random
import cv2, numpy as np
import glowkit as K
from glowkit import W, H, FPS, C

WT, GR, RED = (255, 255, 255), (110, 255, 160), (255, 70, 80)
REVEAL = (.9, .9, 1.4); END = 1.25          # wie Spot It: Aufloesung nach Runde 1 und 2 nur 0.9 s, Schluss kurz


def palette(pals, n, ep=None):
    if ep is not None: K.merke(ep)
    return pals[K.farbe(n, len(pals))]


def dots(f, ri, ac, y=132):
    for i in range(3):
        x = W // 2 + (i - 1) * 84
        cv2.circle(f, (x, y), 20, ac if i <= ri else (55, 50, 70), -1, cv2.LINE_AA); cv2.circle(f, (x, y), 22, (0, 0, 0), 4, cv2.LINE_AA)


def timer(f, left, total, ac, y=352):
    p = max(0.0, left / total); hot = left < 1.6; col = RED if hot else ac
    cv2.line(f, (110, y), (830, y), (0, 0, 0), 50, cv2.LINE_AA); cv2.line(f, (110, y), (830, y), (70, 60, 95), 36, cv2.LINE_AA)
    cv2.line(f, (110, y), (110 + int(720 * p), y), col, 36, cv2.LINE_AA)
    K.put(f, str(max(1, math.ceil(left))), 170, col, y, 9, 1, 1 + .22 * max(0, (left % 1) - .7) / .3, cx=950)


def header(f, s, u=9.0, ri=0, y=228, size=104):
    K.put(f, s, size, WT, y, 8, 1, 1 + (.12 * math.exp(-u * 8) if ri else 0))


def answer(f, big, small, q, ac=GR):
    K.put(f, big, 150, ac, 262, 9, q, .7 + .3 * q)
    if small: K.put(f, small, 76, WT, 388, 6, q)


def endcard(f, q, ac):
    K.put(f, "HOW MANY RIGHT?", 140, WT, 260, 9, q, .8 + .2 * q); K.put(f, "1/3   2/3   3/3", 110, ac, 410, 7, q)


class Confetti:
    def __init__(self, seed, times, ac, cx=W / 2, cy=960):
        rg = random.Random(seed); self.p = []
        for k, t0 in enumerate(times):
            for j in range(70):
                a = rg.uniform(0, math.tau); sp = rg.uniform(250, 1000)
                self.p.append((t0, cx, cy, sp * math.cos(a), sp * math.sin(a) - 200, [ac, WT, GR][j % 3], rg.uniform(.6, 1.1)))

    def draw(self, f, t, cx=None, cy=None):
        for t0, px, py, vx, vy, c, life in self.p:
            z = (t - t0) / life
            if 0 <= z < 1:
                dt = t - t0; x0 = cx if cx is not None else px; y0 = cy if cy is not None else py
                cv2.circle(f, (int((x0 + vx * dt) * 16), int((y0 + vy * dt + 700 * dt * dt) * 16)), int(10 * (1 - .6 * z) * 16), c, -1, cv2.LINE_AA, 4)


def glow(f, x, y, r, col):
    g = np.zeros((H // 8, W // 8, 3), np.uint8); cv2.circle(g, (int(x / 8), int(y / 8)), max(1, int(r / 8)), K.ints(v * .9 for v in col), -1)
    return cv2.add(f, cv2.resize(cv2.GaussianBlur(g, (0, 0), 10), (W, H)))


def round_audio(S, rounds, key="tr"):
    """Groove waehrend der Frage, Ticken, Schlag bei der Aufloesung, kurze Fanfare"""
    for ri, r in enumerate(rounds):
        S.groove(r["start"], r[key], [108, 122, 138][ri], .85)
        se = r[key] - r["ask"]
        for k in range(int(se)):
            hot = se - k < 2.5; S.bell(r["ask"] + k, 1175 if hot else 784, .16, .17 if hot else .1); S.bell(r["ask"] + k + .5, 587, .08, .05)
        if ri:
            for k in range(9): S.bell(r["start"] + k * .045, K.note(k), .12, .07, (k - 4) / 6)
        S.thump(r[key], .55); S.hat(r[key], .08, .16)
        for m, z in enumerate((0, 2, 4, 5, 7)): S.bell(r[key] + .25 + m * .06, K.note(z + 3 + ri), 1.0, .2, (m - 2) / 3)


def tile(s, col=(250, 250, 255)):
    """glaenzende Taste wie bei Spot It, eingefaerbt"""
    q = 3; S = s * q
    def rr(x0, y0, x1, y1, r):
        m = np.zeros((S, S), np.uint8); cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
        for x in (x0 + r, x1 - r):
            for y in (y0 + r, y1 - r): cv2.circle(m, (x, y), r, 255, -1)
        return m
    a = S // 30; m = rr(0, 0, S - 1, S - 1, int(S * .2)); inn = rr(a, a, S - 1 - a, S - 1 - int(a * 2.6), int(S * .175)).astype(np.float32) / 255; yy = np.linspace(0, 1, S)[:, None]
    c = np.array(col, np.float32) / 255
    v = np.repeat(255 - 24 * yy, S, 1) * inn + np.repeat(214 - 66 * yy, S, 1) * (1 - inn)
    im = np.dstack([v * c[0], v * c[1], v * c[2], m]).clip(0, 255).astype(np.uint8); return cv2.resize(im, (s, s), interpolation=cv2.INTER_AREA)


def titles(heads, tails, n, shift=0):
    """grosser Titelvorrat aus Kopf x Zusatz, Reihenfolge fest je Folge"""
    allt = [h if not t else f"{h} {t}" for t in tails for h in heads]
    rnd = random.Random(4242); rnd.shuffle(allt); return allt[(n * 7 + shift) % len(allt)]
