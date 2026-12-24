#!/usr/bin/env python3
"""Laedt Shorts aus data/dailymotion.json auf das Dailymotion-Profil Quickadoo (API v2). Laeuft in GitHub Actions (dailymotion.yml).
  python3 tools/dailymotion.py STAND.json --modus pruefen|hochladen [--anzahl N] [--nur DATEI]
pruefen = nur anmelden und Videodateien suchen, laedt nichts hoch. Achtung: Die Logs sind oeffentlich, nie Token oder Kontodaten ausgeben.
Nichts doppelt: STAND.json (Zweig dm-status) und die Titel auf dem Profil werden vor jedem Upload verglichen. Laesst sich eines davon nicht lesen, wird nichts hochgeladen."""
import argparse, datetime as dt, json, os, sys, urllib.error, urllib.parse, urllib.request, uuid
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); API = "https://api.dailymotion.com/v2"

class Fehler(Exception): pass

def call(url, data=None, head=None, method=None, wo=""):
    rq = urllib.request.Request(url, data=data, headers={"Accept": "application/json", "User-Agent": "quickadoo-upload/1.0", **(head or {})}, method=method)
    try:
        with urllib.request.urlopen(rq, timeout=300) as r: b = r.read()
    except urllib.error.HTTPError as e: raise Fehler(f"{wo}: HTTP {e.code} {e.read()[:300].decode('utf8', 'replace')}")
    except (urllib.error.URLError, TimeoutError) as e: raise Fehler(f"{wo}: {e}")
    return json.loads(b) if b else {}

def login(scope="video.manage account.read"):
    k, s = (os.environ.get(x, "").strip() for x in ("DAILYMOTION_API_KEY", "DAILYMOTION_API_SECRET"))
    if not k or not s: raise Fehler("Schluessel fehlt: " + ", ".join(n for n, v in (("DAILYMOTION_API_KEY", k), ("DAILYMOTION_API_SECRET", s)) if not v))
    d = call("https://oauth2.dailymotion.com/v2/token", urllib.parse.urlencode(dict(grant_type="client_credentials", client_id=k, client_secret=s, scope=scope)).encode(), {"Content-Type": "application/x-www-form-urlencoded"}, "POST", "Anmeldung")
    print("::add-mask::" + d["access_token"]); return {"Authorization": "Bearer " + d["access_token"]}

def finde(o, name):
    """erstes Feld «name» irgendwo in der Antwort"""
    if isinstance(o, dict):
        if isinstance(o.get(name), (str, int)): return str(o[name])
        o = list(o.values())
    if isinstance(o, list):
        for x in o:
            r = finde(x, name)
            if r: return r

def profil(H):
    """nur ein Profil, dessen Name quickadoo enthaelt (Namen nicht ausgeben, Logs sind oeffentlich)"""
    d = call(API + "/me", head=H, wo="Profil"); P = d.get("profiles"); P = P.get("items") or P.get("data") if isinstance(P, dict) else P
    if not isinstance(P, list): raise Fehler("Profil-Liste nicht gefunden, Felder: " + ", ".join(sorted(d)))
    Q = [x for x in P if "quickadoo" in (str(x.get("name")) + str(x.get("display_name"))).lower().replace(" ", "")]
    if len(Q) != 1: raise Fehler(f"{len(P)} Profile gefunden, davon {len(Q)} mit Namen Quickadoo")
    return Q[0]["profile_id"]

def titel_da(H, p):
    d = call(f"{API}/profiles/{p}/videos?page=1&page_size=100&fields=title%2Cvideo_id", head=H, wo="Videoliste"); L = next((v for v in d.values() if isinstance(v, list)), None)
    if L is None: raise Fehler("Videoliste nicht lesbar, Felder: " + ", ".join(sorted(d)))
    return {v.get("title") for v in L}

def datei(j):
    if j.get("lokal"): return open(os.path.join(R, j["lokal"]), "rb").read()
    with urllib.request.urlopen(urllib.request.Request(j["url"], headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r: b = r.read()
    if b[4:8] != b"ftyp": raise Fehler("keine mp4")
    return b

def hoch(H, p, j, T):
    T = {**T, **{k: j[k] for k in ("description", "tags", "hashtags") if k in j}}; v = datei(j); u = call(API + "/files/upload_sessions", b"", H, "POST", "Upload-Adresse")["upload_url"]; g = uuid.uuid4().hex
    body = f'--{g}\r\nContent-Disposition: form-data; name="file"; filename="short.mp4"\r\nContent-Type: video/mp4\r\n\r\n'.encode() + v + f"\r\n--{g}--\r\n".encode()
    f = call(u, body, {"Content-Type": "multipart/form-data; boundary=" + g}, "POST", "Datei senden")["url"]
    m = dict(title=j["title"], description=T["description"], tags=T["tags"], hashtags=T["hashtags"], language="en", visibility=T.get("visibility", "public"), is_for_kids=False, source=dict(file_url=f))
    return finde(call(f"{API}/profiles/{p}/videos", json.dumps(m).encode(), {**H, "Content-Type": "application/json"}, "POST", "Video anlegen"), "video_id")

def main():
    a = argparse.ArgumentParser(); a.add_argument("stand"); a.add_argument("--modus", choices=["pruefen", "hochladen", "zahlen", "titel"], default="pruefen"); a.add_argument("--anzahl", type=int, default=1); a.add_argument("--nur", default=""); a = a.parse_args()
    T = json.load(open(R + "/data/dailymotion.json")); S = json.load(open(a.stand)) if os.path.exists(a.stand) else {}; fehler = 0
    if a.modus == "zahlen":
        try: login("analytics.reports.create analytics.reports.read"); print("Zahlen-Recht ok"); return 0
        except Fehler as e: print("FEHLER", e); return 1
    try: H = login(); print("Anmeldung ok"); p = profil(H); print("Profil ok"); da = titel_da(H, p); print("Videos auf dem Profil:", len(da))
    except Fehler as e: print("FEHLER", e); return 1
    if a.modus == "titel":                                  # Titel aus data/dailymotion.json auf schon hochgeladene Videos uebertragen
        for j in T["videos"]:
            if j["file"] in S and S[j["file"]]["title"] != j["title"]:
                try: call(f"{API}/videos/{S[j['file']]['id']}", json.dumps(dict(title=j["title"])).encode(), {**H, "Content-Type": "application/json"}, "PATCH", "Titel"); S[j["file"]]["title"] = j["title"]; print("Titel neu", j["title"])
                except Fehler as e: print("FEHLER", e); fehler = 1
        json.dump(S, open(a.stand, "w"), ensure_ascii=False, indent=1); return fehler
    if a.modus == "pruefen":
        for j in T["videos"]:
            try: print("ok    ", f"{len(datei(j)) / 1e6:5.1f} MB", j["title"])
            except Exception as e: print("FEHLT ", j["file"], j["title"], type(e).__name__, getattr(e, "code", "")); fehler += 1
        return int(fehler > 0)
    if not T.get("freigegeben"): print("Noch nicht freigegeben (data/dailymotion.json)"); return 1
    offen = [j for j in T["videos"] if j["file"] not in S and j["title"] not in da and (not a.nur or j["file"] == a.nur)][:min(a.anzahl, 5)]
    for j in offen:
        try: S[j["file"]] = dict(id=hoch(H, p, j, T), title=j["title"], am=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")); print("hochgeladen", S[j["file"]]["id"], j["title"])
        except Exception as e: print("FEHLER", j["title"], e); fehler = 1; break
        finally: json.dump(S, open(a.stand, "w"), ensure_ascii=False, indent=1)
    print("Noch offen:", sum(j["file"] not in S for j in T["videos"])); return fehler

if __name__ == "__main__": sys.exit(main())
