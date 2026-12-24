"""Pick A Marble – neues Format «Where Will It Land?» (Nutzer 23.12.2026, Empfehlung Fable 5.2):
Eine Murmel faellt durch Stifte, der Zuschauer tippt vorher auf Fach A, B oder C. 3 Runden mit verschiedenen Brettern.
Ehrliche Physik: Es wird nur der Startpunkt ausgesucht (spannender Durchgang), danach wird nichts nachgeholfen."""
import math, random
import cv2, numpy as np
import glowkit as K, rundenkit as RK
from glowkit import W, H, FPS, C

PAL = [((60, 150, 255), (10, 20, 70)), ((255, 120, 60), (80, 20, 30)), ((40, 200, 160), (0, 45, 55)), ((190, 90, 255), (40, 10, 90)),
       ((255, 80, 130), (80, 10, 45)), ((250, 190, 50), (90, 50, 0)), ((100, 210, 90), (10, 55, 30)), ((120, 130, 255), (20, 15, 90))]
BALL = [(255, 70, 70), (255, 205, 40), (70, 160, 255), (90, 230, 110), (255, 120, 220), (255, 150, 40)]
BX0, BX1, BT, BB = 110, 970, 520, 1380; FL = 1488; R = 26; PR = 11; G = 1900.0; DT = 1 / 240
ROWS = [8, 9, 10]; ASK = (2.6, 2.6, 2.6); LAB = "ABC"


def pegs(ri, rnd):
    n = ROWS[ri]; sp = (BB - BT) / n; out = []
    for j in range(n):
        y = BT + (j + .5) * sp; k = 7 if j % 2 == 0 else 6; gx = (BX1 - BX0) / 7; off = 0 if j % 2 == 0 else gx / 2
        for i in range(k): out.append((BX0 + gx * (i + .5) + off + rnd.uniform(-4, 4) * (ri == 2), y))
    return out


def sim(x0, vx0, P):
    x, y, vx, vy = x0, BT - 90.0, vx0, 0.0; path = []; t = 0.0; walls = [BX0 + (BX1 - BX0) * k / 3 for k in (1, 2)]
    P = np.array(P)
    while t < 9:
        vy += G * DT; x += vx * DT; y += vy * DT; t += DT
        d = np.hypot(P[:, 0] - x, P[:, 1] - y); i = int(d.argmin())
        if d[i] < R + PR:
            nx, ny = (x - P[i, 0]) / d[i], (y - P[i, 1]) / d[i]; x, y = P[i, 0] + nx * (R + PR), P[i, 1] + ny * (R + PR); vn = vx * nx + vy * ny
            if vn < 0: vx -= 1.5 * vn * nx; vy -= 1.5 * vn * ny; vx *= .93
        if x < BX0 + R: x = BX0 + R; vx = abs(vx) * .5
        if x > BX1 - R: x = BX1 - R; vx = -abs(vx) * .5
        if y > BB + 10:                                                   # Faecher: Trennwaende
            for w in walls:
                if abs(x - w) < R + 5: x = w + (R + 5) * (1 if x > w else -1); vx = -vx * .4
        if y >= FL - R: y = FL - R; vy = -vy * .25; vx *= .7
        path.append((t, x, y))
        if y >= FL - R - .5 and abs(vy) < 40 and t > .5: break
    return path, min(2, int((x - BX0) / ((BX1 - BX0) / 3)))


class Video:
    def __init__(self, n, ep=None):
        self.n = n; rnd = random.Random(8800 + n); top, bot = RK.palette(PAL, n, ep); self.ac = K.ints(K.mix(top, (255, 255, 255), .2))
        self.bg = K.background(K.mix(top, bot, .3), K.mix(bot, (0, 0, 0), .45), .3); t = 0.0; self.rounds = []; prev = []
        for ri in range(3):
            P = pegs(ri, rnd); f = self.bg.copy(); K.panel(f, BX0 - 30, BT - 150, BX1 + 30, FL + 12, 40, .55)
            ps = K.sphere(np.full((64, 64, 3), 225, np.uint8), PR * 2)
            for x, y in P: K.blit(f, K.shadow(PR, .5), x + 4, y + 6); K.blit(f, ps, x, y)
            for k in range(3):
                a = int(BX0 + (BX1 - BX0) * k / 3); b = int(BX0 + (BX1 - BX0) * (k + 1) / 3); cv2.rectangle(f, (a + 6, BB + 20), (b - 6, FL), K.ints(K.mix(top, (0, 0, 0), .35 + .1 * k)), -1)
                K.put(f, LAB[k], 90, (240, 240, 250), FL + 48, 6, cx=(a + b) / 2)
            for k in (1, 2): x = int(BX0 + (BX1 - BX0) * k / 3); cv2.line(f, (x, BB + 10), (x, FL), (235, 235, 245), 12, cv2.LINE_AA)
            best = None
            for c in range(80):                                            # spannenden Durchgang aussuchen (nur Startpunkt)
                x0 = rnd.uniform(BX0 + 140, BX1 - 140); vx0 = rnd.uniform(-60, 60); path, binn = sim(x0, vx0, P); T = path[-1][0]
                if not 2.2 < T < 4.4: continue
                late = [p for p in path if p[0] > T * .65]; swing = len({min(2, int((p[1] - BX0) / ((BX1 - BX0) / 3))) for p in late})
                sc = swing * 2 + (binn not in prev[-1:]) * 3 + (binn != 1) * 1 + rnd.random()
                if best is None or sc > best[0]: best = (sc, x0, path, binn)
            _, x0, path, binn = best; prev.append(binn); col = BALL[(n + ri) % len(BALL)]
            tex = np.zeros((128, 128, 3), np.uint8); tex[:] = col; cv2.circle(tex, (40, 64), 18, K.ints(K.mix(col, (255, 255, 255), .5)), -1)
            d = cv2.GaussianBlur(cv2.resize(f, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 2.2); dark = (cv2.resize(d, (W, H)).astype(np.float32) * .35).astype(np.uint8)
            t0 = t + (0 if ri == 0 else .3); fall = path[-1][0]
            self.rounds.append(dict(board=f, dark=dark, path=path, bin=binn, x0=x0, ball=tex, col=col, se=ASK[ri], start=t, ask=t0, drop=t0 + ASK[ri], tr=t0 + ASK[ri] + fall, end=t0 + ASK[ri] + fall + RK.REVEAL[ri]))
            t = self.rounds[-1]["end"]
        self.dur = round((t + RK.END) * FPS) / FPS; self.cf = RK.Confetti(n, [r["tr"] + .05 for r in self.rounds], self.ac, cy=FL - 60)

    def pos(self, r, t):
        if t < r["drop"]: return r["x0"] + 14 * math.sin(t * 7), BT - 90
        q = t - r["drop"]; p = r["path"]; i = min(len(p) - 1, int(q / DT)); return p[i][1], p[i][2]

    def frame(self, t):
        ri = next((i for i, q in enumerate(self.rounds) if t < q["end"]), len(self.rounds) - 1); r = self.rounds[ri]; u = t - r["start"]
        if t >= self.rounds[-1]["end"]:
            f = self.rounds[-1]["dark"].copy(); RK.endcard(f, C.ease_out((t - self.rounds[-1]["end"]) / .3), self.ac); return f
        f = cv2.addWeighted(self.bg, 1 - C.ease_out(u / .3), r["board"], C.ease_out(u / .3), 0) if ri and u < .3 else r["board"].copy()
        if t >= r["tr"]:
            k = r["bin"]; a = int(BX0 + (BX1 - BX0) * k / 3); b = int(BX0 + (BX1 - BX0) * (k + 1) / 3); f = RK.glow(f, (a + b) / 2, FL - 50, 260, self.ac)
            cv2.rectangle(f, (a + 2, BB + 14), (b - 2, FL + 4), self.ac, 10, cv2.LINE_AA)
        if t >= r["drop"]:                                                # kurze Spur
            for j in range(1, 7):
                x, y = self.pos(r, max(r["drop"], t - j * .03)); cv2.circle(f, (int(x), int(y)), int(R * (1 - j / 8)), K.ints(K.mix(r["col"], (0, 0, 0), .3 + j * .08)), -1, cv2.LINE_AA)
        x, y = self.pos(r, min(t, r["tr"])); K.blit(f, K.shadow(R, .45), x + 5, y + 8); K.blit(f, K.sphere(r["ball"], R * 2, 0), x, y)
        if t >= r["tr"]: self.cf.draw(f, t, cx=x, cy=y)
        RK.dots(f, ri, self.ac)
        if t < r["drop"]: RK.header(f, "WHERE WILL IT LAND?", u, ri, size=96); RK.timer(f, r["drop"] - t, r["se"], self.ac)
        elif t < r["tr"]: RK.header(f, "A, B OR C?", 9, 0, size=120)
        else: q = C.ease_out((t - r["tr"] - .05) / .3); RK.answer(f, f"IT'S {LAB[r['bin']]}!", "Did you pick right?", q)
        return f

    def audio(self, path):
        class Q: pass
        S = K.Sound(self.dur, self.n); RK.round_audio(S, [dict(start=r["start"], ask=r["ask"], tr=r["drop"]) for r in self.rounds])
        for r in self.rounds:
            last = -1.0
            for t, x, y in r["path"][::4]:
                pass
            hits = [r["path"][i][0] for i in range(1, len(r["path"]) - 1) if r["path"][i][2] - r["path"][i - 1][2] < 0 <= r["path"][i - 1][2] - r["path"][i - 2][2]] if len(r["path"]) > 3 else []
            for k, h in enumerate(hits[:24]):
                if h - last > .06: S.bell(r["drop"] + h, K.note(14 - min(12, k)), .12, .09, (r["path"][0][1] - W / 2) / W); last = h
            S.thump(r["tr"], .6); S.fanfare(r["tr"] + .05)
        S.save(path)


HEADS = ["Where Will The Marble Land? A, B Or C 🔮", "Pick A Bin Before It Drops 🎯", "A, B Or C? Guess Where It Lands 🔮", "Marble Drop: Which Bin Wins? 🎯", "Can You Predict The Marble? 3 Drops 🔮", "Real Physics: Where Does It Land? 🎯", "Guess The Bin – 3 Rounds 🔮", "It Bounces Until The Last Second 🎯", "Pick A Bin, Watch It Fall 🔮", "Lucky Or Smart? Marble Drop 🎯", "Which Bin Gets The Marble? 🔮", "Call It Before The Drop – A, B Or C 🎯", "Plinko Marble: Can You Get 3/3? 🔮", "The Middle Bin Is Not Safe 🎯", "Predict All 3 Drops 🔮", "Peg Board Challenge: Pick A Bin 🎯"]
# 24.12.2026: Titel-Liste von Gemini (Auftrag 018_titel), von Claude geprueft (keine unbelegten Behauptungen, passt zum Format)
HEADS += ["Choose Left, Middle Or Right 📍", "Track The Marble Through The Pegs 🌀", "Three Peg Boards, Three Predictions 🎲", "Watch The Peg Bounces Carefully 👀", "One Marble, Three Slots To Land In 📌", "Can Your Guess Survive The Pins? 🍀", "Three Physics Drops To Test Your Luck ⚙️", "Pick Your Letter Before The Release 🏷️", "Every Peg Changes The Trajectory 🔄", "Will It Take The Center Path? ↔️", "Lock In Your Choice Before It Falls 🔒", "Physics Decides The Winner Here ⚖️", "Watch The Path Down The Pegboard 🔍", "Three Drops Through Random Bounces 🪵", "Will The Marble Drift To The Edge? 🔀", "Trust Your Eyes On These Three Drops 👁️", "Three Rounds Of Pure Pin Physics 🕹️", "Follow The Marble Down The Board ⬇️", "Which Slot Takes The Final Bounce? 📥", "Test Your Intuition Across 3 Drops 🧠", "Watch The Deflections Down To A, B, C 📐", "One Quick Guess For Every Round ⏱️", "Pick Your Slot And See What Happens 🚪", "Will The Marble Veer Right This Time? ➡️", "Chaos On The Pegs: Choose A Slot 🌪️", "Real Gravity At Work On The Board 🌍", "Follow The Bounces To The Bottom 📉", "Three Different Boards In A Row 🧱", "Choose One Slot For Every Board 🗂️", "The Pegs Make Every Drop Unique ✨", "Can You Score On All 3 Rounds? 🏆", "Select Your Target Before The Bounce 🎯", "Three Unique Drops, Three Clean Bets 📝", "The Deflections Tell The Story 📖", "Pick A Side Or Stay In The Center 🧭", "Watch The Marble Find Its Way Down 🛣️", "A Simple Drop With Unpredictable Bounces 💥", "Three Chances To Guess Correctly 🎟️", "Gravity Takes Over The Marble Drop 🌌", "Pick One Letter For Each Board 🔤", "Watch The Final Bounce Into The Bin 🏁", "Three Boards With Different Layouts 📐", "Will It Bounce Left At The End? ⬅️", "Follow The Rolling Ball Down Below ⚪", "Three Rounds Of Physics Action 🎬", "Can You Anticipate The Last Peg? 🛑", "Watch The Ball Navigate The Pins 📍", "Pick The Winning Slot This Round 🏅", "A Pure Physics Fall Through Pins 🪂", "Spot The Final Landing Spot Early 💡", "Three Drops Across Three Peg Styles 🎨", "Look At The Path Through The Pins 🔭", "Three Quick Rounds To Try Your Luck ⏳", "Trace The Marble Through Every Gap 🕳️", "Choose Your Letter And Hold On ✊", "Watch Out For That Sudden Deflection ⚡", "Three Rounds Of Pin Bounces 🎳", "Will It Drift Away From Center? 🌊", "Real Physics Simulation In 3 Rounds 💻", "Lock In Your Prediction Right Now 🔐", "Watch The Ball Weave Through Pegs 🧶", "Slot A, B Or C On This Layout? 🗺️", "Three Drops To Challenge Your Guess 🎪", "Keep Your Eyes On The Falling Ball 🎾", "A New Peg Pattern For Every Round 🧩", "Pick Your Favorite Letter And Wait ⏳", "Watch The Momentum Carry It Down 🏃", "Will The Outer Slots Win Today? 🪟", "Follow The Marble Step By Step 🐾", "Make A Guess On Each Simulation 📊", "The Pins Decide Everything Here 📍", "Three Boards With Zero Scripting 🤖", "Pick Your Letter And Watch The Fall 🍁", "Which Path Looks Most Likely? 🛤️", "Test Your Predictions In 3 Drops 🧪", "Watch The Ball Bounce Off Every Pin 🏓", "Three Drops With Authentic Physics 🧮", "Catch The Final Roll Into The Bin 🧺", "Pick Left, Right Or Center Today 🎯", "Will It Change Direction Last Second? ↩️", "Three Chances To Get It Right 🎯", "Select Your Slot And Watch It Fall 🪣", "Can You Read The Peg Bounces? 📖", "Three Fresh Boards Waiting Below 📋", "Make Your Move Before The Ball Drops ♟️", "Watch The Physics Unfold In Real Time ⏱️", "Which Compartment Will It Choose? 📦", "Three Drops To See Where It Lands 🛬", "Pick Your Bin Across All Three Rounds 🔢", "Let The Marble Drop Through The Pins 🛸"]
TAILS = ["", "#shorts", "| Score Yourself /3", "| Comment Your Picks"]


def make(ep, out, preview=None):
    if preview is None: K.render(Video(ep["n"], ep), out)
    t = RK.titles(HEADS, TAILS, ep["n"], ep.get("tshift", 0)); t = t if "#shorts" in t else t + " #shorts"
    desc = ("Pick A, B or C before the marble drops. 3 rounds, 3 different boards. Real physics simulation – nothing is faked. Comment your picks! 👇\n\n"
            "#shorts #marble #plinko #physics #guess #satisfying")
    return {"title": t[:100], "description": desc, "tags": ["marble drop", "plinko", "physics simulation", "guess", "marble", "satisfying"], "kids": "no"}


if __name__ == "__main__": K.cli(lambda n: Video(n), lambda v: dict(dauer=v.dur, runden=[(LAB[r["bin"]], round(r["path"][-1][0], 2)) for r in v.rounds]))
