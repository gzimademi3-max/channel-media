#!/usr/bin/env python3
"""Was laeuft auf Dailymotion? Oeffentliche Schnittstelle, nur lesen."""
import json, time, urllib.parse, urllib.request
F = "id,title,duration,created_time,owner.screenname,channel,language,views_total"; now = int(time.time())
def g(**k):
    try: return json.load(urllib.request.urlopen(urllib.request.Request("https://api.dailymotion.com/videos?" + urllib.parse.urlencode(dict(fields=F, limit=100, **k)), headers={"User-Agent": "quickadoo-recherche/1.0"}), timeout=60))["list"]
    except Exception as e: print("FEHLER", k, e, getattr(e, "read", lambda: b"")()[:200]); return []
A = {"trend": dict(sort="trending"), "7T": dict(sort="visited", created_after=now - 7 * 86400), "30T": dict(sort="visited", created_after=now - 30 * 86400), "30T kurz": dict(sort="visited", created_after=now - 30 * 86400, shorter_than=1), "30T en": dict(sort="visited", created_after=now - 30 * 86400, language="en"), "30T kurz en": dict(sort="visited", created_after=now - 30 * 86400, shorter_than=1, language="en")}
for c in ("fun", "videogames", "animals", "creation", "kids", "lifestyle", "shortfilms", "news", "sport", "music", "tv", "people", "tech", "auto", "travel", "school"): A["kat " + c] = dict(sort="visited", created_after=now - 30 * 86400, channel=c)
for n, k in A.items():
    for v in g(**k): print("T " + json.dumps([n, v["views_total"], v["duration"], time.strftime("%m-%d", time.gmtime(v["created_time"])), v["owner.screenname"], v.get("channel"), v.get("language"), v["title"][:100]], ensure_ascii=False))
    time.sleep(.4)
