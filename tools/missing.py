"""Brain Weather – neues Format «What's Missing» (Nutzer 23.12.2026, Empfehlung Fable 5.2):
Gegenstaende kurz merken, dann fehlt einer. Welcher? 3 Runden, jede mit mehr Gegenstaenden.
Emojis: Noto Color Emoji (SIL Open Font License)."""
import functools, math, random
import cv2, numpy as np
import glowkit as K, spotit as SP, rundenkit as RK
from glowkit import W, H, FPS, C

PAL = [((70, 120, 255), (15, 20, 80)), ((0, 180, 200), (0, 40, 70)), ((150, 90, 255), (35, 10, 90)), ((255, 120, 90), (90, 20, 50)),
       ((60, 200, 140), (5, 50, 50)), ((255, 170, 50), (90, 40, 10)), ((230, 80, 170), (70, 10, 60)), ((100, 160, 230), (20, 30, 60))]
ITEMS = list("🍕🐙🎸🚀🦊🍉🎈🧲🦒🍔🐢🌵🎩🍩🦋🚲🐳⚽🍄🔑🦀🍌🎁🐧🌈🧀🦄☂🍦🐝🎺🥨🐸🍒🏆🦉🧸🍍🚁🐌🥑🎲🦓🍪🐞📷🍋🦜🧁🍓⏰🐬🌻🥕🛼🐿🍰").copy()
ROUNDS = [((2, 3), 3.0, 3.0), ((2, 4), 3.0, 3.5), ((3, 4), 3.5, 4.0)]   # (Spalten, Reihen), Merkzeit, Ratezeit
GT, GB, GX, COVER = 470, 1490, 60, .45


@functools.lru_cache(None)
def raw(ch): return np.asarray(SP.emoji(ch, 150))


def em(ch, size):
    a = raw(ch).astype(np.float32); s = size / max(a.shape[:2]); a[..., :3] *= a[..., 3:] / 255
    p = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); al = np.clip(p[..., 3:], 1, 255) / 255
    return np.dstack([np.clip(p[..., :3] / al, 0, 255), np.clip(p[..., 3], 0, 255)]).astype(np.uint8)


class Video:
    def __init__(self, n, ep=None):
        self.n = n; rnd = random.Random(6200 + n); top, bot = RK.palette(PAL, n, ep); self.ac = K.ints(K.mix(top, (255, 255, 255), .2))
        self.bg = K.background(K.mix(top, bot, .3), K.mix(bot, (0, 0, 0), .45), .3); t = 0.0; self.rounds = []; used = set()
        for ri, ((co, ro), mem, se) in enumerate(ROUNDS):
            pool = [x for x in ITEMS if x not in used]; its = rnd.sample(pool, co * ro); used |= set(its)
            ce = min((W - 2 * GX) / co, (GB - GT) / ro); gx, gy = (W - ce * co) / 2, GT + (GB - GT - ce * ro) / 2
            miss = rnd.randrange(co * ro); tl = RK.tile(int(ce) - 14); tq = RK.tile(int(ce) - 14, (255, 235, 150))
            pos = [(gx + (i % co + .5) * ce, gy + (i // co + .5) * ce) for i in range(co * ro)]
            full = self.bg.copy(); gap = self.bg.copy(); cov = self.bg.copy()
            for i, (x, y) in enumerate(pos):
                e = em(its[i], ce * .66); K.blit(full, tl, x, y); K.blit(full, e, x, y - 2); K.blit(cov, tl, x, y)
                if i == miss: K.blit(gap, tq, x, y); K.put(gap, "?", int(ce * .6), (120, 70, 0), y - 4, 0, cx=x)
                else: K.blit(gap, tl, x, y); K.blit(gap, e, x, y - 2)
            d = cv2.GaussianBlur(cv2.resize(gap, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 2.5); dark = (cv2.resize(d, (W, H)).astype(np.float32) * .3).astype(np.uint8)
            hero = em(its[miss], 300); t0 = t + (0 if ri == 0 else .3)
            self.rounds.append(dict(its=its, miss=miss, pos=pos, ce=ce, full=full, gap=gap, cov=cov, dark=dark, hero=hero, mem=mem, se=se,
                                    start=t, mend=t0 + mem, ask=t0 + mem + COVER, tr=t0 + mem + COVER + se, end=t0 + mem + COVER + se + RK.REVEAL[ri]))
            t = self.rounds[-1]["end"]
        self.dur = round((t + RK.END) * FPS) / FPS; self.cf = RK.Confetti(n, [r["tr"] + .2 for r in self.rounds], self.ac)

    def frame(self, t):
        ri = next((i for i, q in enumerate(self.rounds) if t < q["end"]), len(self.rounds) - 1); r = self.rounds[ri]; u = t - r["start"]
        if t >= self.rounds[-1]["end"]:
            f = self.rounds[-1]["dark"].copy(); RK.endcard(f, C.ease_out((t - self.rounds[-1]["end"]) / .3), self.ac); return f
        if ri and u < .3: p = C.ease_out(u / .3); f = cv2.addWeighted(self.bg, 1 - p, r["full"], p, 0)
        elif t < r["mend"]: f = r["full"].copy()
        elif t < r["ask"]:                                           # kurz zudecken: Tasten ohne Bild
            p = (t - r["mend"]) / COVER; f = r["cov"].copy() if p < .75 else cv2.addWeighted(r["cov"], (1 - p) * 4, r["gap"], 1 - (1 - p) * 4, 0)
        elif t < r["tr"]: f = r["gap"].copy()
        else:
            e = C.ease_io((t - r["tr"]) / .3); f = cv2.addWeighted(r["gap"], 1 - e, r["dark"], e, 0); x, y = r["pos"][r["miss"]]
            cx, cy = x + (W / 2 - x) * e, y + (980 - y) * e; f = RK.glow(f, cx, cy, 300 * e + 60, self.ac)
            cv2.circle(f, (int(x), int(y)), int(r["ce"] * .62), self.ac, 10, cv2.LINE_AA); K.blit(f, r["hero"], cx, cy, 1, (r["ce"] * .66 / 300) + (1.15 - r["ce"] * .66 / 300) * e)
            self.cf.draw(f, t, cx=W / 2, cy=980)
        RK.dots(f, ri, self.ac)
        if t < r["mend"]: RK.header(f, f"REMEMBER ALL {len(r['its'])}!", u, ri); RK.timer(f, r["mend"] - t, r["mem"], (255, 220, 90))
        elif t < r["ask"]: RK.header(f, "WHAT'S MISSING?", 9, 0)
        elif t < r["tr"]: RK.header(f, "WHAT'S MISSING?", 9, 0); RK.timer(f, r["tr"] - t, r["se"], self.ac)
        else: q = C.ease_out((t - r["tr"] - .1) / .3); RK.answer(f, "THIS ONE!", "Did you remember it?", q)
        return f

    def audio(self, path):
        S = K.Sound(self.dur, self.n); RK.round_audio(S, self.rounds)
        for r in self.rounds:
            for k in range(4): S.bell(r["start"] + .1 + k * .7, K.note(k * 2 + 5), .3, .08)
            S.down(r["mend"], .18)
        S.save(path)


HEADS = ["What's Missing? Test Your Memory 🧠", "One Thing Disappears – Which One? 🧠", "Remember Them All? 1 Goes Missing 👀", "Memory Test: Spot What's Gone 🧠", "Can You Remember 12 Things In 3 Seconds? 🧠", "Look, Remember, Find What's Missing 👀", "Your Brain vs 3 Seconds 🧠", "Which One Vanished? 3 Rounds 👀", "Round 3 Has 12 Things – What's Missing? 🧠", "Quick Memory Test – 3 Rounds 🧠", "Something Is Gone. What? 👀", "How Good Is Your Memory? 🧠", "Remember The Grid, Then Find The Gap 👀", "1 Item Disappears – Did You Notice? 🧠", "Brain Check: What Was There? 🧠", "Memory Game: Can You Get 3/3? 👀"]
# 24.12.2026: Titel-Liste von Gemini (Auftrag 018_titel), von Claude geprueft (keine unbelegten Behauptungen, passt zum Format)
HEADS += ["Spot The Hidden Gap Across 3 Rounds 🔍", "Can You Name The Missing Icon? 🎯", "Name The Object Behind The Question Mark ❓", "Three Fast Memory Rounds To Solve ⚡", "Watch The Grid Closely Before It Blinks 👁️", "Can You Score 3 Out Of 3 Right Here? 🏆", "Recall The Picture That Just Vanished 🖼️", "Six, Nine, And Twelve Items To Track 🔢", "Which Picture Replaced The Question Mark? ❓", "Track The Board And Name The Lost Item 🕵️", "Can You Solve All Three Memory Puzzles? 🧩", "A Quick Visual Recall Drill For You 💡", "Can You Beat The 12-Item Final Round? 🔥", "Notice What Changed On The Screen 📱", "Find The Vanished Symbol In Time ⏳", "Try To Get A Perfect 3/3 On This Quiz 🎯", "Keep Your Eyes On Every Single Square 🔎", "What Replaced The Empty Question Box? 📦", "Test Your Visual Recall In 3 Rounds ⏱️", "Can You Identify Every Missing Picture? 🤔", "Find The Missing Symbol In Round Two ✌️", "A Three-Stage Observation Challenge 🧐", "One Tile Is Empty – Do You Know Which? 🧩", "Watch Carefully Before The Board Clears 🕹️", "Three Rounds Of Quick Visual Memory 📊", "Did You Catch The Item That Vanished? 🔍", "How Many Of The 3 Rounds Can You Solve? 🔢", "Look At The Grid Before It Changes 🖼️", "Find The Picture Hiding Under The Mark ❓", "Can You Track All Nine Items In Round 2? 🎯", "Short Visual Memory Workout Today 💪", "Name What Disappeared From The Screen 💻", "Spot The One Image That Was Removed 🗑️", "Can You Recall The Lost Symbol Quickly? ⚡", "A Fast Recall Challenge In Three Steps 🪜", "What Took The Place Of The Question Mark? 🕵️", "Test Your Eyes On This Disappearing Board 🎯", "Can You Spot What Is No Longer There? 👁️", "Watch The Board Shrink By One Item 📉", "Three Levels Of Visual Recall Practice 📋", "Spot The Single Missing Picture Below 👇", "Can You Remember All 6 Starting Items? 🍎", "Do You Know What Round 2 Left Out? 🧩", "Three Picture Puzzles In Under A Minute ⌛", "Can You Keep Track Of All 12 Symbols? 📌", "Watch Closely And Identify The Blank 🔲", "Tell Me What Was In That Empty Slot 📍", "Can You Find What Left The Screen? 💨", "Guess The Lost Emoji In 3 Rounds 🎮", "Track The Icons And Solve The Riddle 🧩", "Did Your Brain Notice The Missing Tile? 💡", "Quick Picture Recall Test In 3 Rounds 📋", "How Many Rounds Can You Get Correct? 🎯", "Focus On The Board Before It Changes 🧐", "Can You Solve The 12-Item Memory Board? 🗂️", "Check Your Visual Focus In Three Steps 🔎", "One Picture Disappeared – Name It Now ⏰", "Which One Was In The Question Spot? ❓", "Solve Three Disappearing Emoji Boards 🧩", "Memorize The Grid Before A Piece Leaves 🚪", "Track The Symbols Before They Fade Away 🌫️", "Look Fast And Name The Missing Graphic 🎨", "Can You Recall All Three Disappeared Items? 📋", "Test Your Short-Term Visual Retention ⏱️", "What Was Sitting In That Empty Space? 🪑", "Three Grid Rounds: What Was Removed? ❌", "Did You Spot The Gap In Round One? ☝️", "Can You Get Full Marks On This Recall Test? 💯", "Check If You Can Name Every Hidden Tile 🕵️", "A Fast Disappearing Picture Drill 🏃", "What Belongs In That Marked Square? 🔲", "Test How Well You Retain Visual Details 🎯", "Can You Spot The Missing Piece In Round 3? 🧩", "Three Hidden Emoji Rounds To Beat 🕹️", "Can You Name The Vanished Icon In Round 1? 🥇", "Name The One Item That Left The Screen 📺", "Solve The Missing Tile In Three Stages 🪜", "Can You Complete All Three Image Tests? 📝", "What Stood There Just A Second Ago? 🕰️", "Find Out What Disappeared From The Frame 🖼️", "Can You Solve The 9-Item Grid In Time? ⏳", "Watch The Board And Spot The Empty Box 📦", "Track The Layout Before One Item Drops 📉", "What Replaces The Question Sign In Round 3? ❓", "Can You Pass All 3 Visual Recall Rounds? 🏅", "Name The Item That Faded From The Grid 🌫️", "Can You Name The Lost Tile In Round 3? 🏁"]
TAILS = ["", "#shorts", "| Score Yourself /3", "| Comment Your Score"]


def make(ep, out, preview=None):
    if preview is None: K.render(Video(ep["n"], ep), out)
    t = RK.titles(HEADS, TAILS, ep["n"], ep.get("tshift", 0)); t = t if "#shorts" in t else t + " #shorts"
    desc = ("Remember all the items, then one disappears. Which one is missing? 3 rounds, each with more items. Comment your score (1/3, 2/3 or 3/3)! 👇\n\n"
            "Emoji: Noto Color Emoji (SIL Open Font License).\n\n#shorts #memorytest #brainteaser #whatsmissing #puzzle")
    return {"title": t[:100], "description": desc, "tags": ["memory test", "what's missing", "brain teaser", "puzzle", "brain game", "memory game"], "kids": "no"}


if __name__ == "__main__": K.cli(lambda n: Video(n), lambda v: dict(dauer=v.dur, runden=[(len(r["its"]), r["its"][r["miss"]]) for r in v.rounds]))
