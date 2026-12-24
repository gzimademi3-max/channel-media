#!/usr/bin/env python3
"""Aufrufe unserer Dailymotion-Videos (oeffentliche Schnittstelle, nur lesen). Nummern kommen aus Zweig dm-status, stand.json."""
import json, os, time, urllib.request
g = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "quickadoo-zahlen/1.0"}), timeout=60))
S = g(f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/dm-status/stand.json"); su = 0
print("STAND", time.strftime("%F %H:%M UTC", time.gmtime()))
for f, v in S.items():
    try: d = g(f"https://api.dailymotion.com/video/{v['id']}?fields=views_total,likes_total,private,status"); su += d["views_total"] or 0; print("V", d["views_total"], "| Likes", d.get("likes_total"), "|", d["status"], "| privat" if d["private"] else "| oeffentlich", "|", v["id"], "|", v["title"])
    except Exception as e: print("FEHLER", v["id"], v["title"], e, getattr(e, "read", lambda: b"")()[:200])
try: print("FOLLOWER", g("https://api.dailymotion.com/user/Quickadoo?fields=followers_total").get("followers_total"))
except Exception as e: print("FOLLOWER ?", e)
print("SUMME", su, "aus", len(S))
