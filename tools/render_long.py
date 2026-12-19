"""Hilfsaufruf: python3 tools/render_long.py country|kingdom OUT.mp4 SEED [NR] -> rendert, schreibt OUT.json (Titel, Beschreibung, Sieger)"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if __name__ == "__main__":
    t = time.time(); ch, out, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    if ch == "country": import country_long_glow as L; v = L.render(out, seed, int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    else: import kingdom_long_relief as L; v = L.render(out, seed)
    json.dump(L.meta(v), open(out.replace(".mp4", ".json"), "w"), ensure_ascii=False, indent=1); print("fertig", round(time.time() - t), "s", round(os.path.getsize(out) / 1e6), "MB", flush=True)
