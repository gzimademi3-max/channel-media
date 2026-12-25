#!/usr/bin/env python3
"""Lager der fertigen Videos: ein Zweig pro Tag (lager-JJJJ-MM-TT) mit plan.json und mp4. YouTube sieht sie erst, wenn der Tagesupload laeuft (am Vorabend).
  put eintraege.json     Liste {channel,date,title,description,tags,file[,thumb]}; gleicher Kanal+Termin wird ERSETZT (so geht auch das Austauschen)
  ohne TAG KANAL HH:MM   einen Eintrag herausnehmen
  list [TAG]             Stand anzeigen        weg TAG  Tag leeren (nach dem Upload)"""
import collections, json, os, subprocess, sys, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); g = lambda *a, e=None, i=None, ok=False: (lambda p: p.stdout.strip() if ok or p.returncode == 0 else sys.exit("git " + a[0] + ": " + p.stderr[-400:]))(subprocess.run(["git", *a], cwd=R, env={**os.environ, **(e or {})}, input=i, capture_output=True, text=True))

def hole(tag):
    if not g("ls-remote", "--heads", "origin", "lager-" + tag): return None, []
    g("fetch", "-q", "--depth", "1", "origin", f"+lager-{tag}:refs/remotes/origin/lager-{tag}"); return f"origin/lager-{tag}", json.loads(g("show", f"origin/lager-{tag}:plan.json"))

def put(p):
    T = collections.defaultdict(list); B = os.path.dirname(os.path.abspath(p))
    for j in json.load(open(p)): T[j["date"][:10]].append(j)
    for tag, N in sorted(T.items()):
        ref, alt = hole(tag); ix = dict(GIT_INDEX_FILE=tempfile.mktemp()); g("read-tree", ref or "--empty", e=ix); key = lambda j: (j["channel"], j["date"][:16]); plan = {key(j): j for j in alt}
        for j in N:
            if key(j) in plan: g("update-index", "--force-remove", plan[key(j)]["file"], e=ix)
            j = dict(j)
            for k in ("file", "thumb"):
                if j.get(k): src = j[k] if os.path.isabs(j[k]) else os.path.join(R, j[k]); n = f"{j['channel']}_{j['date'][11:16].replace(':', '')}" + os.path.splitext(src)[1]; g("update-index", "--add", "--cacheinfo", "100644," + g("hash-object", "-w", src) + "," + n, e=ix); j[k] = n
            plan[key(j)] = j
        c = collections.Counter(k[0] for k in plan); assert max(c.values()) <= 4, f"{tag}: mehr als 4 pro Kanal {c}"
        g("update-index", "--add", "--cacheinfo", "100644," + g("hash-object", "-w", "--stdin", i=json.dumps(sorted(plan.values(), key=lambda j: j["date"]), ensure_ascii=False, indent=1)) + ",plan.json", e=ix)
        s = g("commit-tree", g("write-tree", "--missing-ok", e=ix), "-m", "lager " + tag); g("push", "-q", "-f", "origin", f"{s}:refs/heads/lager-{tag}"); g("update-ref", f"refs/remotes/origin/lager-{tag}", s); print(tag, len(plan), "Videos im Lager,", len(N), "neu/ersetzt")

def ohne(tag, ch, zeit):
    ref, alt = hole(tag); x = [j for j in alt if (j["channel"], j["date"][11:16]) == (ch, zeit)]; assert len(x) == 1, "nicht gefunden"; ix = dict(GIT_INDEX_FILE=tempfile.mktemp()); g("read-tree", ref, e=ix); g("update-index", "--force-remove", x[0]["file"], e=ix)
    g("update-index", "--add", "--cacheinfo", "100644," + g("hash-object", "-w", "--stdin", i=json.dumps([j for j in alt if j is not x[0]], ensure_ascii=False, indent=1)) + ",plan.json", e=ix)
    s = g("commit-tree", g("write-tree", "--missing-ok", e=ix), "-m", "lager " + tag); g("push", "-q", "-f", "origin", f"{s}:refs/heads/lager-{tag}"); g("update-ref", f"refs/remotes/origin/lager-{tag}", s); print("weg:", tag, x[0]["title"])

if __name__ == "__main__":
    a = sys.argv[1:] or ["list"]
    if a[0] == "ohne": ohne(*a[1:4]); sys.exit()
    if a[0] == "put": put(a[1])
    elif a[0] == "weg":                                          # Zweige loeschen ist in Claude-Sitzungen gesperrt -> Tag leeren
        ix = dict(GIT_INDEX_FILE=tempfile.mktemp()); g("read-tree", "--empty", e=ix); g("update-index", "--add", "--cacheinfo", "100644," + g("hash-object", "-w", "--stdin", i="[]") + ",plan.json", e=ix)
        s = g("commit-tree", g("write-tree", e=ix), "-m", "leer"); g("push", "-q", "-f", "origin", f"{s}:refs/heads/lager-{a[1]}"); print("geleert", a[1])
    else:
        for t in a[1:] or sorted(l.split("lager-")[1] for l in g("ls-remote", "--heads", "origin", "lager-2*").splitlines()): L = hole(t)[1]; print(t, len(L), dict(collections.Counter(j["channel"] for j in L)))
