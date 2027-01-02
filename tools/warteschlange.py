#!/usr/bin/env python3
"""Warteschlange im Google-Programm (google/Code.gs, stuendlich()). Videos warten in Google Drive und gehen erst rund 36 h vor dem Termin zu YouTube.
  rein EINTRAEGE.json            Videos einreihen ([{channel,date,title,description,tags,file}] wie media/lager_neu.json); gleicher Kanal+Termin wird ersetzt. Mehrfach startbar
  zeigen [KANAL]                 alles Geplante mit Stand            weg KANAL TERMIN                aus der Warteschlange nehmen
  verschieben KANAL ALT NEU      Termin aendern                      titel KANAL TERMIN "TEXT"       Titel aendern
  fegen                          Eintraege entfernen, die seit ueber 2 Tagen erschienen sind
TERMIN = 2026-12-31T08:30:00Z (UTC). Die Liste lager/warteschlange.json auf main ist die einzige Wahrheit: Was dort nicht steht, wird nie hochgeladen.
Was schon bei YouTube liegt («oben»), laesst sich hier nicht mehr aendern (nur in YouTube Studio)."""
import base64, collections, datetime as dt, hashlib, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import google_upload as G
R = G.R; DATEI = "lager/warteschlange.json"; ROH = os.environ.get("WARTE_LISTE", "https://raw.githubusercontent.com/gzimademi3-max/channel-media/main/" + DATEI); TEST = "WARTE_LISTE" in os.environ
Z = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")); jetzt = lambda: dt.datetime.now(dt.timezone.utc)
lesen = lambda: json.load(open(f"{R}/{DATEI}")); key = lambda j: (j["channel"], j["date"][:16])
def git(*a): return subprocess.run(["git", *a], cwd=R, check=True, capture_output=True, text=True).stdout

def stand():
    a = json.loads(G.holen(G.adresse() + "?a=stand"))
    if a.get("version", 0) < 3: sys.exit("FEHLER: Das Google-Programm hat noch die alte Fassung (der Nutzer muss google/Code.gs einfuegen und neu bereitstellen)")
    return a

def schreiben(L, text):
    c = collections.Counter((j["channel"], j["date"][:10]) for j in L); assert not c or max(c.values()) <= 4, f"mehr als 4 pro Kanal und Tag: {[k for k, v in c.items() if v > 4]}"
    k = collections.Counter(key(j) for j in L); assert not k or max(k.values()) == 1, "doppelter Termin"
    json.dump(sorted(L, key=lambda j: (j["date"], j["channel"])), open(f"{R}/{DATEI}", "w"), ensure_ascii=False, indent=1)
    if TEST: return
    git("add", DATEI)
    if git("diff", "--cached", "--name-only", "--", DATEI): git("commit", "-qm", "Warteschlange: " + text, "--", DATEI); git("push", "-q", "origin", "HEAD:main")

def finden(L, kanal, termin):
    t = [j for j in L if key(j) == (kanal, termin[:16])]
    if not t: sys.exit("nicht gefunden")
    if stand()["videos"].get(t[0]["id"], {}).get("stand") == "oben": sys.exit("Liegt schon bei YouTube, nur noch in YouTube Studio aenderbar")
    return t[0]

def rein(p):
    N = json.load(open(p)); st = stand(); L = lesen(); E = []
    if not st["eingerichtet"]: sys.exit("FEHLER: Funktion einrichten() wurde im Google-Programm noch nicht ausgefuehrt")
    for j in N:
        e = G.eintrag(j); e["id"] = hashlib.sha256((j["channel"] + "".join(e["teile"])).encode()).hexdigest()[:20]; E.append((e, G.pfad(j)))   # ohne Termin: verschieben braucht kein neues Hochladen
        assert Z(j["date"]) > jetzt() + dt.timedelta(minutes=90), f"Termin zu nah: {j['date']}"
    neu = {key(e): e for e, _ in E}; assert len({e["id"] for e, _ in E}) == len(E), "gleiches Video zweimal"; assert len(neu) == len(E), "zwei Videos fuer den gleichen Kanal und Termin in der Eingabe"
    for j in L:
        if key(j) in neu and j["id"] != neu[key(j)]["id"] and st["videos"].get(j["id"], {}).get("stand") == "oben": sys.exit(f"{key(j)}: altes Video liegt schon bei YouTube")
        if key(j) not in neu and j["id"] in {e["id"] for e, _ in E}: sys.exit(f"{key(j)}: gleiches Video ist schon eingeplant")
    schreiben([j for j in L if key(j) not in neu] + list(neu.values()), f"{len(E)} Videos rein")
    soll = {e["id"] for e, _ in E}
    for i in range(45):                                                   # GitHub zeigt Aenderungen erst nach bis zu 5 Minuten
        if soll <= {x["id"] for x in json.loads(G.holen(ROH + f"?t={time.time()}"))}: break
        time.sleep(10)
    else: sys.exit("FEHLER: Liste auf GitHub ist nicht aktuell")
    schlecht = 0
    for e, f in E:
        b = open(f, "rb").read(); s = "schon oben" if st["videos"].get(e["id"], {}).get("stand") == "oben" else ""
        for n in range(0 if s else len(e["teile"])):
            for versuch in range(3):
                try: a = json.loads(G.holen(f"{G.adresse()}?a=ablegen&id={e['id']}&n={n}", base64.b64encode(b[n * G.TEIL:(n + 1) * G.TEIL]), mal=1))
                except Exception as x: a = dict(ok=False, stand=f"FEHLER {type(x).__name__}: {str(x)[:150]}")
                if a["ok"]: break
                time.sleep(8)
            s = a["stand"]
            if not a["ok"]: schlecht += 1; break
        print(e["channel"], e["date"][:16], s, e["title"], flush=True)
    a = stand()["teile"]; fehlt = [e["id"] for e, _ in E for n in range(len(e["teile"])) if st["videos"].get(e["id"], {}).get("stand") != "oben" and a.get(f"{e['id']}_{n}") != min(G.TEIL, e["bytes"] - n * G.TEIL)]
    print("alles in der Warteschlange" if not fehlt else f"FEHLER: {len(set(fehlt))} Videos unvollstaendig"); sys.exit(1 if schlecht or fehlt else 0)

if __name__ == "__main__":
    a = sys.argv[1:] or ["zeigen"]
    if a[0] == "rein": rein(a[1])
    L = lesen()
    if a[0] == "zeigen":
        s = stand(); print("Pause bis", s["pause"]) if s["pause"] and Z(s["pause"]) > jetzt() else None; print("letzter Lauf", s["lauf"], "| heute hochgeladen", s["heute"])
        for j in L:
            if len(a) > 1 and j["channel"] != a[1]: continue
            w = s["videos"].get(j["id"], {}); da = all(s["teile"].get(f"{j['id']}_{n}") for n in range(len(j["teile"]))); print(j["date"][:16], f"{j['channel']:12s}", w.get("stand") or ("wartet" if da else "VIDEO FEHLT"), w.get("video", ""), j["title"], ("| " + w["fehler"]) if w.get("fehler") else "")
    elif a[0] == "weg": e = finden(L, a[1], a[2]); schreiben([j for j in L if j is not e], f"{a[1]} {a[2]} weg"); print("weg:", e["title"])
    elif a[0] == "verschieben":
        assert Z(a[3]) > jetzt() + dt.timedelta(minutes=90), "Termin zu nah"; e = finden(L, a[1], a[2]); e["date"] = a[3]; schreiben(L, f"{a[1]} {a[2]} -> {a[3]}"); print("verschoben:", e["title"])
    elif a[0] == "titel": assert 0 < len(a[3]) <= 100, "Titel zu lang"; e = finden(L, a[1], a[2]); e["title"] = a[3]; schreiben(L, f"Titel {a[1]} {a[2]}"); print("neuer Titel:", a[3])
    elif a[0] == "fegen": s = stand()["videos"]; alt = lambda j: Z(j["date"]) <= jetzt() - dt.timedelta(days=2); oben = lambda j: s.get(j["id"], {}).get("stand") == "oben"; M = [j for j in L if not (alt(j) and oben(j))]; print(len(L) - len(M), "alte Eintraege weg"); [print("NICHT ERSCHIENEN, bleibt (entfernen mit «weg»):", j["channel"], j["date"][:16], j["title"]) for j in M if alt(j)]; schreiben(M, "gefegt")
    else: sys.exit(__doc__)
