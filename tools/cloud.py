#!/usr/bin/env python3
"""Videos auf den GitHub-Rechnern bauen und abholen (gratis, oeffentliches Projekt). Plant nichts ein und laedt nichts hoch.
  python3 tools/cloud.py drei formen:5 steine2:3 zahlen:2                          3D-Shorts  -> media/SZENE_FOLGE.mp4
  python3 tools/cloud.py kanal 47:pixelcut:2027-01-03:slot3 46:kingdom:...:main    wie tools/bauen60.py -> media/ + /tmp/neu60/*.json, danach wie bisher tools/probe_rein.py
Vorher pushen: gebaut wird der Stand von main. Dauert es laenger als WARTEN Sekunden (Vorgabe 560): gleicher Befehl mit «holen KENNUNG» statt der Liste, z. B. cloud.py drei holen 1a2b3c4d.
Spot It bleibt beim bisherigen Weg (produce.py)."""
import json, os, secrets, subprocess, sys, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = "repos/gzimademi3-max/channel-media/actions"
ART = dict(drei=("drei-bauen.yml", "folgen", "3D ", "drei-fertig"), kanal=("kanaele-bauen.yml", "auftraege", "Kanaele ", "kanal-fertig"))
def gh(*a): return subprocess.run(["gh", "api", *a], check=True, capture_output=True, text=True).stdout
def git(*a): return subprocess.run(["git", *a], cwd=R, check=True, capture_output=True).stdout
if len(sys.argv) < 3 or sys.argv[1] not in ART: sys.exit(__doc__)
wf, feld, vor, zweig = ART[sys.argv[1]]; L = sys.argv[2:]; t0 = time.time()
if L[0] == "holen": ken = L[1]
else:
    ken = secrets.token_hex(4); gh(f"{A}/workflows/{wf}/dispatches", "-f", "ref=main", "-f", f"inputs[{feld}]={' '.join(L)}", "-f", f"inputs[kennung]={ken}"); print("gestartet, Kennung", ken, flush=True)
lauf = None
while time.time() - t0 < int(os.environ.get("WARTEN", 560)):
    time.sleep(10)
    try: lauf = next((r for r in json.loads(gh(f"{A}/workflows/{wf}/runs?per_page=30"))["workflow_runs"] if r["display_title"] == vor + ken), None)
    except subprocess.CalledProcessError as e: print("GitHub:", e.stderr[:150], flush=True); continue
    if lauf and lauf["status"] == "completed": break
else: sys.exit(f"laeuft noch: python3 tools/cloud.py {sys.argv[1]} holen {ken}")
J = json.loads(gh(f"{A}/runs/{lauf['id']}/jobs?per_page=100"))["jobs"]; schlecht = [j["name"] for j in J if j["conclusion"] not in ("success", "skipped")]
git("fetch", "-q", "--depth", "1", "origin", f"+refs/heads/{zweig}:refs/remotes/origin/{zweig}"); q = f"origin/{zweig}"
if str(lauf["id"]) not in git("log", "-1", "--format=%s", q).decode(): sys.exit(f"Kein Ergebnis von diesem Lauf. Nicht gelungen: {schlecht} {lauf['html_url']}")
os.makedirs(R + "/media", exist_ok=True); os.makedirs("/tmp/neu60", exist_ok=True)
for p in git("ls-tree", "-r", "--name-only", q).decode().split():
    z = f"/tmp/neu60/{os.path.basename(p)}" if p.endswith(".json") else f"{R}/media/{os.path.basename(p)}"; open(z, "wb").write(git("show", f"{q}:{p}")); print(z, os.path.getsize(z) // 1000, "KB")
print("Nicht gelungen:" if schlecht else "alles gelungen", *schlecht, lauf["html_url"]); sys.exit(1 if schlecht else 0)
