#!/usr/bin/env python3
"""Endkontrolle vor dem Einreihen: nur Ja/Nein-Fragen, kein «sieht gut aus» (Idee aus ECC «loop-design-check», eigener Code, 01.01.2027).
  python3 tools/endkontrolle.py EINTRAEGE.json [weitere.json]      gleiche Datei wie fuer warteschlange.py rein
Ende 0 = alles Ja, 1 = mindestens ein Nein, 2 = drittes Nein fuer denselben Termin: aufhoeren und Gzim fragen.
Die Grenzen hier nie lockern, damit ein Video durchkommt. Das Video verbessern oder fragen. Aendert und loescht nichts."""
import collections, datetime as dt, hashlib, json, os, re, subprocess, sys
import cv2, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ZAEHLER = os.environ.get("ENDKONTROLLE_ZAEHLER", "/tmp/endkontrolle_versuche.json")
KLEIN = {"neverfull", "onewontfit", "numberknows"}                             # Upload bricht ueber 10 MB ab
VERBOTEN = re.compile(r"only\s+\d+(\.\d+)?\s*%|\d+(\.\d+)?\s*%\s+(of people )?(fail|can'?t|cannot)|guaranteed|100%", re.I)
Z = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
kern = lambda t: re.sub(r"[^a-z0-9]+", " ", re.sub(r"#\w+", "", t.lower())).strip()

def film(p):
    cap = cv2.VideoCapture(p); fps = cap.get(5) or 0; B = []; vor = None; D = []; hell = []; w, h = int(cap.get(3)), int(cap.get(4))
    while True:
        ok, b = cap.read()
        if not ok: break
        k = cv2.resize(b, (108, 192), interpolation=cv2.INTER_AREA); D.append(0 if vor is None else float(cv2.absdiff(k, vor).mean())); hell.append(float(k.std())); vor = k
    return w, h, fps, np.array(D), np.array(hell)

def ton(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    I, P = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", e), re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", e)
    return (float(I[-1]), float(P[-1])) if I and P else None

def pruefen(j, alle, log):
    N = []; p = j["file"] if os.path.isabs(j["file"]) else os.path.join(R, j["file"])
    if not os.path.exists(p): return ["Datei fehlt: " + j["file"]]
    w, h, fps, D, hell = film(p); n = len(D)
    if not n or not fps: return ["Video nicht lesbar"]
    s = n / fps; f = round(fps)
    if (w, h) != (1080, 1920): N.append(f"Format {w}x{h} statt 1080x1920")
    if fps < 29: N.append(f"nur {fps:.0f} Bilder pro Sekunde")
    if not 5 <= s <= 60: N.append(f"Laenge {s:.1f} s, erlaubt 5 bis 60")
    if hell[0] < 5: N.append("erstes Bild ist leer oder einfarbig")
    if D[1:f + 1].max(initial=0) < .05: N.append("erste Sekunde steht still")
    a = lang = 0
    for x in D[1:]:
        a = a + 1 if x < .02 else 0; lang = max(lang, a)
    if lang > 2 * f: N.append(f"Standbild {lang / fps:.1f} s, erlaubt 2")
    a = lang = 0
    for x in hell:
        a = a + 1 if x < 5 else 0; lang = max(lang, a)
    if lang > f // 2: N.append(f"leeres Bild {lang / fps:.1f} s")
    t = ton(p)
    if not t: N.append("keine Tonspur")
    else:
        if not -30 <= t[0] <= -8: N.append(f"Lautstaerke {t[0]} LUFS, erlaubt -30 bis -8")
        if t[1] > 1.5: print(f"     Hinweis: Tonspitze {t[1]} dB bei {j['title'][:40]} (kein Nein, bei Spot It bisher ohne sichtbaren Schaden)")
    mb = os.path.getsize(p) / 1e6
    if j["channel"] in KLEIN and mb >= 10: N.append(f"{mb:.1f} MB, muss unter 10 sein")
    T = j["title"]
    if not 0 < len(T) <= 100: N.append(f"Titel hat {len(T)} Zeichen")
    if VERBOTEN.search(T): N.append("Titel mit unbelegter Behauptung")
    for x in log:
        if x["channel"] != j["channel"] or x["date"].startswith("REPLACED") or x["date"][:16] == j["date"][:16] or x.get("file") == j["file"]: continue
        try: tage = abs((Z(x["date"]) - Z(j["date"])).total_seconds()) / 86400
        except ValueError: continue
        if tage < 14 and kern(x["title"]) == kern(T): N.append(f"gleicher Titel schon am {x['date'][:10]}"); break
    return N

def main(dateien):
    E = []
    for d in dateien: x = json.load(open(d)); E += x if isinstance(x, list) else [x]
    log = json.load(open(f"{R}/log/scheduled.json")); V = json.load(open(ZAEHLER)) if os.path.exists(ZAEHLER) else {}; schlecht = stopp = 0; summen = {}
    planung = {(x["channel"], x["date"][:16]) for x in E}
    for x in json.load(open(f"{R}/lager/warteschlange.json")): planung.add((x["channel"], x["date"][:16]))
    proTag = collections.Counter((c, d[:10]) for c, d in planung)
    for j in E:
        N = pruefen(j, E, log); p = j["file"] if os.path.isabs(j["file"]) else os.path.join(R, j["file"])
        if os.path.exists(p):
            q = hashlib.sha256(open(p, "rb").read()).hexdigest()
            if q in summen: N.append("gleiches Video wie " + summen[q])
            summen.setdefault(q, j["title"])
        if proTag[j["channel"], j["date"][:10]] > 4: N.append("mehr als 4 pro Kanal und Tag")
        if any(k is not j and k["channel"] == j["channel"] and kern(k["title"]) == kern(j["title"]) for k in E): N.append("Titel zweimal in dieser Liste")
        key = j["channel"] + " " + j["date"][:16]
        if N: V[key] = V.get(key, 0) + 1; schlecht += 1; stopp += V[key] >= 3
        else: V.pop(key, None)
        print("NEIN" if N else "JA  ", key, j["title"][:60], *(["| " + "; ".join(N) + f" (Versuch {V[key]} von 3)"] if N else []), flush=True)
    json.dump(V, open(ZAEHLER, "w")); print(f"{len(E) - schlecht} von {len(E)} in Ordnung")
    if stopp: print("STOPP: dreimal Nein. Nicht weiterbauen, Gzim fragen.")
    return 2 if stopp else 1 if schlecht else 0

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
