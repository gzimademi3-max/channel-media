#!/usr/bin/env python3
"""Aendert den Titel einzelner YouTube-Videos. Aendert nur, wenn der alte Titel genau stimmt und der Schluessel Bearbeiten erlaubt. Laeuft in GitHub Actions.
  python3 tools/yt_titel.py [--aendern]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ytapi as Y
L = [("pixelcut", "Hint: Something In Space – How Many Cuts Do You Need? 🔪 #shorts", "Hint: A Vehicle – How Many Cuts Do You Need? 🔪 #shorts"),
     ("pixelcut", "Hint: A Dessert – How Many Cuts Do You Need? 🔪 #shorts", "Hint: An Insect – How Many Cuts Do You Need? 🔪 #shorts")]
H, pl, me = Y.login("pixelcut"); S = [s.split("/")[-1] for s in me["scopes"].split()]; print("Rechte:", S); darf = bool({"youtube", "youtube.force-ssl"} & set(S)); V = Y.letzte(H, pl)
for ch, alt, neu in L:
    T = [v for v in V if v["snippet"]["title"] == alt]; print(len(T), [(v["id"], v["snippet"]["publishedAt"], v["status"]["privacyStatus"]) for v in T], alt)
    if "--aendern" in sys.argv and darf and len(T) == 1:
        s = {k: T[0]["snippet"][k] for k in ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage") if k in T[0]["snippet"]}; s["title"] = neu
        r = Y.call(Y.API + "videos?part=snippet", json.dumps(dict(id=T[0]["id"], snippet=s)).encode(), {**H, "Content-Type": "application/json"}, "PUT"); print("geaendert:", r["snippet"]["title"])
