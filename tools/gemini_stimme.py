#!/usr/bin/env python3
"""Stimmen von Nico und Otto ueber die Gemini-Sprachausgabe, laeuft NUR im GitHub-Workflow «Gemini-Stimme» (Schluessel als Secret, nie ausgeben). Gratis-Zugang.
Aufruf: gemini_stimme.py ki/stimme/<id>.json AUSGABE. Auftrag: {"aufgaben": [{"name", "stimme", "text"}]} -> AUSGABE/<name>.wav"""
import base64, json, os, sys, time, urllib.error, urllib.request, wave
B = "https://generativelanguage.googleapis.com/v1beta/"; K = os.environ.get("GEMINI_API_KEY", "").strip()
def ruf(u, b=None):
    with urllib.request.urlopen(urllib.request.Request(B + u, json.dumps(b).encode() if b else None, {"x-goog-api-key": K, "Content-Type": "application/json"}), timeout=300) as r: return json.load(r)
a = json.load(open(sys.argv[1])); z = sys.argv[2]; os.makedirs(z, exist_ok=True)
M = [m["name"].split("/")[1] for m in ruf("models?pageSize=200")["models"] if "tts" in m["name"]]; M.sort(key=lambda m: ("flash" not in m, "lite" in m)); M = a.get("modelle") or [m for m in M if "flash" in m][::-1] + [m for m in M if "flash" not in m]; print("Modelle:", M, flush=True); log = {"modelle": M}
for x in a["aufgaben"]:
    for m, alt in [(m, k) for m in M for k in ((False, True) if x.get('stil') else (False,))]:
        try:
            r = ruf(f"models/{m}:generateContent", dict({"systemInstruction": {"parts": [{"text": x["stil"]}]}} if x.get("stil") and not alt else {}, **{"contents": [{"role": "user", "parts": [{"text": x["text"] if not alt else x["kurz"] + "\n" + x["text"]}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": x["stimme"]}}}}}))
            d = base64.b64decode(next(p for p in r["candidates"][0]["content"]["parts"] if "inlineData" in p)["inlineData"]["data"])
            with wave.open(f"{z}/{x['name']}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(d)
            log[x["name"]] = [m, alt]; print(x["name"], m, len(d) / 48000, "s", flush=True); break
        except Exception as e:
            t = e.read().decode("utf8", "replace") if isinstance(e, urllib.error.HTTPError) else repr(e); print(x["name"], m, t.replace(K or "\0", "***")[:500], flush=True)
    time.sleep(30)
json.dump(log, open(z + "/log.json", "w"), indent=1)
