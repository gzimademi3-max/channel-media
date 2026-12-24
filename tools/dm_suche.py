#!/usr/bin/env python3
"""Konkurrenz auf Dailymotion: sucht ueber die offizielle Schnittstelle (oeffentliche Videosuche) nach den Formaten unserer Kanaele. Nur lesen."""
import collections, json, time, urllib.parse, urllib.request
Q = dict(spotit=["find the odd emoji", "odd one out"], marble=["marble race", "marble drop where will it land"], country=["country marble elimination", "flag ball last country standing"], kingdom=["territory war simulation", "map battle simulation"], bounce=["bouncing ball escape circle", "satisfying ball bounce simulation"], trackball=["cup shuffle game", "follow the ball under the cup"], pixelcut=["guess the pixelated picture", "guess the picture pixel"], whichismore=["which has more guess", "guess the quantity which pile"], brainweather=["what's missing memory game", "memory test what disappeared"], twopaths=["which piece fits puzzle", "missing piece iq test"])
ab = int(time.time()) - 365 * 86400
def hol(q, **k):
    u = "https://api.dailymotion.com/videos?" + urllib.parse.urlencode(dict(search=q, fields="id,title,duration,created_time,owner.screenname,views_total", limit=50, **k))
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "quickadoo-recherche/1.0"}), timeout=60) as r: return json.load(r)
for ch, L in Q.items():
    for q in L:
        for name, k in (("relevanz", dict(sort="relevance")), ("12 Monate", dict(sort="relevance", created_after=ab))):
            try: d = hol(q, **k)
            except Exception as e: print("FEHLER", ch, q, e, getattr(e, "read", lambda: b"")()[:200]); continue
            print("ERG " + json.dumps(dict(ch=ch, q=q, art=name, total=d.get("total"), mehr=d.get("has_more"), v=[[v["id"], v["title"][:90], v["duration"], time.strftime("%Y-%m", time.gmtime(v["created_time"])), v["owner.screenname"], v.get("views_total")] for v in d["list"]]), ensure_ascii=False)); time.sleep(.5)
