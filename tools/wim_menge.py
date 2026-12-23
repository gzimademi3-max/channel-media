"""Which Is More – neues Format «Mengen schaetzen» (Nutzer 23.12.2026, Empfehlung Fable 5.2):
zwei Haufen, welcher hat mehr? 3 Runden, jede knapper. Echte Zahlen, die Aufloesung zeigt beide Anzahlen.
Emojis: Noto Color Emoji (SIL Open Font License)."""
import functools, math, random
import cv2, numpy as np
import glowkit as K, spotit as SP, rundenkit as RK
from glowkit import W, H, FPS, C

PAL = [((255, 140, 40), (110, 30, 70)), ((60, 140, 255), (30, 10, 100)), ((0, 190, 150), (0, 50, 80)), ((210, 70, 230), (50, 10, 90)),
       ((255, 90, 110), (90, 10, 40)), ((240, 190, 40), (100, 50, 0)), ((90, 200, 70), (10, 60, 30)), ((120, 100, 255), (25, 10, 100))]
ITEMS = ["🍬", "🪙", "⭐", "🍓", "🎈", "🍩", "🐣", "🍒", "💎", "🌸", "🍪", "🐞", "🧁", "🍋", "🔵", "🍄", "🐟", "🌟", "🍊", "🎁", "🐝", "🥚", "🍇", "🍀"]
ROUNDS = [((12, 18), (17, 25), 4.0), ((26, 34), (30, 40), 5.0), ((44, 56), (3, 5), 6.0)]   # (Bereich kleiner Haufen, Bereich groesser bzw. Abstand), Sekunden
PX = ((40, 528), (552, 1040)); PT, PB = 470, 1490


@functools.lru_cache(None)
def raw(ch): return np.asarray(SP.emoji(ch, 150))


def em(ch, size):
    a = raw(ch).astype(np.float32); s = size / max(a.shape[:2]); a[..., :3] *= a[..., 3:] / 255
    p = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); al = np.clip(p[..., 3:], 1, 255) / 255
    return np.dstack([np.clip(p[..., :3] / al, 0, 255), np.clip(p[..., 3], 0, 255)]).astype(np.uint8)


def scatter(rnd, n, x0, x1, y0, y1, s):
    pts = []; tries = 0
    while len(pts) < n and tries < 40000:
        tries += 1; x, y = rnd.uniform(x0 + s * .55, x1 - s * .55), rnd.uniform(y0 + s * .55, y1 - s * .55)
        if all((x - a) ** 2 + (y - b) ** 2 > (s * .86) ** 2 for a, b, _ in pts): pts.append((x, y, rnd.uniform(.82, 1.12)))
    return pts


class Video:
    def __init__(self, n, ep=None):
        self.n = n; rnd = random.Random(5100 + n); top, bot = RK.palette(PAL, n, ep); self.ac = K.ints(K.mix(top, (255, 255, 255), .25))
        self.bg = K.background(K.mix(top, bot, .35), K.mix(bot, (0, 0, 0), .4), .3); t = 0.0; self.rounds = []; used = set()
        for ri, ((a0, a1), (b0, b1), se) in enumerate(ROUNDS):
            it = rnd.choice([x for x in ITEMS if x not in used]); used.add(it)
            lo = rnd.randint(a0, a1); hi = rnd.randint(b0, b1) if ri < 2 else lo + rnd.randint(b0, b1)
            if hi <= lo: hi = lo + 3
            more = rnd.randrange(2); cnt = [hi, lo] if more == 0 else [lo, hi]
            s = min(118, math.sqrt((PX[0][1] - PX[0][0]) * (PB - PT) / max(cnt)) * .78)
            f = self.bg.copy(); pts = []
            for side in range(2):
                x0, x1 = PX[side]; K.panel(f, x0, PT, x1, PB, 40, .55)
                big = side != more and ri == 2                       # Runde 3: der kleinere Haufen hat etwas groessere Teile (ehrlich gezaehlt)
                P = scatter(rnd, cnt[side], x0 + 10, x1 - 10, PT + 10, PB - 10, s * (1.12 if big else 1)); pts.append(P)
                for x, y, k in P: K.blit(f, em(it, s * k * (1.12 if big else 1)), x, y)
            cnt = [len(p) for p in pts]; more = 0 if cnt[0] > cnt[1] else 1
            d = cv2.GaussianBlur(cv2.resize(f, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 2.0); dark = (cv2.resize(d, (W, H)).astype(np.float32) * .35).astype(np.uint8)
            self.rounds.append(dict(it=it, cnt=cnt, more=more, se=se, board=f, dark=dark, start=t, ask=t + (.0 if ri == 0 else .35), tr=t + se + (0 if ri == 0 else .35), end=t + se + (0 if ri == 0 else .35) + RK.REVEAL[ri]))
            t = self.rounds[-1]["end"]
        self.dur = round((t + RK.END) * FPS) / FPS; self.cf = RK.Confetti(n, [r["tr"] + .15 for r in self.rounds], self.ac)

    def frame(self, t):
        ri = next((i for i, q in enumerate(self.rounds) if t < q["end"]), len(self.rounds) - 1); r = self.rounds[ri]; u = t - r["start"]
        if t >= self.rounds[-1]["end"]:
            f = self.rounds[-1]["dark"].copy(); RK.endcard(f, C.ease_out((t - self.rounds[-1]["end"]) / .3), self.ac); return f
        if ri and u < .35:                                           # neue Runde schiebt sich herein
            p = C.ease_out(u / .35); f = self.bg.copy(); M = np.float32([[1, 0, (1 - p) * W], [0, 1, 0]]); g = cv2.warpAffine(r["board"], M, (W, H)); m = np.zeros((H, W), np.uint8); m[:, int((1 - p) * W):] = 255; f[m > 0] = g[m > 0]
        elif t < r["tr"]: f = r["board"].copy()
        else:
            e = C.ease_io((t - r["tr"]) / .25); f = r["board"].copy(); x0, x1 = PX[1 - r["more"]]
            K.tint(f[PT:PB, x0:x1], 1 - .6 * e, (0, 0, 0), 0); x0, x1 = PX[r["more"]]
            cv2.rectangle(f, (x0 - 6, PT - 6), (x1 + 6, PB + 6), self.ac, 12, cv2.LINE_AA)
            for side in range(2):
                cx = sum(PX[side]) / 2; k = C.ease_out((t - r["tr"] - .05) / .3)
                if k > .02: cv2.circle(f, (int(cx), (PT + PB) // 2), int(150 * k), (20, 14, 30), -1, cv2.LINE_AA)
                K.put(f, str(r["cnt"][side]), 230 if side == r["more"] else 170, RK.GR if side == r["more"] else (220, 220, 230), (PT + PB) / 2, 12, k, .6 + .4 * k, cx=cx, maxw=460)
            self.cf.draw(f, t, cx=sum(PX[r["more"]]) / 2)
        RK.dots(f, ri, self.ac)
        if t < r["tr"]:
            RK.header(f, "WHICH HAS MORE?", u, ri); RK.timer(f, r["tr"] - t, r["se"], self.ac)
            for side, lab in enumerate(("LEFT", "RIGHT")): K.put(f, lab, 64, (230, 230, 240), PB + 46, 5, 1, cx=sum(PX[side]) / 2)
        else:
            q = C.ease_out((t - r["tr"] - .1) / .3); RK.answer(f, ("LEFT" if r["more"] == 0 else "RIGHT") + " WINS!", f"{max(r['cnt'])} vs {min(r['cnt'])}", q)
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n); RK.round_audio(S, self.rounds)
        for r in self.rounds:
            for k in range(min(12, max(r["cnt"]))): S.bell(r["tr"] + .05 + k * .02, K.note(k % 10 + 5), .08, .04)
        S.save(path)


HEADS = ["Which Side Has More? 👀", "Left Or Right – Which Has More? 🤔", "Can You Guess Which Has More? 🍬", "More On The Left Or The Right? 👀",
         "Trust Your Eyes: Which Has More? 🤔", "Which Pile Is Bigger? 3 Rounds 🔢", "Guess Without Counting: Which Has More? 👀", "No Counting Allowed – Which Has More? ⏱️",
         "Your Eyes vs The Numbers 🔢", "Round 3 Is Almost Equal 🤔", "Quick Guess: Which Has More? ⏱️", "Which Is More? Can You Get 3/3? 🔢",
         "Eye Test: Which Side Wins? 👀", "Which Side Would You Pick? 🤔", "Can You Beat The Timer? Which Has More ⏱️", "Big Items, Small Items – Which Has More? 🤔"]
TAILS = ["", "#shorts", "| Score Yourself /3", "| Comment Your Score"]


def make(ep, out, preview=None):
    if preview is None: K.render(Video(ep["n"], ep), out)
    t = RK.titles(HEADS, TAILS, ep["n"], ep.get("tshift", 0)); t = t if "#shorts" in t else t + " #shorts"
    desc = ("Two piles – which one has more? Guess before the timer runs out. 3 rounds, each one closer. Comment your score (1/3, 2/3 or 3/3)! 👇\n\n"
            "All numbers are real counts of the items on screen.\nEmoji: Noto Color Emoji (SIL Open Font License).\n\n#shorts #whichismore #puzzle #eyetest #guess")
    return {"title": t[:100], "description": desc, "tags": ["which is more", "guess", "eye test", "puzzle", "estimate", "brain game"], "kids": "no"}


if __name__ == "__main__": K.cli(lambda n: Video(n), lambda v: dict(dauer=v.dur, runden=[(r["it"], r["cnt"]) for r in v.rounds]))
