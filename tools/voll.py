#!/usr/bin/env python3
"""Private Kanalzahlen (Wiedergabe, Zuschauerkurven, Herkunft). Oeffentlich liegen sie nur verschluesselt, weil YouTube verlangt, dass solche Daten nur der Kanalinhaber sieht (02.01.2027).
  python3 tools/voll.py holen            holt /tmp/kanal-daten (Projekt ki-team, Zweig kanal-daten, vorher add_repo ki-team mit push), oeffnet neue Tage und sichert sie dort
  python3 tools/auswertung.py /tmp/kanal-daten/zahlen_voll/<Tag>.json      danach wie gewohnt, ebenso tools/weggewischt.py
Auf GitHub ruft yt_stats.py ablegen() auf: zahlen/<Tag>.json = nur was jeder auf YouTube sieht, voll/<Tag>.cms = alles, verschluesselt."""
import json, os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ORT = os.environ.get("KANAL_DATEN", "/tmp/kanal-daten"); ZERT = os.path.join(R, "data/voll_zert.pem")
OFFEN = ("id", "titel", "am", "aufrufe", "likes", "kommentare", "dauer")

def oeffentlich(d): return dict(stand=d["stand"], kanaele={k: dict(abos=c["abos"], aufrufe=c["aufrufe"], videos=[{a: v[a] for a in OFFEN if a in v} for v in c["videos"]], fehler=c.get("fehler")) for k, c in d["kanaele"].items()})
def cms(art, ein, *mehr): return subprocess.run(["openssl", "cms", "-" + art, "-binary", *mehr], input=ein, capture_output=True, check=True).stdout
def zu(b): return cms("encrypt", b, "-aes-256-cbc", "-outform", "DER", ZERT)
def auf(b, key): return cms("decrypt", b, "-inform", "DER", "-inkey", key)

def ablegen(d, out, tag):
    """out = .../zahlen; die vollen Zahlen kommen verschluesselt nach .../voll. Erst verschluesseln, dann schreiben: bei einem Fehler geht nichts Privates hinaus"""
    b = zu(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()); v = os.path.join(os.path.dirname(os.path.abspath(out)), "voll"); os.makedirs(v, exist_ok=True); os.makedirs(out, exist_ok=True)
    open(os.path.join(v, tag + ".cms"), "wb").write(b); json.dump(oeffentlich(d), open(os.path.join(out, tag + ".json"), "w"), ensure_ascii=False, separators=(",", ":"))

def datei(name):
    p = os.path.join(ORT, "dateien", name)
    if not os.path.exists(p): sys.exit("Private Zahlen fehlen: zuerst ki-team anbinden (add_repo), dann python3 tools/voll.py holen")
    return p

def holen():
    g = lambda *a, cwd=ORT: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True).stdout
    if os.path.isdir(ORT + "/.git"): g("pull", "-q", "--ff-only")
    else: g("clone", "-q", "--depth", "1", "-b", "kanal-daten", "https://github.com/gzimademi3-max/ki-team", ORT, cwd="/tmp")
    g("fetch", "-q", "--depth", "1", "origin", "+yt-status:refs/remotes/origin/yt-status", cwd=R); neu = []
    for f in g("ls-tree", "-r", "--name-only", "origin/yt-status", cwd=R).decode().split():
        if not f.startswith("voll/"): continue
        z = f"{ORT}/zahlen_voll/{os.path.basename(f)[:10]}.json"; b = auf(g("show", "origin/yt-status:" + f, cwd=R), ORT + "/schluessel.pem"); json.loads(b)
        if not os.path.exists(z) or open(z, "rb").read() != b: open(z, "wb").write(b); neu.append(os.path.basename(z))
    if neu: g("add", "-A"); g("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-qm", "Neue Tage: " + ", ".join(neu)); g("push", "-q", "origin", "HEAD:kanal-daten")
    print("neu gesichert:", neu or "nichts"); print("neuester Tag:", sorted(os.listdir(ORT + "/zahlen_voll"))[-1], "in", ORT + "/zahlen_voll")

if __name__ == "__main__": holen() if sys.argv[1:] == ["holen"] else sys.exit(__doc__)
