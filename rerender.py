"""Re-render already scheduled (not yet published) shorts with the current generators. Same episode index -> same content."""
import json, sys, os, datetime as dt
from multiprocessing import Pool
sys.path.insert(0, "tools"); sys.path.insert(0, ".")
import produce
ROOT = os.path.dirname(os.path.abspath(__file__))

def job(e):
    ch = e["channel"]; i = int(e["file"].split("_")[-1][:4])
    out = os.path.join(ROOT, e["file"])
    if os.path.exists(out): return e["file"]
    produce.CH[ch][2].make(produce.episode(ch, i), out)
    return e["file"]

if __name__ == "__main__":
    after = dt.datetime.fromisoformat(sys.argv[1].replace("Z", "+00:00"))
    until = dt.datetime.fromisoformat(sys.argv[2].replace("Z", "+00:00"))
    log = json.load(open("log/scheduled.json"))
    todo = sorted([e for e in log if after < dt.datetime.fromisoformat(e["date"].replace("Z", "+00:00")) <= until], key=lambda e: e["date"])
    json.dump(todo, open("media/rerender.json", "w"), indent=1)
    print(len(todo), "to render", flush=True)
    with Pool(3) as p:
        for f in p.imap(job, todo): print("done", f, flush=True)
