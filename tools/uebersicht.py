#!/usr/bin/env python3
"""Kleine Uebersicht aller Kanaele fuer Gzims App «Überblick»: nur oeffentliche Zahlen (Abos, Aufrufe, neueste Shorts) plus Tagesverlauf.
Aufruf: uebersicht.py ALT.json NEU.json [ORDNER_MIT_ZAHLEN]   Laeuft alle 2 Stunden in GitHub Actions (uebersicht.yml), Ergebnis im Zweig «uebersicht»."""
import csv, datetime as dt, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ytapi as Y
K = dict(spotit="UCF4UKpF4u1TDZCXja3vHraw", trackball="UCnASDc5J1RAtXm_bVn5JZrQ", pixelcut="UCkRwXIqoZJzXLHqkUIxhw0w", country="UC-P1e71G0tnRkaqv-8cliiQ", kingdom="UCHBmPuuYY5K4daP9Dsnub3Q", bounce="UCf9U-91tHvuGcuOvBdMDkHg",
         marble="UCWFNeaf9KJQKWXFCoTtKoUw", brainweather="UCRbxXM8ph4brORtp3FKD7XA", boltisles="UCyIfqsEKVcSQCaNwwCTlyFA", neverfull="UC5cQt2jFRVTyNV_9cgEzN1Q", onewontfit="UC89qunJKKP7agZ7LWXdO3uA", numberknows="UCel_x7zY--71uGv0g055kDA")
alt, neu = sys.argv[1:3]; A = json.load(open(alt)) if os.path.exists(alt) else {}; V = A.get("verlauf", {})
for f in sorted(glob.glob(os.path.join(sys.argv[3], "*.json"))) if len(sys.argv) > 3 else []:          # fruehere Tage nachtragen
    t = os.path.basename(f)[:10]; d = json.load(open(f))["kanaele"]
    for k in d:
        if k in K: V.setdefault(k, {}).setdefault(t, [d[k]["aufrufe"], d[k]["abos"]])
def sek(t): return sum(int(a or 0) * m for a, m in zip(re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", t).groups(), (3600, 60, 1)))
H = None
for ch in ("spotit", "trackball", "pixelcut", "kingdom"):
    try: H = Y.login(ch)[0]; break
    except Y.Fehler as e: print(ch, e)
if not H: sys.exit("keine Anmeldung")
AN = {}                                                                                            # «angesehen» aus dem Studio, neuester Wert je Short
try:
    for z in csv.DictReader(open(os.path.join(Y.ROOT, "data/studio_werte.csv"))):
        if z["angesehen"] and z["gelesen"] >= AN.get(z["id"], ["", ""])[1]: AN[z["id"]] = [float(z["angesehen"]), z["gelesen"], float(z.get("wiedergabe") or 0)]
except OSError as e: print(e)
WG = {}                                                                                            # Wiedergabe in %, automatisch von YouTube (rund 3 Tage Verzug)
try:
    for c in json.load(open("zahlen_neu.json"))["kanaele"].values():
        for v in c.get("videos", []):
            a = v.get("analyse") or {}
            if a.get("engagedViews", 0) >= 50: WG[v["id"]] = round(a["averageViewPercentage"], 1)
except (OSError, ValueError, KeyError) as e: print("Wiedergabe:", e)
WG.update({i: a[2] for i, a in AN.items() if a[2]})
jetzt = dt.datetime.now(dt.timezone.utc); tag = (jetzt + dt.timedelta(hours=1)).date().isoformat(); C = {}
for c in Y.call(Y.API + "channels?part=snippet,statistics,contentDetails&maxResults=50&id=" + ",".join(K.values()), head=H)["items"]:
    k = next(a for a, b in K.items() if b == c["id"]); s = c["statistics"]; x = []
    try: x = Y.letzte(H, c["contentDetails"]["relatedPlaylists"]["uploads"], 50)
    except Y.Fehler as e: print(k, e)
    x = [v for v in x if v["status"]["privacyStatus"] == "public" and v["contentDetails"].get("duration", "P0D") != "P0D"]
    C[k] = dict(name=c["snippet"]["title"], alias=c["snippet"].get("customUrl", ""), bild=c["snippet"]["thumbnails"]["default"]["url"], abos=int(s.get("subscriberCount", 0)), aufrufe=int(s["viewCount"]),
                videos=[dict(id=v["id"], titel=v["snippet"]["title"], sek=sek(v["contentDetails"]["duration"]), am=v["snippet"]["publishedAt"], aufrufe=int(v["statistics"].get("viewCount", 0)), likes=int(v["statistics"].get("likeCount", 0)), kommentare=int(v["statistics"].get("commentCount", 0)), **(dict(an=AN[v["id"]][0], anam=AN[v["id"]][1][:10]) if v["id"] in AN else {}), **(dict(wg=WG[v["id"]]) if v["id"] in WG else {})) for v in x])
    V.setdefault(k, {})[tag] = [C[k]["aufrufe"], C[k]["abos"]]
for k in V: V[k] = dict(sorted(V[k].items())[-60:])
NAME = dict(spotit="Spot It Fast", trackball="Track The Ball", pixelcut="Pixel Cut", country="Pick A Country", kingdom="Pick A Kingdom", bounce="The Bounce Lab", marble="Pick A Marble", brainweather="What's Missing", boltisles="Bolt Isles", neverfull="Never Full Cubes", onewontfit="One Won't Fit", numberknows="It Knows Your Number")
ALT = dict(marble=45.5, boltisles=32.2)                                                            # Wert des abgeloesten Formats, solange der Test keinen hat
RUN = json.load(open(os.path.join(Y.ROOT, "data/runden.json"))); PLAN = json.load(open(os.path.join(Y.ROOT, "lager/warteschlange.json"))); iso = jetzt.isoformat()[:19] + "Z"
def runde(k, r):
    m = [r["muster"]] if isinstance(r.get("muster"), str) else r.get("muster"); ok = lambda t: not m or any(x in t for x in m)
    vs = sorted((v for v in C[k]["videos"] if v["am"] >= r["seit"] and ok(v["titel"])), key=lambda v: v["am"]); da = {v["titel"] for v in vs}
    pl = sorted(j["date"] for j in PLAN if j["channel"] == k and j["date"] >= r["seit"] and ok(j["title"]) and j["title"] not in da and j["date"] > iso); w = [v["an"] for v in vs if v.get("an") and v["aufrufe"] >= 300]
    return dict(vs=vs, pl=pl, m=round(sum(w) / len(w), 1) if w else None)
HA, SC = [], []                                                                                    # kleine Datei fuer das Handy-Widget und die Screenshot-Erinnerung
for k in C:
    rs = RUN.get(k) or []
    if not rs: continue
    r = rs[-1]; x = runde(k, r); vor = next((y["m"] for y in (runde(k, q) for q in reversed(rs[:-1])) if y["m"]), ALT.get(k)); t = sorted([v["am"] for v in x["vs"]] + x["pl"])
    HA.append(dict(k=k, name=NAME[k], abos=C[k]["abos"], was=r["was"], p=x["m"] or vor, neu=bool(x["m"]), n=len(x["vs"]), pl=len(x["pl"]), steht=bool(r.get("ergebnis")), vierter=t[3] if len(t) > 3 else None, url="https://studio.youtube.com/channel/" + K[k] + "/videos/short"))
    if not r.get("ergebnis"): SC += [dict(k=k, name=NAME[k], id=v["id"], titel=v["titel"], am=v["am"], aufrufe=v["aufrufe"]) for v in x["vs"][:4] if not v.get("an")]
json.dump(dict(stand=iso, kanaele=HA, screenshots=sorted(SC, key=lambda s: s["am"])), open("handy.json", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(dict(runden=RUN, stand=jetzt.isoformat()[:16] + "Z", kanaele=C, verlauf=V), open(neu, "w"), ensure_ascii=False, separators=(",", ":")); print({k: (c["abos"], c["aufrufe"], len(c["videos"])) for k, c in C.items()}, os.path.getsize(neu))
