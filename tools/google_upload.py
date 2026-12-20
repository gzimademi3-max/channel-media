#!/usr/bin/env python3
"""Shorts ueber das Google-Programm des Nutzers (google/Code.gs) zu YouTube laden, ohne Videos auf GitHub abzulegen.
  liste EINTRAEGE.json [--pruefen]   schreibt lager/google.json (Fingerabdruecke, Titel, Termin). Danach nach main pushen!
  senden EINTRAEGE.json              schickt die Videos, Ergebnis in log/google_uploads.json       stand   zeigt verbundene Kanaele
EINTRAEGE = wie media/lager_neu.json: [{channel,date,title,description,tags,file}]. Mehrfach startbar, Vorhandenes wird uebersprungen. Adresse der Web-App: lager/google_adresse.txt (nicht geheim)."""
import base64, collections, hashlib, json, os, sys, time, urllib.error, urllib.request
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEIL = 4 * 1024 * 1024; LISTE = f"{R}/lager/google.json"
ROH = os.environ.get("GOOGLE_LISTE", "https://raw.githubusercontent.com/gzimademi3-max/channel-media/main/lager/google.json")
adresse = lambda: os.environ.get("GOOGLE_ADRESSE") or open(f"{R}/lager/google_adresse.txt").read().strip()
pfad = lambda j: j["file"] if os.path.isabs(j["file"]) else os.path.join(R, j["file"])

def holen(url, data=None, mal=4):
    for i in range(mal):
        try: return urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"Content-Type": "text/plain"}), timeout=400).read().decode()
        except (urllib.error.URLError, TimeoutError, ConnectionError) as x: f = x; time.sleep(3 * (i + 1))
    raise f

def eintrag(j, pruefen=False):
    b = open(pfad(j), "rb").read(); t = [hashlib.sha256(b[i:i + TEIL]).hexdigest() for i in range(0, len(b), TEIL)]
    e = {k: j[k] for k in ("channel", "date", "title", "description", "tags")}; e.update(id=hashlib.sha256((j["channel"] + j["date"] + "".join(t)).encode()).hexdigest()[:20], bytes=len(b), teile=t)
    return {**e, "pruefen": True} if pruefen else e

def senden(j):
    e = eintrag(j); u = adresse(); b = open(pfad(j), "rb").read()
    for versuch in range(3):
        a = json.loads(holen(f"{u}?a=start&id={e['id']}", b"x"))
        for n in range(len(e["teile"])):
            if a.get("stand") != "weiter": break
            a = json.loads(holen(f"{u}?a=teil&id={e['id']}&n={n}", base64.b64encode(b[n * TEIL:(n + 1) * TEIL]), mal=1))
        if a["ok"] or not any(s in a["stand"] for s in ("falscher Teil", "nicht gestartet", "YouTube 5", "YouTube 4 10")): break
        time.sleep(10)
    return a

if __name__ == "__main__":
    a = sys.argv[1:] or ["stand"]
    if a[0] == "stand": print(holen(adresse())); sys.exit()
    L = json.load(open(a[1]))
    c = collections.Counter((j["channel"], j["date"][:10]) for j in L); assert max(c.values()) <= 4, "mehr als 4 pro Kanal und Tag"
    if a[0] == "liste": json.dump([eintrag(j, "--pruefen" in a) for j in L], open(LISTE, "w"), ensure_ascii=False, indent=1); print(len(L), "Videos in lager/google.json, jetzt nach main pushen"); sys.exit()
    soll = {eintrag(j)["id"] for j in L}
    for i in range(40):                                                   # GitHub zeigt Aenderungen erst nach bis zu 5 Minuten
        if soll <= {x["id"] for x in json.loads(holen(ROH + f"?t={time.time()}"))}: break
        time.sleep(10)
    else: sys.exit("FEHLER: Liste auf GitHub ist nicht aktuell (gepusht?)")
    p = f"{R}/log/google_uploads.json"; E = json.load(open(p)) if os.path.exists(p) else []; schlecht = 0
    for j in sorted(L, key=lambda j: j["date"]):
        try: r = senden(j)
        except Exception as x: r = dict(ok=False, stand=f"FEHLER {type(x).__name__}: {str(x)[:200]}")
        schlecht += not r["ok"]; print(j["channel"], j["date"][:16], r["stand"], r.get("id", ""), j["title"], flush=True)
        E = [x for x in E if (x["channel"], x["date"]) != (j["channel"], j["date"])] + [dict(channel=j["channel"], date=j["date"], title=j["title"], stand=r["stand"], id=r.get("id"))]
        if "GOOGLE_ADRESSE" not in os.environ: json.dump(E, open(p, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if schlecht else 0)
