"""Spot It Fast – neuer Stil (Probe 19.12.2026): grosse Emojis auf glaenzenden Tasten, wirklich aehnliche Paare (gemessen), Kamerafahrt zur Loesung.
Emojis: Noto Color Emoji (SIL Open Font License)."""
import json, os
import functools, math, random
import cv2, numpy as np
import glowkit as K, spotit as SP
from glowkit import W, H, FPS, C
ROUNDS = [(5, 6, 4.0), (7, 8, 5.0), (8, 10, 6.0)]; REVEAL, END = (.9, .9, 1.7), 1.0; GT, GB, GX = 470, 1500, 34  # 20.12.: Auflösung nach Runde 1+2 nur 0.9 s (Absprung in der Pause); harter Schnitt max ~1.3 s nach dem Ergebnis (Retention-Analyse)
PAL = [((255, 120, 60), (90, 10, 60), (255, 225, 80)), ((40, 130, 255), (40, 10, 110), (255, 230, 90)), ((0, 190, 160), (4, 40, 90), (255, 235, 100)), ((200, 60, 230), (50, 8, 80), (130, 240, 255))]
# zusaetzlich: gleiches Emoji, nur gespiegelt ("schaut in die andere Richtung")
FLIP = ["🐌", "🐟", "🐢", "🦆", "🚗", "🐘", "🦖", "🐬", "🐊", "🐇", "🐎", "🚲", "🦀", "🍌", "🦜", "🐿", "🚀", "🐁", "🦔", "🐓"]
MORE = [("🐭", "🐹"), ("🍅", "🍎"), ("😆", "😁"), ("😙", "😚"), ("🤔", "🤨"), ("🕐", "🕑"), ("🍑", "🍊"), ("🧁", "🍦"), ("🟠", "🟡"), ("🌖", "🌔"), ("🐗", "🐷"), ("😇", "😊"), ("🍐", "🍏"), ("🎃", "🍊"), ("🦁", "🐯"), ("🍫", "🧇")]


@functools.lru_cache(None)
def raw(ch): return np.asarray(SP.emoji(ch, 150))

# A/B «flip» (Viral Radar 20.12.2026): gleiches Emoji, eines ist gespiegelt (1), auf dem Kopf (2) oder gekippt (3)
TURN = ["🐌", "🐟", "🐢", "🦆", "🚗", "🐘", "🐊", "🐇", "🐎", "🚲", "🍌", "🦜", "🚀", "🦔", "🐓", "🍄", "🏠", "🐧", "🍦", "🎸", "🍍", "🪁", "⛵", "🍉", "🧦", "🐙", "🍔", "🔑", "🏆", "☕", "🌵"]
# eigene 5 Farbwelten fuer «flip»: nie gleich wie die benachbarten normalen Folgen (PAL2)
PAL3 = [((240, 240, 250), (40, 60, 90), (255, 190, 60)), ((0, 150, 220), (0, 60, 60), (255, 160, 190)), ((170, 110, 70), (40, 20, 10), (140, 255, 230)), ((230, 40, 70), (20, 10, 60), (160, 240, 255)), ((70, 80, 100), (10, 14, 24), (190, 255, 70))]
SAY = {1: "Looking the other way!", 2: "Upside down!", 3: "Tipped over!"}

PAL2 = PAL + [((255, 90, 120), (80, 10, 50), (255, 240, 120)), ((250, 180, 40), (110, 40, 0), (255, 255, 255)), ((90, 200, 60), (10, 60, 30), (255, 235, 90)), ((110, 90, 255), (25, 10, 100), (120, 255, 210))]
DA = ["HERE IT IS!", "FOUND IT!", "RIGHT HERE!", "THERE IT IS!", "GOT IT?"]; FRAGE = ["Did you find it?", "Were you fast enough?", "Was it easy?", "Did you see it?"]

def em(ch, size, flip=False):
    a = raw(ch); a = a if not flip else a[:, ::-1] if flip == 1 else a[::-1, ::-1] if flip == 2 else np.rot90(a); s = size / max(a.shape[:2]); p = a.astype(np.float32); p[..., :3] *= p[..., 3:] / 255; p = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); al = np.clip(p[..., 3:], 1, 255) / 255; return np.dstack([np.clip(p[..., :3] / al, 0, 255), np.clip(p[..., 3], 0, 255)]).astype(np.uint8)

@functools.lru_cache(None)
def ranked(turn=False):
    """Paare nach gemessener Aehnlichkeit: leicht -> schwer; nicht unterscheidbare und zu verschiedene fallen weg"""
    def flat(ch, fl=False):
        e = em(ch, 60, fl); o = np.full((64, 64, 3), 245, np.uint8); K.blit(o, e, 32, 32); return cv2.GaussianBlur(cv2.cvtColor(o, cv2.COLOR_RGB2LAB).astype(np.float32), (0, 0), 1.2)
    q = [(a, a, m) for a in TURN for m in (1, 2, 3)] if turn else [(a, b, False) for a, b in dict.fromkeys(SP.PAIRS + MORE)] + [(a, a, True) for a in FLIP]; r = []
    for a, b, fl in q: d = np.linalg.norm(flat(a) - flat(b, fl), axis=2); r.append((float(d.mean()), a, b, fl))
    return sorted([x for x in r if (9 if turn else 7) < x[0] < (40 if turn else 34)], reverse=True)


NEU = [["🙂", "😶"], ["😃", "😆"], ["😀", "😅"], ["😯", "😲"], ["😒", "😟"], ["😐", "😕"], ["😙", "🙁"], ["😔", "😞"], ["🌧", "🌩"], ["🐪", "🐫"], ["😏", "😌"], ["😖", "😣"], ["⛅", "🌥"], ["😛", "😝"], ["⭐", "🌟"], ["😄", "😊"], ["😘", "😚"], ["🖊", "🖋"], ["😨", "😰"], ["😦", "😢"], ["🐁", "🐀"], ["🐭", "🐨"], ["🙄", "😳"], ["✏", "📏"], ["🔨", "🔧"], ["🌙", "🌛"], ["🌤", "🌦"], ["🐅", "🐆"], ["😜", "🤪"], ["🦌", "🦒"], ["🐷", "🐖"], ["🥜", "🥖"], ["🧡", "💛"], ["🦛", "🦔"], ["🥺", "😓"], ["🏓", "📌"], ["🍏", "🟢"], ["😍", "🤩"], ["🐰", "🏐"], ["🤔", "🥱"], ["🐍", "🍐"], ["🟠", "🔸"], ["🐈", "🐤"], ["☘", "🍀"], ["😇", "😴"], ["❤", "🤎"], ["📙", "📔"], ["🚑", "🚐"], ["🐟", "👟"], ["🥐", "🥯"], ["🌵", "🍈"], ["🛳", "🚢"], ["🏀", "🔴"], ["🐬", "🦈"], ["🍟", "🍿"], ["🎸", "🎻"], ["💙", "💜"]]
SPIEGEL = list("🐪🐫🦌🐖🐑🐐🦒🦏🦛🐅🐆🐕🐈🐩🦘🦢🦆🦉🦩🦜🦚🐧🦎🦕🦖🐋🐬🦈🐟🐌🦂🦐🚜🛵🚲🚚🚑🚒🚓🏎🚁🛶⛵🎺🎸🎻🔦🔨🔧✂🥾👠👟🧦🍌🥕🌶🥐🍕🍦🥄🍄🌵🌴🎷🦇")

@functools.lru_cache(None)
def folge():
    """20.12.2026 (Nutzer: fast gleiche Folgen hintereinander): grosser Vorrat an Paaren, je Runde (leicht/mittel/schwer) gemischt; Smileys nie zweimal hintereinander, ein Paar kommt erst wieder, wenn der Vorrat durch ist"""
    def flat(ch, fl=False): o = np.full((64, 64, 3), 245, np.uint8); K.blit(o, em(ch, 60, fl), 32, 32); return cv2.GaussianBlur(cv2.cvtColor(o, cv2.COLOR_RGB2LAB).astype(np.float32), (0, 0), 1.2)
    q = []; seen = set()
    for a, b, fl in [(a, b, False) for a, b in SP.PAIRS + MORE + NEU] + [(a, a, True) for a in dict.fromkeys(FLIP + SPIEGEL)]:
        if frozenset((a, b)) in seen: continue
        seen.add(frozenset((a, b))); d = float(np.linalg.norm(flat(a) - flat(b, fl), axis=2).mean())
        if 7.4 < d < 34: q.append((d, a, b, fl))
    q.sort(reverse=True); m = len(q); out = []
    for i in range(3):
        B = q[i * m // 3:(i + 1) * m // 3]; rnd = random.Random(77 + i); g = lambda x: 0x1F600 <= ord(x[1][0]) <= 0x1F64F or 0x1F910 <= ord(x[1][0]) <= 0x1F97A and ord(x[1][0]) not in range(0x1F93A, 0x1F970) or ord(x[1][0]) in (0x1F9D0, 0x263A)
        A = [x for x in B if g(x)]; N = [x for x in B if not g(x)]; rnd.shuffle(A); rnd.shuffle(N); F = []; k = max(2, math.ceil(len(B) / max(1, len(A))))
        while N or A:
            if A and len(F) % k == i % k and (not F or not g(F[-1])): F.append(A.pop())
            elif N: F.append(N.pop())
            else: A.clear()                                      # lieber Smileys weglassen als zwei hintereinander
        out.append(F)
    return out

def rang(n):
    """Platz in der Sendereihenfolge (data/spotit_order.json); None = alte Folge mit alter Auswahl"""
    try: o = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data/spotit_order.json")))
    except FileNotFoundError: return None
    return o["plan"].get(str(n), n + o["ab"] if n >= o["von"] else None)

class Video:
    def __init__(self, n, turn=False):
        self.n = n; self.turn = turn; rnd = random.Random((9100 if turn else 7300) + n); pl = None if turn else rang(n); self.pl = pl; top, bot, self.ac = PAL3[n % len(PAL3)] if turn else PAL[n % len(PAL)] if pl is None else PAL2[pl * 3 % len(PAL2)]; bg = K.background(K.mix(top, bot, .35), K.mix(bot, (0, 0, 0), .35), .3); R = ranked(turn); m = len(R); self.rounds = []; t = 0.0; used = set()
        for ri, (co, ro, se) in enumerate(ROUNDS):
            band = R[[0, m // 3, 2 * m // 3][ri]:[m // 3, 2 * m // 3, m][ri]]; st = next(q for q in (7, 5, 3, 1) if math.gcd(q, len(band)) == 1); z = n; j = (z * st + ri + ri * (z // len(band))) % len(band)
            if pl is not None: band = folge()[ri]; j = pl % len(band)
            while band[j][1] in used or band[j][2] in used: j = (j + (1 if pl is None else 19)) % len(band)
            _, a, b, fl = band[j]; used |= {a, b}
            if not fl and rnd.random() < .5: a, b = b, a
            cw, ch = (W - 2 * GX) / co, (GB - GT) / ro; ce = min(cw, ch); gx, gy = (W - ce * co) / 2, GT + (GB - GT - ce * ro) / 2; oc, orr = rnd.randrange(co), rnd.randrange(ro)
            while ri and (oc, orr) == (co // 2, ro // 2): oc, orr = rnd.randrange(co), rnd.randrange(ro)
            tile = self.key(int(ce) - 8); ea, eb = em(a, ce * .72), em(b, ce * .72, fl); self.rounds.append(dict(co=co, ro=ro, se=se, ce=ce, gx=gx, gy=gy, odd=(oc, orr), a=a, b=b, fl=fl, tile=tile, ea=ea, eb=eb, start=t, tr=t + se, end=t + se + REVEAL[ri], cx=gx + (oc + .5) * ce, cy=gy + (orr + .5) * ce)); t += se + REVEAL[ri]
        self.dur = round((t + END) * FPS) / FPS
        for r in self.rounds:
            f = bg.copy(); r["bg"] = bg
            for y in range(r["ro"]):
                for x in range(r["co"]): self.tile(f, r, x, y, 1)
            r["board"] = f; q = cv2.GaussianBlur(cv2.resize(f, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 2.5); r["dark"] = (cv2.resize(q, (W, H)).astype(np.float32) * .28 + (0 if pl is None else bg.astype(np.float32) * .5)).clip(0, 255).astype(np.uint8)
            S = 420; e = em(r["b"], 300, r["fl"]); o = np.zeros((S, S, 4), np.uint8); k = self.key(S - 20); K_ = (S - k.shape[0]) // 2; o[K_:K_ + k.shape[0], K_:K_ + k.shape[1]] = k; rgb = o[..., :3].copy(); K.blit(rgb, e, S / 2, S / 2); o[..., :3] = rgb; r["hero"] = o
        rg = random.Random(n); self.parts = []
        for r in self.rounds:
            for j in range(80): a = rg.uniform(0, math.tau); sp = rg.uniform(250, 1100); self.parts.append((r["tr"] + (.28 if r is self.rounds[-1] else .18), W / 2, 960, sp * math.cos(a), sp * math.sin(a) - 200, [self.ac, (255, 255, 255), (110, 255, 160)][j % 3], rg.uniform(.6, 1.2)))

    def key(self, s):
        """glaenzende weisse Taste"""
        q = 3; S = s * q
        def rr(x0, y0, x1, y1, r):
            m = np.zeros((S, S), np.uint8); cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
            for x in (x0 + r, x1 - r):
                for y in (y0 + r, y1 - r): cv2.circle(m, (x, y), r, 255, -1)
            return m
        a = S // 30; m = rr(0, 0, S - 1, S - 1, int(S * .2)); inn = rr(a, a, S - 1 - a, S - 1 - int(a * 2.6), int(S * .175)).astype(np.float32) / 255; yy = np.linspace(0, 1, S)[:, None]
        v = np.repeat(255 - 24 * yy, S, 1) * inn + np.repeat(214 - 66 * yy, S, 1) * (1 - inn); im = np.dstack([v * .985, v * .985, np.minimum(255, v * 1.02), m]).astype(np.uint8); return cv2.resize(im, (s, s), interpolation=cv2.INTER_AREA)

    def tile(self, f, r, x, y, s, dy=0):
        cx, cy = r["gx"] + (x + .5) * r["ce"], r["gy"] + (y + .5) * r["ce"] + dy; K.blit(f, r["tile"], cx, cy, 1, s); K.blit(f, r["eb"] if (x, y) == r["odd"] else r["ea"], cx, cy - 2, 1, s)

    def frame(self, t):
        r = next((q for q in self.rounds if t < q["end"]), self.rounds[-1]); ri = self.rounds.index(r); last = t >= self.rounds[-1]["end"]; u = t - r["start"]; Wt = (255, 255, 255); G = (110, 255, 160); n = r["co"] * r["ro"]
        if ri and u < .5:                                        # Tasten springen diagonal herein
            f = r["bg"].copy()
            for y in range(r["ro"]):
                for x in range(r["co"]):
                    p = (u - (x + y) * .014) / .2
                    if p > 0: p = min(1, p); self.tile(f, r, x, y, (1 + .25 * math.sin(p * math.pi) * (1 - p)) * C.ease_out(p) if p < 1 else 1)
        elif t < r["tr"]: f = r["board"].copy()
        else:
            e = C.ease_io((t - r["tr"]) / (.4 if ri == 2 else .26)); f = cv2.addWeighted(r["board"], 1 - e, r["dark"], e, 0); x, y = r["cx"] + (W / 2 - r["cx"]) * e, r["cy"] + (960 - r["cy"]) * e; s = (r["ce"] - 8) / 400 + ((1.2 + .03 * math.sin(t * 6)) - (r["ce"] - 8) / 400) * e
            g = np.zeros((H // 8, W // 8, 3), np.uint8); cv2.circle(g, (int(x / 8), int(y / 8)), int(36 * s), K.ints(v * .9 for v in self.ac), -1); f = cv2.add(f, cv2.resize(cv2.GaussianBlur(g, (0, 0), 10), (W, H)))
            cv2.circle(f, (int(r["cx"]), int(r["cy"])), int(r["ce"] * .78), self.ac, 10, cv2.LINE_AA); self.tile(f, r, *r["odd"], 1); K.blit(f, r["hero"], x, y, 1, s)
            for t0, px, py, vx, vy, c, life in self.parts:
                z = (t - t0) / life
                if 0 <= z < 1: dt = t - t0; cv2.circle(f, (int((px + vx * dt) * 16), int((py + vy * dt + 700 * dt * dt) * 16)), int(10 * (1 - .6 * z) * 16), c, -1, cv2.LINE_AA, 4)
        if last: q = C.ease_out((t - self.rounds[-1]["end"]) / .3); K.put(f, "HOW MANY?", 160, Wt, 260, 9, q, .8 + .2 * q); K.put(f, "1/3   2/3   3/3", 110, self.ac, 410, 7, q); return f
        for i in range(3): x = W // 2 + (i - 1) * 84; cv2.circle(f, (x, 132), 20, self.ac if i <= ri else tuple(int(v * .5) for v in (200, 200, 220)), -1, cv2.LINE_AA); cv2.circle(f, (x, 132), 22, (0, 0, 0), 4, cv2.LINE_AA)
        if t < r["tr"]:
            left = r["tr"] - t; p = left / r["se"]; hot = left < 1.6; col = (255, 70, 80) if hot else self.ac; K.put(f, "ONE IS TURNED!" if self.turn else "FIND THE ODD ONE", 104, Wt, 228, 8, 1, 1 + (.12 * math.exp(-u * 8) if ri else 0)); cv2.line(f, (110, 352), (830, 352), (0, 0, 0), 50, cv2.LINE_AA); cv2.line(f, (110, 352), (830, 352), (70, 60, 95), 36, cv2.LINE_AA); cv2.line(f, (110, 352), (110 + int(720 * p), 352), col, 36, cv2.LINE_AA); K.put(f, str(math.ceil(left)), 170, col, 352, 9, 1, 1 + .22 * max(0, (left % 1) - .7) / .3, cx=950)
        else: q = C.ease_out((t - r["tr"] - .1) / .3); K.put(f, "HERE IT IS!" if self.pl is None else DA[(self.pl * 2 + ri) % len(DA)], 150, G, 262, 9, q, .7 + .3 * q); K.put(f, SAY[int(r["fl"])] if r["fl"] else ("Did you find it?" if self.pl is None else FRAGE[(self.pl + ri) % len(FRAGE)]), 76, Wt, 388, 6, q)
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n)
        for ri, r in enumerate(self.rounds):
            S.groove(r["start"], r["tr"], [108, 122, 138][ri], .85)
            for k in range(int(r["se"])): hot = r["se"] - k < 2.5; S.bell(r["start"] + k, 1175 if hot else 784, .16, .17 if hot else .1); S.bell(r["start"] + k + .5, 587, .08, .05)
            if ri:
                for k in range(9): S.bell(r["start"] + k * .045, K.note(k), .12, .07, (k - 4) / 6)
            S.thump(r["tr"], .55); S.hat(r["tr"], .08, .16)
            for m, z in enumerate((0, 2, 4, 5, 7)): S.bell(r["tr"] + .25 + m * .06, K.note(z + 3 + ri), 1.0, .2, (m - 2) / 3)
        S.save(path)


def make(ep, out, preview=None):
    if preview is None: K.render(Video(ep["n"]), out)
    m = SP.make(ep, "/tmp/_meta_only", preview=[]); m["title"] = m["title"].replace("117 Emojis", "80 Emojis"); return m


if __name__ == "__main__": K.cli(Video, lambda v: dict(dauer=v.dur, paare=[(r["a"], r["b"], r["fl"], r["odd"]) for r in v.rounds], rang=[(round(x[0], 1), x[1] + ("↔" if x[3] else x[2])) for x in ranked()]))
