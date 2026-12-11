"""Re-render scheduled posts of given channels with new generators + fresh metadata -> media/manifest.json (for payload.py)."""
import json, sys, os, datetime as dt
from multiprocessing import Pool
sys.path.insert(0, "tools"); sys.path.insert(0, ".")
import produce
ROOT = os.path.dirname(os.path.abspath(__file__))
def job(e):
    ch = e["channel"]; i = int(e["file"].split("_")[-1][:4])
    ep = produce.episode(ch, i); ep["tshift"] = 2
    meta = produce.CH[ch][2].make(ep, os.path.join(ROOT, e["file"]))
    return dict(channel=ch, integration=produce.CH[ch][0], file=e["file"], url=produce.RAW + e["file"], date=e["date"], old_title=e["title"], **meta)
if __name__ == "__main__":
    after = dt.datetime.fromisoformat(sys.argv[1].replace("Z", "+00:00")); chans = sys.argv[2].split(",")
    log = json.load(open("log/scheduled.json"))
    todo = sorted([e for e in log if e["channel"] in chans and dt.datetime.fromisoformat(e["date"].replace("Z", "+00:00")) > after], key=lambda e: e["date"])
    man = []
    with Pool(2) as p:
        for m in p.imap(job, todo):
            man.append(m); print("done", m["file"], m["title"], flush=True)
            json.dump(man, open("media/manifest.json", "w"), ensure_ascii=False, indent=1)
