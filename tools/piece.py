"""Two Paths – neues Format «Which Piece Fits» (Nutzer 23.12.2026, Empfehlung Fable 5.2):
Ein Loch, drei Teile. Welches passt? 3 Runden: Runde 1 gleich gedreht, ab Runde 2 gedreht, Runde 3 mit gespiegelter Falle.
Nur echte Formen: genau ein Teil passt (gedreht, nie gespiegelt)."""
import math, random
import cv2, numpy as np
import glowkit as K, rundenkit as RK
from glowkit import W, H, FPS, C

PAL = [((255, 150, 40), (90, 30, 10)), ((40, 170, 255), (10, 30, 80)), ((90, 210, 90), (10, 50, 30)), ((235, 80, 120), (70, 10, 40)),
       ((180, 120, 255), (35, 15, 90)), ((0, 200, 190), (0, 50, 60)), ((255, 210, 60), (90, 60, 0)), ((255, 110, 70), (80, 20, 20))]
BLK = [(255, 196, 60), (90, 200, 255), (140, 235, 120), (255, 130, 170), (200, 160, 255), (90, 235, 220)]
ROUNDS = [(4, False, 4.0), (5, True, 5.0), (6, True, 5.0)]      # 016: R3 5 s      # Zellen, gedreht, Sekunden
LAB = "ABC"


def norm(s): mx = min(x for x, y in s); my = min(y for x, y in s); return frozenset((x - mx, y - my) for x, y in s)
def rot(s): return norm({(-y, x) for x, y in s})
def mir(s): return norm({(-x, y) for x, y in s})
def rots(s): r = [norm(s)]; [r.append(rot(r[-1])) for _ in range(3)]; return r
def canon(s, turn=True): return min(tuple(sorted(q)) for q in (rots(s) if turn else [norm(s)]))


def grow(rnd, k):
    s = {(0, 0)}
    while len(s) < k:
        x, y = rnd.choice(sorted(s)); dx, dy = rnd.choice(((1, 0), (-1, 0), (0, 1), (0, -1))); c = (x + dx, y + dy)
        if c not in s: s.add(c)
    s = norm(s)
    return s if max(x for x, y in s) < 4 and max(y for x, y in s) < 4 else grow(rnd, k)


def decoy(rnd, s, turn, bad):
    """ein Teil mit gleich vielen Zellen, das nicht passt"""
    for _ in range(500):
        q = set(s); q.discard(rnd.choice(sorted(q)))
        x, y = rnd.choice(sorted(q)); dx, dy = rnd.choice(((1, 0), (-1, 0), (0, 1), (0, -1))); q.add((x + dx, y + dy))
        if len(q) != len(s): continue
        q = norm(q); cs = {(a + 1, b) for a, b in q} | {(a, b + 1) for a, b in q} | {(a - 1, b) for a, b in q} | {(a, b - 1) for a, b in q}
        if len(q) > 1 and not all(len(cs & {c}) for c in q): pass
        if canon(q, turn) not in bad and connected(q): return q
    return None


def connected(s):
    s = set(s); st = [next(iter(s))]; seen = set(st)
    while st:
        x, y = st.pop()
        for c in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if c in s and c not in seen: seen.add(c); st.append(c)
    return len(seen) == len(s)


def block(sz, col):
    """ein Wuerfel mit Licht von oben links, RGBA"""
    S = sz; o = np.zeros((S, S, 4), np.uint8); c = np.array(col, np.float32); r = max(3, S // 8)
    cv2.rectangle(o, (1, 1), (S - 2, S - 2), (*K.ints(c * .55), 255), -1)
    cv2.rectangle(o, (1, 1), (S - 2 - S // 14, S - 2 - S // 9), (*K.ints(c), 255), -1)
    cv2.rectangle(o, (S // 8, S // 10), (S - S // 4, S // 4), (*K.ints(c * .4 + 255 * .6), 255), -1)
    return o


class Video:
    def __init__(self, n, ep=None):
        self.n = n; rnd = random.Random(7700 + n); top, bot = RK.palette(PAL, n, ep); self.ac = K.ints(K.mix(top, (255, 255, 255), .2))
        self.bg = K.background(K.mix(top, bot, .3), K.mix(bot, (0, 0, 0), .45), .3); t = 0.0; self.rounds = []; bc = BLK[:]; rnd.shuffle(bc)
        for ri, (k, turn, se) in enumerate(ROUNDS):
            while True:
                s = grow(rnd, k); good = canon(s, turn)
                if len(set(rots(s))) < 2: continue                     # kein Quadrat: zu leicht
                if canon(mir(s), turn) != good or ri < 2: break       # Runde 3: die Spiegelung muss eine echte Falle sein
            bad = {good}; ds = []
            if ri == 2: m = mir(s); ds.append(m if not turn else rots(m)[rnd.randrange(4)]); bad.add(canon(m, turn))
            while len(ds) < 2:
                d = decoy(rnd, s, turn, bad)
                if d is None: continue
                bad.add(canon(d, turn)); ds.append(rots(d)[rnd.randrange(4)] if turn else d)
            right = rots(s)[rnd.randrange(1, 4)] if turn else s; opts = ds + [right]; rnd.shuffle(opts); ok = opts.index(right)
            col = bc[ri % len(bc)]; f = self.bg.copy()
            # Platte mit Loch
            hw = max(x for x, y in s) + 1; hh = max(y for x, y in s) + 1; cs = int(min(132, 410 / hh, 700 / hw)); px, py = W / 2 - hw * cs / 2, 700 - hh * cs / 2
            x0, y0, x1, y1 = 140, 470, 940, 930; cv2.rectangle(f, (x0 + 10, y0 + 14), (x1 + 10, y1 + 14), (0, 0, 0), -1, cv2.LINE_AA)
            cv2.rectangle(f, (x0, y0), (x1, y1), K.ints(K.mix(top, (230, 230, 240), .55)), -1, cv2.LINE_AA); cv2.rectangle(f, (x0, y0), (x1, y0 + 16), (250, 250, 255), -1)
            for x, y in s:
                a, b = int(px + x * cs), int(py + y * cs); cv2.rectangle(f, (a, b), (a + cs, b + cs), (24, 18, 34), -1); cv2.rectangle(f, (a, b), (a + cs, b + 10), (8, 6, 14), -1)
            hole = (px, py, cs)
            # drei Teile
            ps = 56; spots = [(W / 2 + (i - 1) * 330, 1300) for i in range(3)]; spr = block(ps, col); pcs = []   # 016: Teile tiefer und kleiner, Buchstabe bleibt frei; spr = block(ps, col); pcs = []
            for i, q in enumerate(opts):
                qw = max(x for x, y in q) + 1; qh = max(y for x, y in q) + 1; ox, oy = spots[i][0] - qw * ps / 2, spots[i][1] - qh * ps / 2
                K.panel(f, int(spots[i][0] - 150), 1060, int(spots[i][0] + 150), 1460, 34, .5)
                for x, y in q: K.blit(f, spr, ox + (x + .5) * ps, oy + (y + .5) * ps)
                K.put(f, LAB[i], 70, (240, 240, 250), 1100, 5, cx=spots[i][0]); pcs.append((q, ox, oy))
            d = cv2.GaussianBlur(cv2.resize(f, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 2.2); dark = (cv2.resize(d, (W, H)).astype(np.float32) * .35).astype(np.uint8)
            self.rounds.append(dict(s=s, opts=opts, ok=ok, pcs=pcs, hole=hole, col=col, spr=spr, big=block(cs, col), ps=ps, spots=spots, board=f, dark=dark, se=se, turn=turn,
                                    start=t, ask=t, tr=t + se, end=t + se + RK.REVEAL[ri] + .25))
            t = self.rounds[-1]["end"]
        self.dur = round((t + RK.END) * FPS) / FPS; self.cf = RK.Confetti(n, [r["tr"] + .45 for r in self.rounds], self.ac, cy=700)

    def frame(self, t):
        ri = next((i for i, q in enumerate(self.rounds) if t < q["end"]), len(self.rounds) - 1); r = self.rounds[ri]; u = t - r["start"]
        if t >= self.rounds[-1]["end"]:
            f = self.rounds[-1]["dark"].copy(); RK.endcard(f, C.ease_out((t - self.rounds[-1]["end"]) / .3), self.ac); return f
        if t < r["tr"]: f = r["board"].copy()                        # 016: kein Leerbild beim Rundenwechsel
        else:
            e = C.ease_io((t - r["tr"]) / .45); f = r["board"].copy()
            for i in range(3):
                if i != r["ok"]: sx = int(r["spots"][i][0]); K.tint(f[1060:1460, sx - 150:sx + 150], 1 - .65 * min(1, e * 2), (0, 0, 0), 0)
            sx = int(r["spots"][r["ok"]][0]); K.tint(f[1060:1460, sx - 150:sx + 150], 1, (0, 0, 0), 0); cv2.rectangle(f, (sx - 154, 1056), (sx + 154, 1464), self.ac, 10, cv2.LINE_AA)
            px, py, cs = r["hole"]; q, ox, oy = r["pcs"][r["ok"]]; s = r["s"]
            # das richtige Teil dreht sich und fliegt ins Loch (Endlage = Lochform)
            sc = r["ps"] + (cs - r["ps"]) * e; f = RK.glow(f, W / 2, 700, 220 * e + 40, self.ac) if e > .9 else f
            cx0 = r["spots"][r["ok"]][0]; cy0 = r["spots"][r["ok"]][1]; cx1 = px + (max(x for x, y in s) + 1) * cs / 2; cy1 = py + (max(y for x, y in s) + 1) * cs / 2
            cx, cy = cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e - 160 * math.sin(math.pi * e); shape = s if e > .5 else q
            sw = max(x for x, y in shape) + 1; sh = max(y for x, y in shape) + 1; spr = cv2.resize(r["big"], (int(sc), int(sc)), interpolation=cv2.INTER_AREA)
            for x, y in shape: K.blit(f, spr, cx - sw * sc / 2 + (x + .5) * sc, cy - sh * sc / 2 + (y + .5) * sc)
            self.cf.draw(f, t, cx=W / 2, cy=700)
        RK.dots(f, ri, self.ac)
        if t < r["tr"]: RK.header(f, "WHICH PIECE FITS?", u, ri); RK.timer(f, r["tr"] - t, r["se"], self.ac)
        else: q = C.ease_out((t - r["tr"] - .35) / .3); RK.answer(f, f"{LAB[r['ok']]} FITS!", "Mirror image? Trap!" if ri == 2 else ("Turned, but it fits!" if r["turn"] else "Did you see it?"), q)
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n); RK.round_audio(S, self.rounds)
        for r in self.rounds: S.thump(r["tr"] + .45, .5, 70)
        S.save(path)


HEADS = ["Which Piece Fits? 3 Rounds 🧩", "Only 1 Piece Fits The Hole 🧩", "A, B Or C – Which One Fits? 🤔", "Shape Test: Find The Piece That Fits 🧩", "Round 3 Has A Mirror Trap 🧩", "Can You See Which Piece Fits? 👀", "Turn It In Your Head – Which Fits? 🔄", "Spatial Test: Which Piece Fits? 🧠", "Fit The Piece Before Time Runs Out ⏱️", "Which Block Fills The Gap? 🧩", "Puzzle Eyes: A, B Or C? 👀", "3 Holes, 3 Pieces – Can You Get 3/3? 🧩", "Rotate It Or Not? Which Piece Fits 🔄", "Quick Brain Test: Which Piece Fits? 🧠", "Find The Missing Piece Fast ⏱️"]
# 24.12.2026: Titel-Liste von Gemini (Auftrag 018_titel), von Claude geprueft (keine unbelegten Behauptungen, passt zum Format)
HEADS += ["Spot The Real Fit In 3 Fast Rounds ⏱️", "Mental Rotation: Can You Get 3/3? 🔄", "Choose Wisely: Which Shape Matches? 🤔", "Do Not Fall For The Mirrored Block ⚠️", "Match The Shape Before The Clock Stops ⏱️", "Three Shapes, Three Tricky Rounds 🎯", "Spot The Exact Match For The Cutout 🔍", "Watch Out: No Flipping Allowed Here 🚫", "Can You Get All Three Shapes Right? 🎯", "Three Cutouts, One Perfect Fit Each 🧩", "Rotate Each Block In Your Mind 🔄", "Can You Spot The Match For Round 3? 🧐", "Fill The Empty Slot Correctly 🧩", "Three Quick Puzzles: Pick The Fit ⏱️", "Which Geometric Tile Fits Inside? 🔷", "Find The Correct Orientation Fast ⏳", "Test Your Shape Sense In 3 Rounds 📐", "Beat The Clock On All Three Levels ⏱️", "Can You Spot The Mirrored Decoy? 🪞", "Identify The Right Block: A, B Or C 🎯", "Three Visual Riddles: Which One Fits? 👁️", "Which Shape Completes The Silhouette? 🧩", "Pick The Only Piece That Truly Matches 🧐", "One True Match And Two Wrong Traps ⚠️", "Check The Outline: Which Tile Enters? 📐", "Solve All 3 Geometry Puzzles In Time ⏳", "Mental Rotation Drill: 3 Quick Tests 🔄", "Find The Winning Piece For Every Slot 🏆", "Which Letter Has The Correct Piece? 🅰️", "Can You Avoid The Reflection Trap? 🪞", "Three Tricky Cutouts: Can You Score 3/3? 🎯", "Turn The Block Mentally To Check The Fit 🔄", "Which Tile Goes Inside The Empty Space? 🧩", "Spot The Genuine Piece Before Zero ⏱️", "Three Levels Of Shape Matching 📐", "Inspect The Outline And Pick The Shape 🔍", "Can You Solve Round 3 Without Flipping? 🚫", "Fit Each Polyomino Into The Cutout 🧩", "Track The Right Piece Through 3 Rounds 🎯", "Rotate Carefully: Only One Works 🔄", "Three Rapid Shape Match Challenges ⚡", "Choose The Correct Tile: A, B Or C 🧐", "Can You Pick The True Fit Every Time? 👁️", "Study The Cavity: Which Block Slides In? 🧩", "Rotate Mentally To Beat The Countdown ⏳", "Three Rounds Of Pure Geometry 📐", "Don't Pick The Flipped Piece ⚠️", "Match Every Tile Before The Buzzer ⏱️", "Can You Tell Which Shape Is Flipped? 🪞", "Three Tough Slots: Find The Answer 🎯", "Which One Slides In Without A Flip? 🚫", "Find The Exact Piece For Each Outline 🧩", "Analyze The Cutout And Choose A Letter 🧐", "Are You Quick Enough To Spot The Fit? ⏱️", "Three Fast Geometric Match Rounds 🔷", "Spin The Shape In Your Mind To Win 🔄", "Match The Correct Tile To The Void 🔷", "Spot The Flaw In The Other Two Shapes 🔍", "Can You Complete All Three Fit Tests? 🎯", "No Mirrors Allowed: Find The True Tile 🚫", "Which Block Slides Seamlessly Inside? 🧩", "Test Your Rotation Skills In 3 Rounds 🔄", "Three Holes Ahead: Which Piece Is It? 🧐", "Decide Fast: A, B Or C For The Win ⚡", "Examine The Void: Pick The Matching Block 🔍", "Can You Tell Which Block Really Fits? 👀", "Rotate Each Tile To Fill The Void 🔄", "Try To Beat Round 3 Before The Timer ⏳", "Three Shapes To Match: How Will You Do? 🎯", "Find The Right Geometric Form In Time ⏱️", "One Fit Is Real, Two Are Misleading ⚠️", "Rotate The Blocks Mentally To Find Out 🧠", "Choose The Piece That Matches Perfectly 📐", "Three Tricky Rounds Of Shape Fitting 🧩", "Can You Find Every Perfect Match? 🧐", "Which Shape Locks Into The Empty Area? 🔐", "Identify The Match Before Time Expires ⏱️", "Test Your Eye: Which Letter Is Correct? 👀", "Three Fast Puzzles: Spin And Match 🔄", "Which Shape Fills The Space Above? 📐", "Find The Shape That Enters The Slot 🎯", "Beware Of Mirrored Shapes In Round 3 ⚠️", "Can You Score Three Out Of Three Here? 🏆", "Select The Authentic Match From Three 🧐", "Rotate It In Your Head Before Time Ends ⏱️", "Which Shape Belongs In The Cutout? 🧩", "Can You Solve All Three Fit Challenges? 🎯", "Spot The Orientation That Truly Fits 🔄", "Which Option Matches The Cutout Space? 🧐", "Three Puzzles: Find The Real Solution 🔍", "Pick The Block That Matches The Opening 🧩", "Solve The 3 Shape Puzzles In Sequence ⏱️"]
TAILS = ["", "#shorts", "| Score Yourself /3", "| Comment Your Score"]


def make(ep, out, preview=None):
    if preview is None: K.render(Video(ep["n"], ep), out)
    t = RK.titles(HEADS, TAILS, ep["n"], ep.get("tshift", 0)); t = t if "#shorts" in t else t + " #shorts"
    desc = ("One hole, three pieces. Only one fits – turning is allowed, flipping is not. 3 rounds, each one harder. Comment your score (1/3, 2/3 or 3/3)! 👇\n\n"
            "#shorts #puzzle #whichpiecefits #brainteaser #spatialreasoning")
    return {"title": t[:100], "description": desc, "tags": ["which piece fits", "puzzle", "brain teaser", "shape puzzle", "spatial reasoning", "brain game"], "kids": "no"}


if __name__ == "__main__": K.cli(lambda n: Video(n), lambda v: dict(dauer=v.dur, runden=[(len(r["s"]), "ABC"[r["ok"]]) for r in v.rounds]))
