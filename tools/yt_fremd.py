#!/usr/bin/env python3
"""21.12.2026 Hook-Studie: oeffentliche Zahlen fremder Shorts (nur lesen, videos.list kostet 1 Einheit pro 50 IDs). Laeuft in GitHub Actions."""
import json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ytapi as Y
ids = [l.strip() for l in open(sys.argv[1]) if l.strip()]; out = sys.argv[2]; os.makedirs(os.path.dirname(out), exist_ok=True)
H = None
for ch in Y.KAN:
    if Y.token(ch):
        try: H = Y.login(ch)[0]; break
        except Y.Fehler as e: print(ch, e)
R = {}
for i in range(0, len(ids), 50):
    r = Y.call("https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode(dict(part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]), maxResults=50)), head=H)
    for v in r.get("items", []):
        s = v["statistics"]; R[v["id"]] = dict(titel=v["snippet"]["title"], kanal=v["snippet"]["channelTitle"], kanal_id=v["snippet"]["channelId"], am=v["snippet"]["publishedAt"], dauer=v["contentDetails"]["duration"], aufrufe=int(s.get("viewCount", 0)), likes=int(s.get("likeCount", 0)), kommentare=int(s.get("commentCount", 0)))
json.dump(R, open(out, "w"), ensure_ascii=False); print(len(ids), "IDs,", len(R), "Videos")
