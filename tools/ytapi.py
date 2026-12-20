"""Gemeinsame Helfer fuer YouTube ohne Postiz. Schluessel kommen nur aus GitHub-Secrets (Umgebungsvariablen) und werden nie ausgegeben."""
import json, os, urllib.error, urllib.parse, urllib.request
API = "https://www.googleapis.com/youtube/v3/"; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KAN = json.load(open(os.path.join(ROOT, "lager/kanaele.json")))
class Fehler(Exception): pass

def call(url, data=None, head=None, method=None, raw=False):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=head or {}, method=method), timeout=900) as a: b = a.read(); return (a, b) if raw else json.loads(b or b"{}")
    except urllib.error.HTTPError as e: raise Fehler(f"{e.code} {url.split('?')[0]}: {e.read().decode(errors='replace')[:400]}")
    except urllib.error.URLError as e: raise Fehler(f"Netz: {e.reason}")

def token(ch): return (os.environ.get("YT_TOKEN_" + ch.upper()) or "").strip()

def login(ch):
    """Anmelden und pruefen, dass es wirklich dieser Kanal ist -> (Header, Uploads-Liste, Kanal)"""
    E = os.environ
    if not token(ch): raise Fehler("kein Schluessel hinterlegt (YT_TOKEN_" + ch.upper() + ")")
    a = call("https://oauth2.googleapis.com/token", urllib.parse.urlencode(dict(client_id=E["YT_CLIENT_ID"].strip(), client_secret=E["YT_CLIENT_SECRET"].strip(), refresh_token=token(ch), grant_type="refresh_token")).encode())
    H = {"Authorization": "Bearer " + a["access_token"]}; me = call(API + "channels?part=snippet,contentDetails,statistics&mine=true", head=H).get("items", [])
    if len(me) != 1 or me[0]["id"] != KAN[ch]["id"]: raise Fehler(f"FALSCHER KANAL hinterlegt: {[m['snippet']['title'] for m in me]}")
    me[0]["scopes"] = a.get("scope", ""); return H, me[0]["contentDetails"]["relatedPlaylists"]["uploads"], me[0]

def letzte(H, pl, n=50):
    x = call(f"{API}playlistItems?part=contentDetails&maxResults={n}&playlistId={pl}", head=H).get("items", [])
    return call(API + "videos?part=snippet,status,statistics,contentDetails&id=" + ",".join(i["contentDetails"]["videoId"] for i in x), head=H).get("items", []) if x else []
