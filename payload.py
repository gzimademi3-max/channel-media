"""Build Postiz schedule payloads from media/manifest.json + media/uploaded.json ({file: postiz_path}).
Prints JSON arrays (chunks of 7) ready for integrationSchedulePostTool(socialPost=...).
After scheduling: python3 payload.py --done  -> appends to log/scheduled.json, removes media files + manifest."""
import html, json, os, sys, glob
R = os.path.dirname(os.path.abspath(__file__))
man = json.load(open(f"{R}/media/manifest.json"))
if "--done" in sys.argv:
    os.makedirs(f"{R}/log", exist_ok=True)
    lp = f"{R}/log/scheduled.json"; log = json.load(open(lp)) if os.path.exists(lp) else []
    upp = f"{R}/media/uploaded.json"; up = json.load(open(upp)) if os.path.exists(upp) else {}
    log += [{**{k: e[k] for k in ("channel", "file", "date", "title")}, **({"winner": e["winner"]} if e.get("winner") else {}), "path": up.get(e["file"])} for e in man]
    json.dump(log, open(lp, "w"), ensure_ascii=False, indent=1)
    for f in glob.glob(f"{R}/media/*"):
        if os.path.isfile(f): os.remove(f)  # keep sub-folders (e.g. media/podcast)
    print("logged", len(man)); sys.exit()
up = json.load(open(f"{R}/media/uploaded.json"))
posts = []
for e in man:
    if e["file"] not in up: continue
    content = "".join(f"<p>{html.escape(l)}</p>" for l in e["description"].split("\n") if l.strip())
    posts.append({"integrationId": e["integration"], "isPremium": False, "date": e["date"], "shortLink": False, "type": "schedule",
        "postsAndComments": [{"content": content, "attachments": [up[e["file"]]]}],
        "settings": [{"key": "title", "value": e["title"]}, {"key": "type", "value": "public"},
                     {"key": "selfDeclaredMadeForKids", "value": e["kids"]},
                     {"key": "tags", "value": [{"value": t, "label": t} for t in e["tags"]]}]})
for i in range(0, len(posts), 7):
    print(json.dumps(posts[i:i + 7], ensure_ascii=False, separators=(",", ":")))
