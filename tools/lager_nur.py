"""Behaelt in den Lager-Tagen nur bestimmte Kanaele. Alter Stand bleibt als Zweig pause-lager-TAG erhalten.  lager_nur.py KANAL[,KANAL] TAG..."""
import sys, os, json, tempfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lager import g, hole
K = set(sys.argv[1].split(","))
for t in sys.argv[2:]:
    ref, alt = hole(t); weg = [j for j in alt if j["channel"] not in K]; neu = [j for j in alt if j["channel"] in K]
    if not weg: print(t, "nichts zu tun"); continue
    g("push", "-q", "-f", "origin", f"{ref}:refs/heads/pause-lager-{t}"); ix = dict(GIT_INDEX_FILE=tempfile.mktemp()); g("read-tree", ref, e=ix)
    for j in weg:
        for k in ("file", "thumb"):
            if j.get(k): g("update-index", "--force-remove", j[k], e=ix)
    g("update-index", "--add", "--cacheinfo", "100644," + g("hash-object", "-w", "--stdin", i=json.dumps(neu, ensure_ascii=False, indent=1)) + ",plan.json", e=ix)
    s = g("commit-tree", g("write-tree", "--missing-ok", e=ix), "-m", "lager " + t); g("push", "-q", "-f", "origin", f"{s}:refs/heads/lager-{t}"); g("update-ref", f"refs/remotes/origin/lager-{t}", s); print(t, "weg", len(weg), "bleibt", len(neu))
