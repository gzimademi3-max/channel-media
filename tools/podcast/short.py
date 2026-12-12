import sys, json, subprocess, numpy as np, soundfile as sf
sys.argv = [sys.argv[0], "lib"]
exec(open("src/render_ep.py").read().split("\nMAIN_MODE = True")[0])

SW, SH = 1080, 1920
pick = ["hook", "chart5", "chart10", "chart10b", "chart20", "chart30"]
segs = []
for ln in TL:
    if ln["scene"] in pick and not (ln["scene"] == "hook" and ln["i"] > 0) and ln["text"] != "Keep going." \
       and not ln["text"].startswith("So in our base case"):
        segs.append((ln["start"] - 0.15, ln["end"] + 0.25, ln))
# build short audio + time map
parts = []; tmap = []; t = 0.0
for s0, s1, ln in segs:
    a = audio[int(s0 * SR):int(s1 * SR)]; parts.append(a)
    tmap.append((t, t + len(a) / SR, s0, ln)); t += len(a) / SR
END = 3.0
parts.append(np.zeros(int(END * SR), np.float32))
short_audio = np.concatenate(parts); SDUR = len(short_audio) / SR
sf.write("short_voice.wav", short_audio, SR)

big = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
vs = cairo.ImageSurface(cairo.FORMAT_ARGB32, SW, SH)

def vframe(ts):
    cr = cairo.Context(vs); cr.set_source_rgb(*BG); cr.paint()
    g = cairo.RadialGradient(SW / 2, 700, 50, SW / 2, 700, 1100)
    g.add_color_stop_rgba(0, 0.13, 0.18, 0.28, 0.6); g.add_color_stop_rgba(1, 0, 0, 0, 0); cr.set_source(g); cr.paint()
    seg = next((m for m in tmap if m[0] <= ts < m[1]), None)
    # title
    text(cr, "RENT vs BUY", SW / 2, 260, 120, WHITE, 1, "c", fam=BIG)
    text(cr, "30 YEARS OF REAL MATH", SW / 2, 340, 52, GOLD, 1, "c", fam=BIG)
    if seg:
        src_t = seg[2] + (ts - seg[0]); fi = int(src_t * FPS)
        frame(fi, big); big.flush()
        cr.save(); sc = SW / W; cr.translate(0, 470); cr.scale(sc, sc)
        cr.rectangle(0, 0, W, 800); cr.clip()   # crop off bottom pills/subtitles of the 16:9 frame
        cr.set_source_surface(big, 0, 0); cr.paint(); cr.restore()
        ln = seg[3]; col = ALEX if ln["spk"] == "A" else SAM
        name = "ALEX (rents)" if ln["spk"] == "A" else "SAM (buys)"
        text(cr, name, SW / 2, 1080, 40, col, 1, "c", fam=BIG)
        for (c0, c1, c) in SUBS[ln["i"]]:
            if c0 - 0.02 <= src_t <= c1 + 0.02:
                words = c.split(); lines = []; cur = ""
                for wd in words:
                    if len(cur) + len(wd) + 1 > 26 and cur: lines.append(cur); cur = wd
                    else: cur = (cur + " " + wd).strip()
                lines.append(cur)
                for i, l in enumerate(lines[:4]):
                    text(cr, l, SW / 2, 1180 + i * 78, 64, WHITE, 1, "c")
                break
    else:
        k = ease((ts - tmap[-1][1]) / 0.5)
        text(cr, "WHO SHOULD BUY?", SW / 2, 900, 96, WHITE, k, "c", fam=BIG)
        text(cr, "4 WHAT-IFS FLIP THE WINNER", SW / 2, 990, 56, GOLD, k, "c", fam=BIG)
        card(cr, 140, 1080, SW - 280, 120, SAM, k, 60)
        text(cr, "FULL EPISODE ON THE CHANNEL", SW / 2, 1160, 52, BG, k, "c", fam=BIG)
    text(cr, "THE MONEY FORK", SW / 2, 1780, 44, MUTED, 1, "c", fam=BIG)
    return vs

if __name__ == "__main__":
    NFS = int(SDUR * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{SW}x{SH}", "-r", str(FPS), "-i", "-",
                           "-i", "short_voice.wav", "-i", "music.wav", "-filter_complex", "[2:a]volume=0.55[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", "short_rent_vs_buy.mp4"], stdin=subprocess.PIPE)
    for fi in range(NFS):
        s = vframe(fi / FPS); s.flush(); ff.stdin.write(bytes(s.get_data()))
    ff.stdin.close(); ff.wait(); print("short done", round(SDUR, 1))
