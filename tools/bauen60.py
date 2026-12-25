"""Neue Formate (produce.ZIEL60 / PROBE) in schon belegte Slots bauen: python3 tools/bauen60.py NUMMER:KANAL:TAG:SLOT ... -> /tmp/neu60/<Kanal>_<Tag>_<Slot>.json + media/. Titel werden gegen die letzten 14 Tage geprueft."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R, R + "/tools"]; os.chdir(R); import produce as P
os.makedirs("/tmp/neu60", exist_ok=True); os.makedirs("media", exist_ok=True)
for a in sys.argv[1:]:
    n, ch, day, slot = a.split(":"); n = int(n); mod, sk = P.style_for(ch, day, slot); hm = {"main": P.CH[ch][1], "slot2": P.SLOT2[ch], "slot3": P.SLOT3[ch], "slot4": P.SLOT4[ch]}[slot]; fn = f"media/{sk}_{n:04d}.mp4"
    m = mod.make(dict(n=n, date=day, slot2=slot == "slot2", slot3=slot in ("slot3", "slot4"), slot4=slot == "slot4"), os.path.join(R, fn)); m["description"] = P.querverweis(ch, n, m["description"])
    json.dump(dict(channel=ch, date=f"{day}T{hm}:00Z", file=fn, **m), open(f"/tmp/neu60/{ch}_{day}_{slot}.json", "w"), ensure_ascii=False); print(day, hm, ch, fn, m["title"], flush=True)
