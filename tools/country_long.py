"""Pick A Country – langes Video (1920x1080, ~8-9 Min): World Flag Championship.
30 Länder -> 6 Gruppen (Top 2 weiter) -> 2 Halbfinals (Top 3 weiter) -> Finale -> Weltmeister + Statistik.
Reiner Zufall, keine politische Aussage. Usage: python3 tools/country_long.py OUT.mp4 --seed N [--preview 3,60,400] [--no N]"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
from country import FLAGS, flag_img, emoji

W, H, FPS = 1920, 1080, 30
CX, CY, AR, RB = 640, 560, 440, 50
WHITE, GOLD, MUTED, RED, GREEN = (250, 248, 240), (255, 208, 70), (165, 178, 205), (255, 105, 100), (95, 225, 135)
THEMES = [((10, 22, 48), (28, 48, 92)), ((32, 14, 44), (72, 30, 82)), ((10, 38, 36), (22, 82, 72)), ((44, 24, 12), (92, 52, 26))]
INTRO, CARD, AFTER = 14.0, 5.0, 4.0
LEN = {"group": 34.0, "semi": 50.0, "final": 85.0}


def fit_match(teams, seed, length):
    """Schaden so anpassen, dass der Kampf fast in Echtzeit läuft (kein starkes Zeitraffer/Zeitlupe)."""
    dmg, best = 1.0, None
    for i in range(10):
        m = Match(teams, seed + 1000 * i, length, dmg); r = m.end / length
        if best is None or abs(math.log(r)) < abs(math.log(best.end / length)): best = m
        if .88 < r < 1.15: break
        dmg = C.clamp(dmg * r ** .9, .12, 3)
    return best


class Match:
    """Physik-Kampf; liefert Verlauf + Ausscheidungsreihenfolge. Zeit wird auf `length` skaliert."""
    def __init__(self, teams, seed, length, dmg=1.0):
        rng = random.Random(seed); k = len(teams); self.teams = teams; self.length = length
        ang = np.linspace(0, 2 * np.pi, k, endpoint=False) + rng.random()
        pos = np.stack([CX + 270 * np.cos(ang), CY + 270 * np.sin(ang)], 1); va = [rng.uniform(0, 6.283) for _ in range(k)]
        vel = np.stack([np.cos(va), np.sin(va)], 1) * 420; hp = np.full(k, 100.0); alive = np.ones(k, bool)
        dt = 1 / 120; t = 0.0; cool = {}; self.hist = []; self.out = []; self.hits = []
        self.hitcount = [0] * k
        while alive.sum() > 1 and t < 240:
            arena = max(225, AR - t * 190 / length); na = int(alive.sum()); spd = 400 + (k - na) * 35
            ids = np.nonzero(alive)[0]
            for i in ids:
                pos[i] += vel[i] * dt; d = pos[i] - (CX, CY); dist = math.hypot(*d)
                if dist + RB > arena:
                    nrm = d / dist; vn = vel[i] @ nrm
                    if vn > 0: vel[i] -= 2 * vn * nrm
                    pos[i] = (CX, CY) + nrm * (arena - RB)
                    a = rng.uniform(-.12, .12); c, s = math.cos(a), math.sin(a); vel[i] = [vel[i][0] * c - vel[i][1] * s, vel[i][0] * s + vel[i][1] * c]
                vel[i] *= spd / max(1e-6, math.hypot(*vel[i]))
            for x in range(len(ids)):
                for y in range(x + 1, len(ids)):
                    i, j = ids[x], ids[y]
                    if not (alive[i] and alive[j]): continue
                    dv = pos[j] - pos[i]; dist = math.hypot(*dv)
                    if 0 < dist < 2 * RB:
                        nrm = dv / dist; rv = (vel[j] - vel[i]) @ nrm
                        if rv < 0:
                            vel[i] += rv * nrm; vel[j] -= rv * nrm
                            if cool.get((i, j), -1) < t:
                                cool[(i, j)] = t + .3; lo, wi = (i, j) if rng.random() < .5 else (j, i)
                                hp[lo] -= dmg * rng.uniform(9, 22) * (1 + max(0, t - length * .8) / 20); self.hitcount[wi] += 1
                                self.hits.append((t, rng.choice([392, 440, 523, 587]), .32))
                                if hp[lo] <= 0: alive[lo] = False; self.out.append((t, int(lo)))
                        ov = 2 * RB - dist; pos[i] -= nrm * ov / 2; pos[j] += nrm * ov / 2
            self.hist.append((pos.copy(), hp.copy(), alive.copy(), arena)); t += dt
        self.winner = int(np.nonzero(alive)[0][0]); self.end = t; self.scale = length / t
        self.rank = [self.winner] + [i for _, i in reversed(self.out)]          # Platz 1..k (Index in teams)
        self.out = [(a * self.scale, i) for a, i in self.out]; self.hits = [(a * self.scale, f, v) for a, f, v in self.hits]

    def at(self, t): return self.hist[min(len(self.hist) - 1, max(0, int(t / self.scale * 120)))]


class Video:
    def __init__(self, seed, no=1):
        self.seed, self.no = seed, no; rng = random.Random(seed); teams = list(range(30)); rng.shuffle(teams)
        self.names = [f[0] for f in FLAGS]; self.spr = [flag_img(k, c, RB * 2) for _, k, c in FLAGS[:30]]; self.big = [flag_img(k, c, 260) for _, k, c in FLAGS[:30]]
        self.small = [s.resize((46, 46), Image.LANCZOS) for s in self.spr]; self.mid = [s.resize((64, 64), Image.LANCZOS) for s in self.spr]
        self.groups = [sorted(teams[i * 5:i * 5 + 5]) for i in range(6)]; self.matches = []; self.seg = []; t = INTRO
        def add(kind, label, tm, adv, sd):
            nonlocal t
            m = fit_match(tm, sd, LEN[kind]); self.matches.append(m); m.kind, m.label, m.adv = kind, label, adv
            m.t0 = t; m.start = t + CARD; m.stop = m.start + m.length; m.t1 = m.stop + (AFTER if kind != "final" else 2.5); t = m.t1
            return [tm[i] for i in m.rank[:adv]]
        q = [add("group", f"GROUP {'ABCDEF'[g]}", self.groups[g], 2, seed * 31 + g) for g in range(6)]
        s1 = [q[0][0], q[1][1], q[2][0], q[3][1], q[4][0], q[5][1]]; s2 = [q[0][1], q[1][0], q[2][1], q[3][0], q[4][1], q[5][0]]
        f = add("semi", "SEMI-FINAL 1", s1, 3, seed * 31 + 11) + add("semi", "SEMI-FINAL 2", s2, 3, seed * 31 + 12)
        self.finalists = f; self.champ = add("final", "THE FINAL", f, 1, seed * 31 + 21)[0]; self.tend = t; self.dur = t + 18
        self.sfx = []
        for m in self.matches:
            self.sfx += [(m.start + a, b, v) for a, b, v in m.hits] + [(m.start + a, 196, .8) for a, _ in m.out] + [(m.stop, 784, .8), (m.stop + .12, 1046, .8)]
        th = THEMES[seed % 4]; self.bgs = []
        for q_ in range(3):  # Gruppen / Halbfinal / Finale
            a, b = th if q_ == 0 else THEMES[(seed + q_) % 4]
            y = np.linspace(0, 1, H)[:, None, None]; arr = np.array(a) * (1 - y) + np.array(b) * y
            self.bgs.append(Image.fromarray(np.broadcast_to(arr, (H, W, 3)).astype(np.uint8)).convert("RGBA"))
        self.cache = {}
        wins = [0] * 30
        for m in self.matches:
            for i, tm in enumerate(m.teams): wins[tm] += m.hitcount[i]
        self.total_hits = wins

    def txt(self, f, s, font, size, col, x, y, st=0, a=1.0, center=True, scale=1.0):
        C.paste(f, C.text_sprite(s, font, size, col, st), x, y, alpha=a, scale=scale, center=center)

    def ltxt(self, f, s, font, size, col, x, y):
        ImageDraw.Draw(f).text((x, y), s, font=C.font(font, size), fill=col, anchor="lm")

    def panel(self, m, n_out):
        """rechte Seitenleiste (gecacht pro Stand)."""
        key = (id(m), n_out)
        if key in self.cache: return self.cache[key]
        p = Image.new("RGBA", (680, 960), (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle([0, 0, 679, 959], 34, fill=(0, 0, 0, 115))
        d.text((40, 58), m.label, font=C.font(C.F_BLACK, 52), fill=GOLD, anchor="lm")
        d.text((40, 108), "Winner takes the title" if m.kind == "final" else f"Last {m.adv} standing go through", font=C.font(C.F_MED, 30), fill=MUTED, anchor="lm")
        gone = [i for _, i in m.out[:n_out]]; live = [i for i in range(len(m.teams)) if i not in gone]; y = 170
        for i in live + list(reversed(gone)):
            tm = m.teams[i]; dead = i in gone; place = len(m.teams) - gone.index(i) if dead else None; thru = dead and place <= m.adv
            d.rounded_rectangle([28, y, 652, y + 74], 18, fill=(255, 255, 255, 12 if dead and not thru else 34))
            s = self.mid[tm].copy()
            if dead and not thru: s.putalpha(s.getchannel("A").point(lambda v: v // 3))
            p.alpha_composite(s, (42, y + 5)); d.text((126, y + 38), self.names[tm].title(), font=C.font(C.F_BOLD, 36), fill=MUTED if dead and not thru else WHITE, anchor="lm")
            st = ("THROUGH" if m.kind != "final" else "2ND") if thru else (f"OUT · {place}TH" if place and place > 3 else (f"OUT · {['', '1ST', '2ND', '3RD'][place]}" if place else ""))
            if st: d.text((634, y + 38), st, font=C.font(C.F_BLACK, 28), fill=GREEN if thru else RED, anchor="rm")
            y += 86
        # bisher qualifiziert
        done = [q for q in self.matches if q.stop <= m.t0 + .01 and q.kind == m.kind]
        if m.kind == "group" and done:
            d.text((40, 660), "ALREADY THROUGH", font=C.font(C.F_BLACK, 28), fill=GREEN, anchor="lm"); j = 0
            for q in done:
                for i in q.rank[:q.adv]:
                    tm = q.teams[i]; x, yy = 40 + (j % 2) * 305, 692 + (j // 2) * 50; p.alpha_composite(self.small[tm], (x, yy)); d.text((x + 56, yy + 23), self.names[tm].title(), font=C.font(C.F_SEMI, 25), fill=WHITE, anchor="lm"); j += 1
        if len(self.cache) > 40: self.cache.clear()
        self.cache[key] = p; return p

    def bg_for(self, kind): return self.bgs[{"group": 0, "semi": 1, "final": 2}[kind]].copy()

    def intro(self, t):
        f = self.bgs[0].copy(); n = int(C.clamp((t - .2) / 2.2) * 30)
        self.txt(f, "WORLD FLAG CHAMPIONSHIP", C.F_BLACK, 104, GOLD, W // 2, 120, 5)
        self.txt(f, "30 countries · 9 battles · 1 champion", C.F_BOLD, 48, WHITE, W // 2, 215)
        for j, tm in enumerate([x for g in self.groups for x in g][:n]):
            x, y = 210 + (j % 10) * 166, 345 + (j // 10) * 185; f.alpha_composite(self.spr[tm], (x - 50, y - 50)); self.txt(f, self.names[tm].title(), C.F_SEMI, 25, WHITE, x, y + 76)
        if t > 3: self.txt(f, "PICK YOUR COUNTRY NOW!", C.F_BLACK, 92, WHITE, W // 2, 900, 5, C.clamp((t - 3) * 2), scale=1 + .03 * math.sin(t * 6))
        if t > 5: self.txt(f, f"Groups start in {max(1, math.ceil(INTRO - t))}", C.F_BOLD, 44, MUTED, W // 2, 990)
        return f

    def card(self, m, t):
        f = self.bg_for(m.kind); a = C.ease_out(min(1, t / .5)); self.txt(f, m.label, C.F_BLACK, 150, GOLD, W // 2, 270, 6, a, scale=.85 + .15 * a)
        self.txt(f, "Winner becomes champion" if m.kind == "final" else f"{len(m.teams)} countries – the last {m.adv} go through", C.F_BOLD, 50, WHITE, W // 2, 400, 0, a)
        k = len(m.teams); gap = 300 if k <= 5 else 270
        for j, tm in enumerate(m.teams):
            x = W // 2 + (j - (k - 1) / 2) * gap; q = C.ease_out(C.clamp((t - .3 - j * .15) / .4))
            if q > 0: C.paste(f, self.big[tm].resize((190, 190), Image.BILINEAR), int(x), 620, alpha=q, scale=.7 + .3 * q, center=True); self.txt(f, self.names[tm].title(), C.F_BOLD, 34, WHITE, int(x), 755, 0, q)
        if t > 2: self.txt(f, "Is your country here?" if m.kind == "group" else "Who do you pick now?", C.F_BLACK, 64, WHITE, W // 2, 910, 3)
        return f

    def battle(self, m, t):
        """t relativ zu m.start"""
        tt = min(t, m.length); pos, hp, alive, arena = m.at(tt); f = self.bg_for(m.kind); d = ImageDraw.Draw(f)
        if t >= m.length: pos, hp, alive, arena = m.hist[-1]
        d.ellipse([CX - arena, CY - arena, CX + arena, CY + arena], outline=WHITE, width=8)
        for i, tm in enumerate(m.teams):
            if not alive[i]: continue
            x, y = pos[i]; f.alpha_composite(self.spr[tm], (int(x - RB), int(y - RB))); fr = max(0, hp[i]) / 100
            d.rectangle([x - 42, y + RB + 6, x + 42, y + RB + 15], fill=(0, 0, 0)); d.rectangle([x - 42, y + RB + 6, x - 42 + 84 * fr, y + RB + 15], fill=GREEN if fr > .4 else RED)
        n_out = sum(1 for a, _ in m.out if a <= tt + 1e-6) if t < m.length else len(m.out)
        f.alpha_composite(self.panel(m, n_out), (1190, 60))
        self.txt(f, f"{len(m.teams) - n_out} LEFT", C.F_BLACK, 58, WHITE, CX, 64, 3)
        if n_out and t < m.length:
            a0, i = m.out[n_out - 1]; age = tt - a0
            if age < 2.2: self.txt(f, f"{self.names[m.teams[i]]} " + ("IS OUT!" if len(m.teams) - n_out + 1 > m.adv else "FINISHES 2ND" if n_out == len(m.teams) - 1 else "GOES THROUGH IN 3RD"), C.F_BLACK, 50, RED if len(m.teams) - n_out + 1 > m.adv else GREEN, CX, 1040, 4, 1 - C.clamp((age - 1.7) / .5))
        if t >= m.length:
            w = m.teams[m.winner]; q = C.ease_out(min(1, (t - m.length) / .5)); C.rrect(f, (CX - 430, 420, CX + 430, 720), 40, fill=(0, 0, 0, int(205 * q)))
            self.txt(f, f"{self.names[w]} WINS" + (" THE FINAL!" if m.kind == "final" else f" {m.label}!"), C.F_BLACK, 50, GOLD, CX, 500, 3, q); thr = [self.names[m.teams[i]].title() for i in m.rank[:m.adv]]
            if m.adv > 1: self.txt(f, "Through: " + ", ".join(thr), C.F_BOLD, 34, WHITE, CX, 590, 0, q)
            if m.kind == "semi" or m.kind == "group": self.txt(f, "Still in? Keep watching!", C.F_SEMI, 32, MUTED, CX, 655, 0, q)
        return f

    def end(self, t):
        f = self.bgs[2].copy(); q = C.ease_out(min(1, t / .8)); self.txt(f, "WORLD FLAG CHAMPION", C.F_BLACK, 96, GOLD, W // 2, 110, 5, q)
        C.paste(f, self.big[self.champ], W // 2, 320, alpha=q, scale=.7 + .3 * q, center=True); self.txt(f, self.names[self.champ], C.F_BLACK, 110, WHITE, W // 2, 530, 5, q)
        fin = self.matches[-1]; top = [fin.teams[i] for i in fin.rank]
        if t > 2:
            for j, tm in enumerate(top[:6]):
                x = 260 + j * 280; C.rrect(f, (x - 125, 630, x + 125, 830), 24, fill=(0, 0, 0, 110)); f.alpha_composite(self.spr[tm], (x - 50, 645)); self.txt(f, f"{j + 1}. {self.names[tm].title()}", C.F_BOLD, 28, WHITE, x, 775)
                self.txt(f, f"{self.total_hits[tm]} hits won", C.F_MED, 22, MUTED, x, 808)
        if t > 5: self.txt(f, "Where did YOUR country finish? Comment it!", C.F_BLACK, 58, WHITE, W // 2, 920, 4)
        if t > 7: self.txt(f, "Random simulation, just for fun · new flag battles every day", C.F_MED, 30, MUTED, W // 2, 1000)
        return f

    def frame(self, t):
        if t < INTRO: return self.intro(t)
        for m in self.matches:
            if t < m.start: return self.card(m, t - m.t0)
            if t < m.t1: return self.battle(m, t - m.start)
        return self.end(t - self.tend)

    def thumbnail(self, out):
        th = self.bgs[self.seed % 3].copy(); tm = [x for g in self.groups for x in g]
        for j, x in enumerate(tm[:12]):
            a = j * math.tau / 12; s = self.big[x].resize((200, 200), Image.LANCZOS); th.alpha_composite(s, (int(1330 + 400 * math.cos(a) - 100), int(540 + 390 * math.sin(a) - 100)))
        C.paste(th, C.shadowed(C.text_sprite("30", C.F_BLACK, 330, GOLD, 8)), 450, 330); C.paste(th, C.shadowed(C.text_sprite("FLAGS", C.F_BLACK, 170, WHITE, 8)), 450, 590); C.paste(th, C.shadowed(C.text_sprite("1 CHAMPION", C.F_BLACK, 100, WHITE, 6)), 450, 760); C.paste(th, C.shadowed(C.text_sprite("VS", C.F_BLACK, 170, WHITE, 8)), 1330, 540)
        th.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out)


TITLES = ["30 Countries, 9 Battles, 1 Champion – World Flag Championship", "Which Country Wins The Flag Championship? 30 Enter, 1 Leaves",
          "World Flag Championship: Can Your Country Survive The Groups?", "30 Flags Fight For One Title – Pick Your Country",
          "From Group Stage To Final: The Full Flag Championship", "Your Country vs The World – Full Flag Tournament"]

def meta(v):
    ts = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"; ch = "\n".join(f"{ts(m.t0)} {m.label.title()}" for m in v.matches)
    desc = ("30 countries start in six groups. The last two standing in each group go through to the semi-finals, then only six reach the final. Pick your country and comment where it finished!\n\n"
            f"0:00 Pick your country\n{ch}\n{ts(v.tend)} Champion & final ranking\n\nCountries: " + ", ".join(sorted(n.title() for n in v.names[:30])) +
            ".\n\nRandom computer simulation just for fun – no political meaning. Made by Pick A Country.\n\n#countryballs #flags #simulation")
    return {"title": f"{TITLES[(v.no - 1) % len(TITLES)]}" + (f" #{v.no}" if v.no > 1 else ""), "description": desc, "tags": ["country battle", "countryballs", "flag battle", "flag tournament", "pick a country", "simulation", "marble tournament"], "kids": "no"}


def render(out, seed, no=1, preview=None):
    v = Video(seed, no)
    if preview is not None:
        for t in preview: v.frame(t).convert("RGB").save(f"{out}_{t:06.1f}.png")
        v.thumbnail(out + "_thumb.png"); return v
    wav = out + ".wav"; C.music(wav, v.dur + .5, "tension" if seed % 2 else "epic", seed); C.add_sfx(wav, v.sfx); tmp = out + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "1000k",
                          "-maxrate", "1300k", "-bufsize", "2M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for k in range(int(v.dur * FPS)): p.stdin.write(v.frame(k / FPS).convert("RGB").tobytes())
    p.stdin.close(); ok = p.wait() == 0; os.remove(wav)
    if ok: os.replace(tmp, out)
    v.thumbnail(out.replace(".mp4", "") + "_thumb.png"); return v


if __name__ == "__main__":
    g = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    pv = g("--preview", None); v = render(sys.argv[1], int(g("--seed", 1)), int(g("--no", 1)), [float(x) for x in pv.split(",")] if pv else None)
    print("Sieger", v.names[v.champ], "Dauer", round(v.dur), [round(m.end) for m in v.matches]); print(meta(v)["title"]); print(meta(v)["description"])
