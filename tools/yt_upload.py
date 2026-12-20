#!/usr/bin/env python3
"""Direkt zu YouTube hochladen (ohne Postiz/VPS). Laeuft in GitHub Actions, Schluessel kommen nur aus den Repository-Secrets.
Auftrag: uploads/<name>.json = {channel, channel_id, url, title, description, tags, publishAt, thumbnail?}. Ergebnis steht im Protokoll des Laufs (Video-ID, Status).
Sicherungen: Kanal muss stimmen, Termin in der Zukunft, kein zweites Video mit gleichem Titel unter den letzten 50."""
import datetime as dt, json, os, sys, time, urllib.error, urllib.parse, urllib.request
API = "https://www.googleapis.com/youtube/v3/"

def call(url, data=None, head=None, method=None, raw=False):
    r = urllib.request.Request(url, data=data, headers=head or {}, method=method)
    try:
        with urllib.request.urlopen(r, timeout=600) as a: b = a.read(); return (a, b) if raw else json.loads(b or b"{}")
    except urllib.error.HTTPError as e: sys.exit(f"FEHLER {e.code} bei {url.split('?')[0]}: {e.read().decode(errors='replace')[:600]}")

def main(p):
    j = json.load(open(p, encoding="utf-8")); E = os.environ; tok = E.get("YT_TOKEN_" + j["channel"].upper())
    if not (E.get("YT_CLIENT_ID") and E.get("YT_CLIENT_SECRET") and tok): sys.exit("Secrets fehlen: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_TOKEN_" + j["channel"].upper())
    when = dt.datetime.fromisoformat(j["publishAt"].replace("Z", "+00:00"))
    if when < dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=15): sys.exit("Termin liegt nicht mindestens 15 Minuten in der Zukunft")
    a = call("https://oauth2.googleapis.com/token", urllib.parse.urlencode(dict(client_id=E["YT_CLIENT_ID"].strip(), client_secret=E["YT_CLIENT_SECRET"].strip(), refresh_token=tok.strip(), grant_type="refresh_token")).encode())["access_token"]
    H = {"Authorization": "Bearer " + a}; me = call(API + "channels?part=snippet,contentDetails&mine=true", head=H).get("items", [])
    if len(me) != 1 or me[0]["id"] != j["channel_id"]: sys.exit(f"Falscher Kanal: {[(m['id'], m['snippet']['title']) for m in me]}, erwartet {j['channel_id']}")
    up = me[0]["contentDetails"]["relatedPlaylists"]["uploads"]; last = call(API + "playlistItems?part=snippet&maxResults=50&playlistId=" + up, head=H).get("items", [])
    if any(x["snippet"]["title"] == j["title"] for x in last): sys.exit("Titel gibt es auf dem Kanal schon, nichts hochgeladen")
    v = call(j["url"], raw=True)[1]; print("Kanal:", me[0]["snippet"]["title"], "| Datei", len(v) // 1024, "KB")
    meta = dict(snippet=dict(title=j["title"], description=j["description"], tags=j.get("tags", []), categoryId=j.get("category", "24"), defaultLanguage="en"), status=dict(privacyStatus="private", publishAt=j["publishAt"], selfDeclaredMadeForKids=False, embeddable=True))
    r, _ = call("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(meta).encode(), {**H, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(v))}, "POST", True)
    o = call(r.headers["Location"], v, {**H, "Content-Type": "video/mp4"}, "PUT"); print("VIDEO-ID:", o["id"])
    if j.get("thumbnail"): call("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=" + o["id"], call(j["thumbnail"], raw=True)[1], {**H, "Content-Type": "image/png"}, "POST")
    for _ in range(12):
        s = call(API + "videos?part=status&id=" + o["id"], head=H)["items"][0]["status"]
        if s.get("uploadStatus") != "uploaded": break
        time.sleep(15)
    print("STATUS:", json.dumps(s))

if __name__ == "__main__":
    for p in sys.argv[1:]: main(p)
