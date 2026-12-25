"""Einmalig 25.12.2026: Testfolgen (produce.PROBE) in schon belegte Slots setzen. python3 tools/probe_bauen.py KANAL TAG[,TAG] -> /tmp/probe_KANAL_TAG.json + MP4 in media/ (Nummer = Startwert + Tage)"""
import datetime as dt, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R, R + "/tools"]; os.chdir(R); import produce as P
S0 = {"pixelcut": 14, "country": 5, "marble": 62}; ch = sys.argv[1]
for day in sys.argv[2].split(","):
    slot = next(s for s in ("main", "slot2", "slot3", "slot4") if P.probe_fuer(ch, day, s)); mod, sk = P.probe_fuer(ch, day, slot); n = S0[ch] + (dt.date.fromisoformat(day) - dt.date.fromisoformat(P.PROBE[ch][2])).days
    hm = {"main": P.CH[ch][1], "slot2": P.SLOT2[ch], "slot3": P.SLOT3[ch], "slot4": P.SLOT4[ch]}[slot]; fn = f"media/{sk}_{n:04d}.mp4"
    m = mod.make(dict(n=n, date=day, slot2=slot == "slot2", slot3=slot in ("slot3", "slot4"), slot4=slot == "slot4"), os.path.join(R, fn)); m["description"] = P.querverweis(ch, n, m["description"])
    json.dump(dict(channel=ch, date=f"{day}T{hm}:00Z", file=fn, **m), open(f"/tmp/probe_{ch}_{day}.json", "w"), ensure_ascii=False); print(ch, day, hm, slot, fn, m["title"], flush=True)
