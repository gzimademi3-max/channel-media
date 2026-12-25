"""Pick A Marble – Probe «faellt sofort» (25.12.2026): die Kugel faellt ab Bild 1, langsamer und durch mehr Stifte; geraten wird waehrend des Falls.
Physik wie in plinko.py: nur der Startpunkt wird ausgesucht, danach wird nichts nachgeholfen."""
import math, random
import cv2, numpy as np
import eigen, glowkit as K, rundenkit as RK
from glowkit import W, H, FPS, C
P0 = eigen.kopie("plinko", "plinko_sofort_basis", G=780.0, ROWS=[9, 10, 11], ASK=(0.0, 0.0, 0.0), R=34); BX0, BX1, BT, BB, FL, R, DT, LAB = P0.BX0, P0.BX1, P0.BT, P0.BB, P0.FL, P0.R, P0.DT, P0.LAB
FALL = (3.6, 5.6)


def fach(x): return min(2, max(0, int((x - BX0) / ((BX1 - BX0) / 3))))


class Video(P0.Video):
    def __init__(self, n, ep=None):
        self.n = n; rnd = random.Random(8800 + n); top, bot = RK.palette(P0.PAL, n, ep); self.ac = K.ints(K.mix(top, (255, 255, 255), .2)); self.bg = K.background(K.mix(top, bot, .3), K.mix(bot, (0, 0, 0), .45), .3); t = 0.0; self.rounds = []; prev = []
        ps = K.sphere(np.full((64, 64, 3), 225, np.uint8), P0.PR * 2)
        for ri in range(3):
            P = P0.pegs(ri, rnd); f = self.bg.copy(); K.panel(f, BX0 - 30, BT - 150, BX1 + 30, FL + 12, 40, .55)
            for x, y in P: K.blit(f, K.shadow(P0.PR, .5), x + 4, y + 6); K.blit(f, ps, x, y)
            for k in range(3):
                a, b = (int(BX0 + (BX1 - BX0) * j / 3) for j in (k, k + 1)); cv2.rectangle(f, (a + 6, BB + 20), (b - 6, FL), K.ints(K.mix(top, (0, 0, 0), .35 + .1 * k)), -1); K.put(f, LAB[k], 84, (240, 240, 250), FL - 50, 6, cx=(a + b) / 2)
            for k in (1, 2): x = int(BX0 + (BX1 - BX0) * k / 3); cv2.line(f, (x, BB + 10), (x, FL), (235, 235, 245), 12, cv2.LINE_AA)
            best = None
            for c in range(260):
                x0 = rnd.uniform(BX0 + 140, BX1 - 140); vx0 = rnd.uniform(-60, 60); path, b = P0.sim(x0, vx0, P); T = path[-1][0]
                if not FALL[0] < T < FALL[1]: continue
                fs = [fach(p[1]) for p in path if p[0] > T * .45]; wechsel = sum(u != v for u, v in zip(fs, fs[1:])); sc = min(4, wechsel) * 1.5 + (b not in prev[-1:]) * 3 + (b != fach(x0)) * 2 + rnd.random()      # Fach wechselt noch spaet, Start verraet nichts
                if best is None or sc > best[0]: best = (sc, x0, path, b)
            _, x0, path, b = best; prev.append(b); col = P0.BALL[(n + ri) % len(P0.BALL)]; tex = np.zeros((128, 128, 3), np.uint8); tex[:] = col; cv2.circle(tex, (40, 64), 18, K.ints(K.mix(col, (255, 255, 255), .5)), -1)
            d = cv2.GaussianBlur(cv2.resize(f, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 2.2); dark = (cv2.resize(d, (W, H)).astype(np.float32) * .35).astype(np.uint8); fall = path[-1][0]
            self.rounds.append(dict(board=f, dark=dark, path=path, bin=b, x0=x0, ball=tex, col=col, se=fall, start=t, ask=t, drop=t, tr=t + fall, end=t + fall + RK.REVEAL[ri])); t = self.rounds[-1]["end"]
        self.dur = round((t + RK.END) * FPS) / FPS; self.cf = RK.Confetti(n, [r["tr"] + .05 for r in self.rounds], self.ac, cy=FL - 60)

    def frame(self, t):
        if t >= self.rounds[-1]["end"]: f = self.rounds[-1]["dark"].copy(); RK.endcard(f, C.ease_out((t - self.rounds[-1]["end"]) / .3), self.ac); return f
        ri = next(i for i, q in enumerate(self.rounds) if t < q["end"]); r = self.rounds[ri]; u = t - r["start"]; f = cv2.addWeighted(self.bg, 1 - C.ease_out(u / .2), r["board"], C.ease_out(u / .2), 0) if ri and u < .2 else r["board"].copy(); done = t >= r["tr"]
        for j in range(1, 9):
            x, y = self.pos(r, max(r["drop"], min(t, r["tr"]) - j * .03)); cv2.circle(f, (int(x), int(y)), int(R * (1 - j / 10)), K.ints(K.mix(r["col"], (0, 0, 0), .3 + j * .07)), -1, cv2.LINE_AA)
        x, y = self.pos(r, min(t, r["tr"]))
        if done: a, b = (int(BX0 + (BX1 - BX0) * j / 3) for j in (r["bin"], r["bin"] + 1)); f = RK.glow(f, (a + b) / 2, FL - 50, 260, self.ac); cv2.rectangle(f, (a + 2, BB + 14), (b - 2, FL + 4), self.ac, 10, cv2.LINE_AA)
        K.blit(f, K.shadow(R, .45), x + 5, y + 8); K.blit(f, K.sphere(r["ball"], R * 2, 0), x, y)
        if done: self.cf.draw(f, t, cx=x, cy=y)
        RK.dots(f, ri, self.ac)
        if done: RK.answer(f, f"IT'S {LAB[r['bin']]}!", "Did you pick right?", C.ease_out((t - r["tr"] - .02) / .25))
        else:
            RK.header(f, "WHERE WILL IT LAND?", u, ri, size=96)
            K.put(f, "A, B OR C?" if u / r["se"] < .55 else "LAST CHANCE!", 92, (255, 225, 80) if u / r["se"] < .55 else (255, 120, 120), 345, 7, 1, 1 + .03 * math.sin(u * 10))
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n)
        for ri, r in enumerate(self.rounds):
            S.groove(r["start"], r["tr"], [108, 122, 138][ri], .8); last = -1.0; p = np.array(r["path"]); vy = np.diff(p[:, 2]) / DT; vx = np.diff(p[:, 1]) / DT; hit = np.nonzero((np.diff(vy) < -25) | (np.abs(np.diff(vx)) > 25))[0]
            for h in hit:                                                      # jeder Stift klingt, wenn die Kugel ihn trifft
                q = p[h, 0]
                if q - last > .07: S.bell(r["drop"] + q, K.note(14 - min(12, int(12 * (p[h, 2] - BT) / (FL - BT)))), .2, .16, .8 * (p[h, 1] - W / 2) / W); last = q
            if ri:
                for k in range(9): S.bell(r["start"] + k * .035, K.note(k), .12, .06, (k - 4) / 6)
            S.thump(r["tr"], .6); S.fanfare(r["tr"] + .05)
        S.save(path)


def make(ep, out, preview=None):
    if preview is None: K.render(Video(ep["n"], ep), out)
    T = ["It's Already Falling – A, B Or C? 🎯", "Guess While It Falls: A, B Or C? 🔮", "You Have 5 Seconds To Pick A Bin ⏱️", "Quick! Where Will The Marble Land? 🎯", "The Marble Won't Wait – Pick A Bin 🔮", "Pick A Bin Before It Reaches The Bottom ⏱️", "It Changes Its Mind At The End 🎯", "No Countdown: Guess As It Falls 🔮", "3 Marbles, 3 Fast Guesses – A, B Or C? 🎯", "Last Chance To Pick: A, B Or C? ⏱️"]
    return {"title": T[(ep["n"] - 62 + ep.get("tshift", 0)) % len(T)] + " #shorts", "description": "The marble is already falling. Pick A, B or C before it lands. 3 rounds, 3 boards, real physics simulation. How many did you get? 👇\n\n#shorts #marble #plinko #physics #guess", "tags": ["marble drop", "plinko", "physics simulation", "guess", "marble"], "kids": "no"}


if __name__ == "__main__": K.cli(Video, lambda v: dict(dauer=v.dur, runden=[(LAB[fach(r["x0"])], LAB[r["bin"]], round(r["path"][-1][0], 2)) for r in v.rounds]))
