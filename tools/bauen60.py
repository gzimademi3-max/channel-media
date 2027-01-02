"""Neue Formate (produce.ZIEL60 / PROBE) in schon belegte Slots bauen: python3 tools/bauen60.py NUMMER:KANAL:TAG:SLOT ... -> /tmp/neu60/<Kanal>_<Tag>_<Slot>.json + media/. Titel werden gegen die letzten 14 Tage geprueft und weichen aus (nur der Titel, nie das Spiel).
Baut jeder Rechner nur ein Video (kanaele-bauen.yml), steht in der Umgebung ALLE die ganze Liste, damit nicht zwei Videos den gleichen Ersatztitel nehmen."""
import glob, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R, R + "/tools"]; os.chdir(R); import produce as P, endkontrolle as EK


def lesen(a):
    """NUMMER:KANAL:TAG:SLOT -> (Modul, Schluessel, Kanal, Termin, Folge)"""
    n, ch, day, slot = a.split(":"); n = int(n); st = P.style_for(ch, day, slot)
    if not st: sys.exit(f"Kein Format fuer {a}")
    hm = {"main": P.CH[ch][1], "slot2": P.SLOT2[ch], "slot3": P.SLOT3[ch], "slot4": P.SLOT4[ch]}[slot]
    return (*st, ch, f"{day}T{hm}:00Z", dict(n=n, date=day, slot2=slot == "slot2", slot3=slot in ("slot3", "slot4"), slot4=slot == "slot4"))


def titel(A):
    """Je Auftrag der kleinste tshift, dessen Titel 14 Tage frei ist (gleiche Regel wie endkontrolle.py). Keiner frei: 0, dann sagt die Endkontrolle Nein"""
    J = json.load(open("log/scheduled.json")); D = {lesen(a)[2:4] for a in A}; erg = {}
    for p in ["lager/warteschlange.json"] * os.path.exists("lager/warteschlange.json") + glob.glob("/tmp/neu60/*.json"): x = json.load(open(p)); J += x if isinstance(x, list) else [x]
    J = [x for x in J if not x["date"].startswith("REPLACED") and (x["channel"], x["date"]) not in D]; Jk = [(x["channel"], x["date"], EK.kern(x["title"].split("|")[0])) for x in J]; J = [(x["channel"], x["date"], EK.kern(x["title"])) for x in J]
    for a in A:
        mod, _, ch, t, ep = lesen(a); weg = {k for c, d, k in J if c == ch and abs((EK.Z(d) - EK.Z(t)).total_seconds()) < 14 * 86400}; name = lambda s: EK.kern(mod.make(dict(ep, tshift=s), "/tmp/_nur_titel", preview=[])["title"])
        kurz = lambda s: EK.kern(mod.make(dict(ep, tshift=s), "/tmp/_nur_titel", preview=[])["title"].split("|")[0]); wegk = {k for c, d, k in Jk if c == ch and abs((EK.Z(d) - EK.Z(t)).total_seconds()) < 14 * 86400}
        s = next((s for s in range(90) if name(s) not in weg and kurz(s) not in wegk), None)      # zuerst ein wirklich anderer Titel, sonst reicht ein anderer Zusatz nach «|»
        if s is None: s = next((s for s in range(90) if name(s) not in weg), None)
        if s is None: print("ACHTUNG kein freier Titel, neue Titel noetig:", a, file=sys.stderr); s = 0
        erg[a] = s; J.append((ch, t, name(s))); Jk.append((ch, t, kurz(s)))
    return erg


if __name__ == "__main__":
    os.makedirs("/tmp/neu60", exist_ok=True); os.makedirs("media", exist_ok=True); A = sys.argv[1:]; T = titel(list(dict.fromkeys(os.environ.get("ALLE", "").split() + A)))
    for a in A:
        mod, sk, ch, t, ep = lesen(a); fn = f"media/{sk}_{ep['n']:04d}.mp4"
        m = mod.make(dict(ep, tshift=T[a]), os.path.join(R, fn)); m["description"] = P.querverweis(ch, ep["n"], m["description"])
        json.dump(dict(channel=ch, date=t, file=fn, **m), open(f"/tmp/neu60/{ch}_{ep['date']}_{a.split(':')[3]}.json", "w"), ensure_ascii=False); print(ep["date"], t[11:16], ch, fn, m["title"], flush=True)
