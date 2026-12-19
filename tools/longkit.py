"""Helfer fuer lange Videos im neuen Standard (1920x1080): Hintergrund, Text, Ton in float32, Rendern in 2 Prozessen."""
import fcntl, math, os, subprocess, sys, wave
import multiprocessing as mp
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glowkit as K
W, H, FPS = 1920, 1080, 30

def background(top, bot, cx=.5, cy=.5):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.clip(np.hypot(xx - W * cx, (yy - H * cy) * 1.25) / 1250, 0, 1)[..., None]
    return np.clip(np.array(top, np.float32) * (1 - d) + np.array(bot, np.float32) * d + np.random.default_rng(1).uniform(-1.2, 1.2, (H, W, 1)), 0, 255).astype(np.uint8)

def left(f, s, size, col, x, cy, st=3, a=1.0, maxw=1000): sp = K.text(s, size, col, st, maxw); K.blit(f, sp, x + sp.shape[1] / 2, cy, a)
def right(f, s, size, col, x, cy, st=3, a=1.0, maxw=1000): sp = K.text(s, size, col, st, maxw); K.blit(f, sp, x - sp.shape[1] / 2, cy, a)

def sound(dur, seed): S = K.Sound(.1, seed); S.dur = dur; S.o = np.zeros((int((dur + 4) * S.sr), 2), np.float32); return S

def save(S, path):
    o = S.o[:int(S.dur * S.sr)]; n = o.copy()
    for d, g in ((.19, .17), (.31, .10)): k = int(d * S.sr); n[k:, 0] += g * o[:-k, 1]; n[k:, 1] += g * o[:-k, 0]
    n = np.tanh(n * min(9, .185 / float(np.sqrt((n[::7] ** 2).mean())))); n *= .8 / np.abs(n).max();   # gleichmaessig laut (~ -15 LUFS)
    k = int(.8 * S.sr); n[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(S.sr); w.writeframes((n * 32767).astype(np.int16).tobytes())

def pool(): return mp.get_context("forkserver").Pool(2)          # Suche nach Startwerten auf beiden Kernen

def _part(v, a, b, out):
    cv2.setNumThreads(1); v.seek(a)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "1", "-preset", "fast", "-crf", "23", "-maxrate", f"{min(1350, int(92.5e6 * 8 / v.dur / 1000 - 128))}k", "-bufsize", "4M", "-g", "60", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE); fcntl.fcntl(p.stdin, 1031, 1 << 20)      # groessere Leitung zu ffmpeg
    for i in range(a, b): p.stdin.write(v.frame(i / FPS).data)
    p.stdin.close(); sys.exit(p.wait())

def render(v, out):
    """v.frame(t), v.seek(bild), v.audio(wav), v.dur"""
    wav = out + ".wav"; v.audio(wav); n = int(v.dur * FPS); cut = n // 2; q = [mp.get_context("forkserver").Process(target=_part, args=(v, a, b, f"{out}.{i}.mp4")) for i, (a, b) in enumerate(((0, cut), (cut, n)))]
    for p in q: p.start()
    for p in q: p.join()
    assert all(p.exitcode == 0 for p in q)
    lst = out + ".txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(out)}.{i}.mp4'\n" for i in (0, 1)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out + ".tmp.mp4"], check=True)
    os.replace(out + ".tmp.mp4", out)
    for f in (wav, lst, out + ".0.mp4", out + ".1.mp4"): os.remove(f)
