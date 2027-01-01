"""Einmalig 25.12.2026: gebaute Testfolgen einreihen, alten Eintrag im Log als REPLACED markieren, alte Postiz-Posts fuer die Loesch-Aufgabe merken. POSTIZ_LISTE=<Datei von Pickasim_MCP postsListTool> python3 tools/probe_rein.py /tmp/neu60/*.json"""
import glob, json, os, subprocess, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]; import produce as P
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); N = [json.load(open(f)) for f in sys.argv[1:]]
json.dump(N, open("/tmp/probe_neu.json", "w"), ensure_ascii=False)
if subprocess.run([sys.executable, "tools/endkontrolle.py", "/tmp/probe_neu.json"]).returncode: sys.exit("ENDKONTROLLE: Nein, nichts eingereiht und Log unveraendert")
r = subprocess.run([sys.executable, "tools/warteschlange.py", "rein", "/tmp/probe_neu.json"]).returncode
if r: sys.exit("FEHLER, Log unveraendert")
L = json.load(open("log/scheduled.json")); A = json.load(open("data/alte_postiz_ersetzen.json")); I = {c: v[0] for c, v in P.CH.items()}
Q = json.load(open(os.environ["POSTIZ_LISTE"]))["output"]["posts"]
for e in N:
    for x in L:
        if x["channel"] == e["channel"] and x["date"] == e["date"] and x["file"] != e["file"]: x["date"] = "REPLACED-" + x["date"]
    if not any(x["file"] == e["file"] for x in L): L.append(dict(channel=e["channel"], file=e["file"], date=e["date"], title=e["title"], path=None, via="warteschlange"))
    for p in Q:
        if p["integrationId"] == I[e["channel"]] and p["publishDate"][:16] == e["date"][:16] and not any(a["id"] == p["id"] for a in A): A.append(dict(id=p["id"], ch=e["channel"], d=p["publishDate"], t=p["settings"]["title"][:50])); print("Postiz alt:", p["publishDate"], p["settings"]["title"])
json.dump(L, open("log/scheduled.json", "w"), ensure_ascii=False, indent=1); json.dump(A, open("data/alte_postiz_ersetzen.json", "w"), ensure_ascii=False, indent=1)
