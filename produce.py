"""Render the next N days of Shorts for all channels and write media/manifest.json.

Usage: python3 produce.py --start 2026-12-10 --days 7 [--only jarworld,...] [--per-day 1]
Then: git add media && push; schedule each manifest entry via Postiz (uploadFromUrl + schedule); delete media; commit state.
"""
import argparse, datetime as dt, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "tools"))
import brainweather, jarworld, twopaths, kingdom, whichismore, marble, country, bounce, pixelcut, moneyfork, trackball, spotit

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = "https://raw.githubusercontent.com/gzimademi3-max/channel-media/main/"
# Postiz: eigene Instanz https://postiz.pickasim.tech (Connector "Pickasim MCP") seit 12.12.2026.
# Rueckfall Postiz Cloud (bis 15.12.2026): IDs in POSTIZ_CLOUD_IDS unten.
# A/B (13.12., Nutzer): slot2 (Mittag) = Version vor dem Sonntagslauf 13.12., Hauptslot (Abend) = neue Version.
# Wer nach >=1 Woche besser läuft, bleibt (Vergleich in log/stats.md). Brain Weather: siehe episode().
import kingdom_v12, bounce_v12, marble_v12, country_v12, jarworld_v12, whichismore_v12
AB_OLD = {"kingdom": kingdom_v12, "bounce": bounce_v12, "marble": marble_v12,
          "country": country_v12, "whichismore": whichismore_v12}
CH = {  # postiz integration id (self-hosted), publish time (UTC), module, data loader
  "brainweather": ("cmxkc0ssw000vlm7pvef3r3j4", "18:00", brainweather),
  # 18.12. (Fable 5.2, Nutzer): JarWorld pausiert -> derselbe YouTube-Kanal läuft als "Track The Ball"
  "trackball":    ("cmxk7t6po0001lm7pfxyab1s7", "17:30", trackball),
  "twopaths":     ("cmxkafgcy000elm7p9nryjuvw", "16:30", twopaths),
  "kingdom":      ("cmxkbyhbm000jlm7pwsat2yjk", "17:00", kingdom),
  "whichismore":  ("cmxkbx5x4000hlm7pt6lg982u", "16:00", whichismore),
  # new channels: set the Postiz integration id once connected (None = skipped)
  "marble":       ("cmxkc0drs000tlm7paeknecil", "18:30", marble),
  "country":      ("cmxkbzegl000nlm7pzktpgj5v", "19:00", country),
  "bounce":       ("cmxkbzqdc000plm7pzfxcp3xw", "19:30", bounce),
  "pixelcut":     ("cmxkc02gg000rlm7p9cczlsd5", "20:00", pixelcut),
  # 15.12. (Nutzer): The Money Fork vorerst nur Shorts (2/Tag, Podcast-Clips), keine langen Folgen bis Abos da sind
  # 18.12. (Fable 5.2, Nutzer): The Money Fork pausiert -> derselbe YouTube-Kanal läuft als "Spot It Fast"
  "spotit":       ("cmxkv8nyq002rlm7p9trh0gea", "20:30", spotit),
}

POSTIZ_CLOUD_IDS = {'brainweather': 'cmxernv7z01hsmn07ft7ewlz9', 'jarworld': 'cmxerkq6n06oelv07xrl51hig', 'twopaths': 'cmxerl7ts06oolv07dhankovw', 'kingdom': 'cmxermbo906p7lv07gfq769hq', 'whichismore': 'cmxerlrte06p0lv07afe3b0dw', 'marble': 'cmxg9t0jj04mcme07jxoqeofr', 'country': 'cmxg9trzh04ldk407sh6lf3el', 'bounce': 'cmxg9tcx904kzk407uuw60pqu', 'pixelcut': 'cmxgj1k030az2me07touzexpf'}

SLOT2 = {"whichismore": "11:00", "twopaths": "11:20", "kingdom": "11:40", "trackball": "12:00", "brainweather": "12:20",
         "marble": "12:40", "country": "13:00", "bounce": "13:20", "pixelcut": "13:40", "spotit": "14:00"}  # UTC, second daily slot
# third daily slot (Sonntagsentscheid 13.12.: only channels listed here get 3 Shorts/day). 08:00-09:30 UTC, 10 min apart.
# 15:00-15:59 UTC stays free for long videos (VPS RAM).
SLOT3 = {"bounce": "08:40", "pixelcut": "08:00", "country": "08:20",
         "kingdom": "08:10", "marble": "08:30", "trackball": "08:50", "spotit": "09:00", "whichismore": "09:10", "twopaths": "09:20", "brainweather": "09:30"}  # 19.12. (Nutzer): mehr Daten sammeln
SLOT3_FROM = {**{c: "2026-12-20" for c in ("pixelcut", "country", "kingdom", "marble", "trackball", "spotit")}, **{c: "2026-12-22" for c in ("whichismore", "twopaths", "brainweather")}}  # Nutzer 19.12.: sofort  # 18.12. Fable 5.2: 3/Tag erst nach dem A/B-Test

# Harte Obergrenzen (Nutzer 19.12.2026: "das max soll nicht überschritten werden"). Gilt auch, wenn neue Kanäle dazukommen.
MAX_PER_CHANNEL_DAY = 4   # Shorts + lange Videos pro Kanal und UTC-Tag
MAX_LONG_DAY = 0  # 20.12.2026 17:09 (Nutzer): vorerst KEINE langen Videos, erst wenn Abos da sind. Früher 1
#         # lange Videos über alle Kanäle zusammen (VPS-RAM), siehe longs.py
MAX_TOTAL_DAY = 90        # alle YouTube-Uploads zusammen (YouTube-Projekt erlaubt 100)

def limit_hit(ch, day, entries):
    """Grund als Text, falls ein weiteres Video an diesem Tag eine Obergrenze überschreiten würde, sonst None."""
    seen = {(e["channel"], e["date"]) for e in entries
            if e.get("date", "").startswith(day) and e.get("channel") != "instagram"}  # REPLACED-... zählt nicht
    if len(seen) >= MAX_TOTAL_DAY: return f"Gesamtlimit {MAX_TOTAL_DAY}/Tag erreicht"
    if sum(c == ch for c, _ in seen) >= MAX_PER_CHANNEL_DAY: return f"Kanallimit {MAX_PER_CHANNEL_DAY}/Tag erreicht"
    return None

# Sauberer A/B-Test (19.12.): bis 27.12. lief alt = immer mittags, neu = immer abends (Version und Uhrzeit nicht trennbar).
# Ab 28.12. tauschen die Versionen jeden zweiten Tag den Slot. Which Is More bleibt bis zur Messlatte 30.12. unverändert.
AB_SWAP_FROM = {"kingdom": "2026-12-28", "bounce": "2026-12-28", "marble": "2026-12-28", "country": "2026-12-28", "whichismore": "2026-12-31"}

# 4. Slot (Nutzer 19.12.): zuerst nur Bounce + Pixel Cut als Test für 4/Tag. 21:00 UTC = Nachmittag/Abend in den USA.
# 20.12.2026 17:09 (Nutzer): "überall 4 Shorts", keine Longs -> 4. Slot für alle Kanäle
SLOT4 = {"bounce": "21:00", "pixelcut": "21:10", "country": "21:20", "kingdom": "21:30", "marble": "21:40", "trackball": "21:50", "spotit": "22:00",
         "whichismore": "22:10", "twopaths": "22:20", "brainweather": "22:30"}
SLOT4_FROM = {"bounce": "2026-12-19", "pixelcut": "2026-12-19", **{c: "2026-12-21" for c in ("country", "kingdom", "marble", "trackball", "spotit")}, **{c: "2026-12-22" for c in ("whichismore", "twopaths", "brainweather")}}
# Slot 3 + 4 dieser Formate nur bis zur Messlatte (Vorrat an Folgen knapp). Nach dem Entscheid Zeile des Kanals löschen -> sofort wieder 4/Tag.
# 25.12.2026 (Nutzer: «Ja»): Kingdom nur noch 2 pro Tag (08:10 und 11:40 UTC), Abend entfällt. Auch als Test für andere Kanäle. (Slots, ab Tag)
OHNE = {"kingdom": (("main", "slot4"), "2026-12-26")}
entfaellt = lambda ch, day, slot: ch in OHNE and slot in OHNE[ch][0] and day >= OHNE[ch][1]
SLOT34_BIS = {"whichismore": "2026-12-24", "twopaths": "2026-12-24", "brainweather": "2026-12-24"}
# 23.12.2026 16:21 (Nutzer: «die 3 stoppen wir komplett»): keine neuen Shorts mehr für diese Kanäle. Bereits geplante laufen aus.
# Ersatz-Formate frühestens ab 07.01.2027, eines nach dem anderen, nur mit Ja des Nutzers (log/regeln.md Abschnitt 0).
import importlib
# 23.12.2026 17:00 (Nutzer: Fable-Plan sofort, Antigravity prüft vorher): neue Formate aus data/neue_formate.json, aktiv erst mit frei=true und ab Datum
NEU = {c: v for c, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data/neue_formate.json"))).items() if not c.startswith("_")}
for _c, _v in NEU.items():
    if _v["frei"]: SLOT34_BIS.pop(_c, None)                      # neues Format: wieder 4 pro Tag
STOPPED = {c for c in ("whichismore", "twopaths", "brainweather") if not NEU.get(c, {}).get("frei")}
STOPPED |= {"whichismore", "twopaths"}  # 26.12.2026 11:09 (Nutzer): Nico und Otto in alle Spiele, ab heute. Diese 2 spielt YouTube nicht aus (0 Aufrufe), Entscheid 30.12.
def neu_fuer(ch, day):
    v = NEU.get(ch)
    return (importlib.import_module(v["modul"]), v["modul"]) if v and v["frei"] and v["ab"] and day >= v["ab"] else None

def uses_old(ch, day, slot2, slot3=False):
    if ch not in AB_OLD or slot3 or day >= "2026-12-28": return False  # ab 28.12. keine alten Versionen (*_v12) mehr, auch nicht bei Which Is More
    swap = day >= AB_SWAP_FROM.get(ch, "9999") and dt.date.fromisoformat(day).toordinal() % 2 == 1
    return bool(slot2) != swap

# NEUER STANDARD (Nutzer 19.12.2026: "ab heute mit der neuen Qualität, merk dir diesen Standard"): alle Slots dieser 7 Kanäle im neuen Stil, kein A/B alt/neu mehr.
import kingdom_relief, bounce_glow, bounce_glow2, marble_glow, country_glow, trackball_glow, spotit_glow, pixelcut_glow
STYLE = {"kingdom": [(kingdom_relief, "kingdom_relief")], "bounce": [(bounce_glow, "bounce_glow"), (bounce_glow2, "bounce_glow2")], "marble": [(marble_glow, "marble_glow")], "country": [(country_glow, "country_glow")],
         "trackball": [(trackball_glow, "trackball_glow")], "spotit": [(spotit_glow, "spotit_glow")], "pixelcut": [(pixelcut_glow, "pixelcut_glow")]}
STYLE_FROM = "2026-12-19"

# A/B aus dem Viral Radar 20.12.2026: genau 1 Slot pro Tag und Kanal läuft in der Testvariante, der Slot wandert täglich weiter.
# Auswertung: videodb.py --report «Kanal+Variante» (rings / flip) gegen die übrigen Shorts desselben Kanals, ab ~7 Videos (ca. 04.01.2027).
import bounce_rings, spotit_flip, trackball_hell, bounce_mehr, bounce_wachs
# 22.12. (Nutzer): Bounce «rings» dunkel entfällt, die helle Fassung (bounce_hell, 22.–29.12.) ist der Test. Track The Ball «hell» 1 von 4 ab 30.12.
AB_TEST = {"trackball": (trackball_hell, "trackball_hell", "2027-01-07", 4)}  # Spot It «flip» am 22.12. abgesagt (Nutzer: läuft zu gut für Tests). Modul, Schlüssel, ab Tag, Anzahl Slots

# 25.12.2026 14:07 (Nutzer: «perfekt, wir testen sie alle 3 so schnell wie möglich», «oder heute»): je 1 von 4 Shorts pro Tag, Slot wandert. Country nur Slot 3/4 (Serie läuft in main/slot2).
import pixelcut_viel, country_acht, plinko_sofort
PROBE = {"pixelcut": (pixelcut_viel, "pixelcut_viel", "2026-12-25", ("slot3", "slot2", "slot4", "main")), "country": (country_acht, "country_acht", "2026-12-25", ("slot3", "slot4")), "marble": (plinko_sofort, "plinko_sofort", "2026-12-27", ("slot3", "slot2", "slot4", "main"))}
def probe_fuer(ch, day, slot):
    v = PROBE.get(ch); return v[:2] if v and day >= v[2] and v[3][dt.date.fromisoformat(day).toordinal() % len(v[3])] == slot else None

# 25.12.2026 20:15 (Nutzer: «wir ändern alles, solang bis wir bei 60 % oder mehr sind, nur Spot It nicht, ab heute»): neue Ideen, ab Tag. PROBE läuft daneben weiter.
import country_doppel, marble_mal, kugel_folgen, kingdom_karte, marble_faecher
ZIEL60 = {"country": (country_doppel, "country_doppel", "2026-12-26"), "marble": (marble_mal, "marble_mal", "2026-12-26"), "trackball": (kugel_folgen, "kugel_folgen", "2026-12-25"), "kingdom": (kingdom_karte, "kingdom_karte", "2026-12-25"), "bounce": (bounce_mehr, "bounce_mehr", "2026-12-27")}
def ziel60(ch, day, slot):
    if ch == "pixelcut" and day >= "2026-12-27" and probe_fuer(ch, day, {"main": "slot2", "slot2": "main", "slot3": "slot4", "slot4": "slot3"}[slot]): return PROBE[ch][:2]      # Pixel Cut: 2 von 4 mit 126 Schnitten
    if ch == "marble" and day >= "2026-12-28": return marble_faecher, "marble_faecher"      # 26.12.: plinko 4 Shorts unter 1'000 -> naechste Idee (Test neben marble_mal)
    v = ZIEL60.get(ch); return v[:2] if v and day >= v[2] else None

# 26.12.2026 11:09 (Nutzer: «sieht super aus, bau das überall ein, nur Spot It läuft so weiter, ab heute»): Nico und Otto spielen mit, nur echte Länder
import teamfiguren
TEAM = tuple(teamfiguren.MODUL)

def style_for(ch, day, slot):
    """(Modul, Schlüssel) im neuen Standard; bei mehreren Abläufen (Bounce) wechseln sie je Tag und Slot. AB_TEST belegt 1 Slot pro Tag."""
    if ch in TEAM and day >= "2026-12-26": return teamfiguren.fuer(ch), f"team_{ch}"
    if probe_fuer(ch, day, slot): return probe_fuer(ch, day, slot)
    if ziel60(ch, day, slot): return ziel60(ch, day, slot)
    if neu_fuer(ch, day): return neu_fuer(ch, day)
    if ch not in STYLE or day < STYLE_FROM: return None
    if ch in AB_TEST and day >= AB_TEST[ch][2] and dt.date.fromisoformat(day).toordinal() % AB_TEST[ch][3] == ["main", "slot2", "slot3", "slot4"].index(slot): return AB_TEST[ch][:2]
    if ch == "bounce" and day >= "2026-12-26":                                    # 25.12.2026 (Nutzer): keine Ringe mehr, 3x Verdoppeln + 1x Wachsen pro Tag
        return (bounce_wachs, "bounce_wachs") if (dt.date.fromisoformat(day).toordinal() + ["main", "slot2", "slot3", "slot4"].index(slot)) % 4 == 0 else (bounce_mehr, "bounce_mehr")
    v = STYLE[ch]; return v[(dt.date.fromisoformat(day).toordinal() + ["main", "slot2", "slot3", "slot4"].index(slot)) % len(v)]

def load(p, default):
    try: return json.load(open(os.path.join(ROOT, p)))
    except FileNotFoundError: return default

def querverweis(ch, i, text):
    """@-Hinweis auf einen passenden Kanal, direkt nach dem ersten Absatz (data/querverweise.json, Nutzer 22.12.2026)"""
    q = load("data/querverweise.json", {}); z = q.get("zeilen", {}).get(ch)
    if not q.get("aktiv") or not z or "@" in text: return text
    kopf, _, rest = text.partition("\n")
    return f"{kopf}\n\n{z[i % len(z)]}\n{rest}"

def episode(ch, i, slot2=False):
    if NEU.get(ch, {}).get("frei"): return {"n": i}            # neue Formate: prozedural
    if ch == "brainweather":
        # 13.12. (Nutzer): Mittag (slot2) = 1%-Test aus brainweather_mid.json, Abend = 7-Day Challenge aus brainweather.json
        eps = load("data/brainweather_mid.json" if slot2 else "data/brainweather.json", [])
        return eps[i] if i < len(eps) else None
    if ch == "twopaths":
        sc = load("data/twopaths.json", [])
        return {"n": i, "scenario": sc[i]} if i < len(sc) else None
    if ch == "moneyfork":
        s = load("data/moneyfork.json", [])
        return {"n": i, "scenario": s[i]} if i < len(s) else None
    if ch == "whichismore":
        s = load("data/whichismore.json", [])
        return {"n": i, "set": s[i]} if i < len(s) else None
    return {"n": i}  # procedural: unlimited

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default="2000-01-01"); ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--only", default=""); ap.add_argument("--per-day", type=int, default=1)
    ap.add_argument("--slot2", action="store_true", help="render only the second daily slot (SLOT2 times)")
    ap.add_argument("--slot3", action="store_true", help="render only the third daily slot (SLOT3 times; channels not in SLOT3 are skipped)")
    ap.add_argument("--slot4", action="store_true", help="render only the fourth daily slot (SLOT4 times)")
    ap.add_argument("--time", default="", help="Uhrzeit UTC HH:MM[,HH:MM] je Kanal in --only (einmalige Nachträge, zählt als 3. Slot)")
    ap.add_argument("--plan", default="", help="listet alle noch fehlenden Slots ab morgen bis zu diesem Datum, rendert nichts")
    ap.add_argument("--test", action="store_true", help="render episode 0 of --only channels to media/test_<ch>.mp4 (no manifest/state)")
    a = ap.parse_args()
    state = load("state.json", {c: 0 for c in CH})
    only = [x for x in a.only.split(",") if x] or list(CH)
    only = [c for c in only if c not in STOPPED]  # 23.12.: gestoppte Kanäle nie produzieren
    if a.slot3 and not a.time: only = [c for c in only if c in SLOT3]
    if a.slot4: a.slot3 = True; only = [c for c in only if c in SLOT4]
    if a.plan:
        have = {(e["channel"], e["date"][:16]) for e in load("log/scheduled.json", [])}; skip = set(load("data/skip_slots.json", []))
        day = dt.datetime.now(dt.timezone.utc).date() + dt.timedelta(days=1)
        while day.isoformat() <= a.plan:
            for nm, sl, fr in (("abend", {c: v[1] for c, v in CH.items()}, {}), ("slot2", SLOT2, {}), ("slot3", SLOT3, SLOT3_FROM), ("slot4", SLOT4, SLOT4_FROM)):
                miss = [c for c, t in sl.items() if c not in STOPPED and not entfaellt(c, day.isoformat(), "main" if nm == "abend" else nm) and day.isoformat() >= fr.get(c, "2000") and not (nm in ("slot3", "slot4") and day.isoformat() > SLOT34_BIS.get(c, "9999")) and (c, f"{day}T{t}") not in have and f"{c}@{day}T{t}" not in skip]
                if miss: print(day, nm, ",".join(miss))
            day += dt.timedelta(days=1)
        return
    if a.test:
        for ch in only:
            print("test", ch, CH[ch][2].make({"n": 0}, os.path.join(ROOT, f"media/test_{ch}.mp4"))["title"])
        return
    start = dt.date.fromisoformat(a.start)
    man = load("media/manifest.json", [])
    os.makedirs(os.path.join(ROOT, "media"), exist_ok=True)
    for d in range(a.days):
        day = start + dt.timedelta(days=d)
        for ch in only:
            pid, hhmm, mod = CH[ch]
            if pid is None:
                if d == 0: print(f"[{ch}] no Postiz integration id yet – skipped")
                continue
            if a.slot2: hhmm = SLOT2[ch]
            if uses_old(ch, day.isoformat(), a.slot2, a.slot3): mod = AB_OLD[ch]
            if a.slot3:
                sl, fr = (SLOT4, SLOT4_FROM) if a.slot4 else (SLOT3, SLOT3_FROM)
                if a.time: hhmm = a.time.split(",")[only.index(ch)]
                else:
                    hhmm = sl[ch]
                    if day.isoformat() < fr.get(ch, "2000-01-01") or day.isoformat() > SLOT34_BIS.get(ch, "9999"): continue
            if not a.time and entfaellt(ch, day.isoformat(), "slot4" if a.slot4 else "slot3" if a.slot3 else "slot2" if a.slot2 else "main"): continue
            skip = set(load("data/skip_slots.json", []))
            mid = a.slot2 or a.slot4; sk = ch + "_mid" if (ch == "brainweather" and mid) else ch
            st = None if a.time else style_for(ch, day.isoformat(), "slot4" if a.slot4 else "slot3" if a.slot3 else "slot2" if a.slot2 else "main")
            if st: mod, sk = st
            for k in range(a.per_day):
                i = state.get(sk, 0); ep = episode(ch, i, mid)
                if ep is None:
                    print(f"[{ch}] backlog empty at index {i} – skipped"); break
                fn = f"media/{sk}_{i:04d}.mp4"
                h, m = map(int, hhmm.split(":")); m += 47 * k
                when = dt.datetime(day.year, day.month, day.day, h, 0) + dt.timedelta(minutes=m + 120 * k)
                if f"{ch}@{when:%Y-%m-%dT%H:%M}" in skip:
                    print(f"[{ch}] {when} bereits belegt (skip_slots) – übersprungen"); continue
                if any(e["channel"] == ch and e["date"][:16] == f"{when:%Y-%m-%dT%H:%M}" for e in load("log/scheduled.json", []) + man):  # 19.12.: nie doppelt planen
                    print(f"[{ch}] {when} schon geplant – übersprungen"); continue
                why = limit_hit(ch, f"{when:%Y-%m-%d}", load("log/scheduled.json", []) + load("log/long.json", []) + man)
                if why:
                    print(f"[{ch}] {when} {why} – NICHT produziert"); continue
                ep = dict(ep, date=when.strftime("%Y-%m-%d"), slot2=bool(a.slot2), slot3=bool(a.slot3), slot4=bool(a.slot4))  # series/part numbering (country)
                meta = mod.make(ep, os.path.join(ROOT, fn))
                # avoid repeating a title used in the last 14 days (scheduled log + this run)
                recent = {e["title"] for e in load("log/scheduled.json", []) if e.get("date", "") >= (day - dt.timedelta(days=14)).isoformat()} | {e["title"] for e in man}
                kern = lambda x: "".join(c for c in x.split("|")[0].replace("#shorts", "").lower() if c.isalnum())      # 22.12.: gleicher Text mit anderen Flaggen/Emojis gilt auch als doppelt; 24.12.: Zusatz nach «|» und #shorts zaehlen nicht
                alle = recent; recent = {kern(x) for x in recent}
                sh = 0
                while kern(meta["title"]) in recent and sh < 90:
                    sh += 1; meta = mod.make(dict(ep, tshift=sh), "/tmp/_meta_only", preview=[])
                if kern(meta["title"]) in recent:                                    # Titelvorrat erschöpft (kommt bei Bounce vor): wenigstens nicht wörtlich gleich
                    sh = 0
                    while meta["title"] in alle and sh < 90: sh += 1; meta = mod.make(dict(ep, tshift=sh), "/tmp/_meta_only", preview=[])
                meta["description"] = querverweis(ch, i, meta["description"])
                man.append(dict(channel=ch, integration=pid, file=fn, url=RAW + fn, date=when.strftime("%Y-%m-%dT%H:%M:00Z"), **meta))
                state[sk] = i + 1
                print("rendered", fn, meta["title"])
                json.dump(man, open(os.path.join(ROOT, "media/manifest.json"), "w"), ensure_ascii=False, indent=1)
                json.dump(state, open(os.path.join(ROOT, "state.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
