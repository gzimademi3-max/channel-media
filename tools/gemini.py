#!/usr/bin/env python3
"""Gemini als Arbeiter, läuft NUR im GitHub-Workflow «Gemini-Team» (Schlüssel GEMINI_API_KEY als Secret, nie ausgeben).
Aufruf: gemini.py ki/auftraege/<id>.json <ausgabe-ordner>
Auftrag: {"id", "modelle": [...], "text": "gemeinsamer Auftrag", "schema": {...} (optional), "fps": 4,
          "aufgaben": [{"name", "video": "Pfad im Zweig ki-media" (optional), "text": "Zusatz" (optional)}]}
Ergebnis: <ausgabe>/<id>/<name>.json (Antwort, Modell, Verbrauch oder Fehler). Gratis-Zugang: bei 429 warten, dann nächstes Modell, nie mehr als MAX Anfragen. Gemessen 23.12.2026: 20 Anfragen pro Tag und Modell (gemini-3.8-flash)."""
import json, os, sys, time, urllib.request, urllib.error
B = "https://generativelanguage.googleapis.com"; K = os.environ.get("GEMINI_API_KEY", "").strip(); MAX = 30; n = 0

def ruf(url, body=None, kopf=None, roh=False):
    d = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
    h = {"x-goog-api-key": K, **({} if roh else {"Content-Type": "application/json"}), **(kopf or {})}
    with urllib.request.urlopen(urllib.request.Request(url, d, h), timeout=600) as r:
        t = r.read(); return (json.loads(t) if t else {}), r.headers

def fehler(e):
    t = e.read().decode("utf8", "replace") if isinstance(e, urllib.error.HTTPError) else repr(e)
    return (f"{getattr(e, 'code', '')} {t}").replace(K or "\0", "***")[:1500]

def hochladen(p):
    d = open(p, "rb").read()
    _, h = ruf(B + "/upload/v1beta/files", {"file": {"display_name": "video"}}, {"X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(len(d)), "X-Goog-Upload-Header-Content-Type": "video/mp4"})
    f = ruf(h["x-goog-upload-url"], d, {"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"}, True)[0]["file"]
    for _ in range(60):
        if f["state"] == "ACTIVE": return f
        if f["state"] == "FAILED": break
        time.sleep(5); f = ruf(f"{B}/v1beta/{f['name']}")[0]
    raise RuntimeError("Video-Verarbeitung: " + f["state"])

def fragen(modelle, teile, schema):
    global n; alle = []
    g = {"temperature": 0.2, "maxOutputTokens": 32000}
    if schema: g.update(responseMimeType="application/json", responseSchema=schema)
    for m in modelle:
        for v in range(3):
            if n >= MAX: return {"fehler": alle + ["MAX erreicht"]}
            n += 1; t0 = time.time()
            try:
                r = ruf(f"{B}/v1beta/models/{m}:generateContent", {"contents": [{"role": "user", "parts": teile}], "generationConfig": g})[0]
                c = r["candidates"][0]; t = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
                if schema: t = json.loads(t)
                return {"modell": r.get("modelVersion", m), "ende": c.get("finishReason"), "sekunden": round(time.time() - t0), "verbrauch": r.get("usageMetadata"), "antwort": t, "fehler": alle}
            except Exception as e:
                alle.append(f"{m}: {fehler(e)}"); code = getattr(e, "code", 0)
                if code in (400, 401, 403, 404) or "PerDay" in alle[-1]: break  # Tageslimit: gleich nächstes Modell
                time.sleep(65 if code == 429 else 20)
    return {"fehler": alle}

def main():
    a = json.load(open(sys.argv[1])); z = os.path.join(sys.argv[2], a["id"]); os.makedirs(z, exist_ok=True); ok = 0
    if not K: sys.exit("GEMINI_API_KEY fehlt")
    try: json.dump([m["name"] for m in ruf(B + "/v1beta/models?pageSize=200")[0]["models"]], open(z + "/_modelle.json", "w"), indent=0)
    except Exception as e: print("Modell-Liste:", fehler(e))
    for x in a["aufgaben"]:
        f = None
        try:
            teile = []
            if x.get("video"):
                f = hochladen(os.path.join("ki-media", x["video"]))
                teile.append({"fileData": {"fileUri": f["uri"], "mimeType": "video/mp4"}, "videoMetadata": {"fps": a.get("fps", 4)}})
            teile.append({"text": a["text"] + "\n" + x.get("text", "")})
            r = fragen(a["modelle"], teile, a.get("schema"))
        except Exception as e: r = {"fehler": [fehler(e)]}
        if f:
            try: urllib.request.urlopen(urllib.request.Request(f"{B}/v1beta/{f['name']}", headers={"x-goog-api-key": K}, method="DELETE"), timeout=60)
            except Exception: pass
        json.dump(r, open(f"{z}/{x['name']}.json", "w"), ensure_ascii=False, indent=1); ok += "antwort" in r
        print(x["name"], "ok" if "antwort" in r else r["fehler"][-1][:300], flush=True)
    print(f"{ok}/{len(a['aufgaben'])} fertig, {n} Anfragen"); sys.exit(0 if ok else 1)
main()
