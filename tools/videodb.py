"""Video-Datenbank (Nutzer 15.12.2026: Daten sammeln, um später besser zu entscheiden, was läuft).
log/videos.csv = eine Zeile pro geplantem/veröffentlichtem Video, mit Merkmalen + Aufrufen nach ~1, ~3, ~7 Tagen.

Nutzung (täglicher Lauf):
  1. Zahlen holen (postAnalyticsTool pro veröffentlichtem Post) und als JSON-Liste speichern, z. B. /tmp/stats.json:
     [{"date": "2026-12-14T11:20:00Z", "channel": "kingdom", "title": "...", "views": 1234, "likes": 20, "comments": 3}, ...]
     (date = geplanter Termin UTC wie in log/scheduled.json; title optional zur Kontrolle)
  2. python3 tools/videodb.py /tmp/stats.json [--now 2026-12-16T21:00:00Z]
  3. python3 tools/videodb.py --report  -> Auswertung pro Kanal / Slot / Variante / Titelmerkmal (Median Aufrufe nach 1 Tag)
"""
import csv, json, os, re, sys, statistics as st, datetime as dt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(R, "log/videos.csv")
COLS = ["date", "channel", "slot", "variant", "title", "len_title", "has_number", "is_question", "emoji",
        "views_1d", "views_3d", "views_7d", "views_last", "likes", "comments", "age_last_h"]
SLOT2 = {"11:00", "11:20", "11:40", "12:00", "12:20", "12:40", "13:00", "13:20", "13:40", "14:00"}

AB_OLD = {"kingdom", "bounce", "marble", "country", "whichismore"}  # wie produce.py AB_OLD

AB_SWAP_FROM = {"kingdom": "2026-12-28", "bounce": "2026-12-28", "marble": "2026-12-28", "country": "2026-12-28", "whichismore": "2026-12-31"}  # wie produce.py

def parse(d): return dt.datetime.fromisoformat(d.replace("Z", "+00:00"))

def features(e):
    t = e["title"].replace(" #shorts", "")
    f = e.get("file", "")
    hm = e["date"][11:16]
    slot = "lang" if hm == "15:00" else "slot4" if "21:00" <= hm <= "22:30" and e["date"] >= "2026-12-19" else "slot3" if hm in {"09:10", "09:20", "09:30", "14:05", "14:10", "14:20", "14:30", "14:40", "14:50", "08:00", "08:10", "08:20", "08:30", "08:40", "08:50", "09:00"} else ("mittag" if hm in SLOT2 else "abend")
    var = "doppel" if "_doppel_" in f else "mal" if "_mal_" in f else "faecher" if "_faecher_" in f else "folgen" if "_folgen_" in f else "karte" if "_karte_" in f else "viel" if "_viel_" in f else "acht" if "_acht_" in f else "sofort" if "_sofort_" in f else "mehr" if "_mehr_" in f else "glow2" if "_wachs_" in f else "hell" if "_hell_" in f else "early" if "_early_" in f else "rings" if "_rings_" in f else "flip" if "_flip_" in f else "relief" if "_relief_" in f else "glow2" if "_glow2_" in f else "glow" if "_glow_" in f else "alt_v12" if "_v12" in f else ("1pct_test" if "brainweather_mid" in f else ("grow" if "grow" in f else ("special" if "special" in f else "neu")))
    # A/B: seit 22.12. heissen die Mittags-Dateien (alte Version, produce.py AB_OLD) nicht mehr "_v12" -> über Slot+Datum erkennen
    if var == "neu" and slot == "mittag" and "2026-12-22" <= e["date"] < "2026-12-28" and e["channel"] in AB_OLD: var = "alt_v12"
    # (überholt seit 20.12.: ab 28.12. gibt es keine alten Versionen mehr, siehe produce.py uses_old)
    sw = AB_SWAP_FROM.get(e["channel"])
    if False and sw and e["date"][:10] >= sw and slot not in ("slot3", "slot4", "lang") and var in ("neu", "alt_v12"):
        swap = dt.date.fromisoformat(e["date"][:10]).toordinal() % 2 == 1
        var = "alt_v12" if (slot == "mittag") != swap else "neu"
    if var == "1pct_test" and e["date"] >= "2026-12-26": var = "selftest"  # 18.12.: neutral, ohne 1%-Behauptung
    if e.get("variant"): var = e["variant"]  # verschobene Videos behalten ihre Variante
    return dict(date=e["date"], channel=e["channel"], slot=slot, variant=var, title=t, len_title=len(t),
                has_number=int(bool(re.search(r"\d", t))), is_question=int("?" in t),
                emoji=int(bool(re.search(r"[\U0001F300-\U0001FAFF☀-➿]", t))))

WEG = {"twopaths", "whichismore"}      # Kanaele geloescht 28.12.2026: Zahlen entfernt, Erkenntnisse im Projekt

def load():
    rows = {}
    if os.path.exists(DB):
        for r in csv.DictReader(open(DB, encoding="utf-8")): rows[(r["date"], r["channel"])] = r
    seen = set()
    for e in json.load(open(os.path.join(R, "log/scheduled.json"))) + json.load(open(os.path.join(R, "log/long.json"))):  # inkl. lange Videos
        if "REPLACED" in e["date"] or e["channel"] in WEG: continue
        k = (e["date"], e["channel"]); seen.add(k)
        rows[k] = rows.get(k, {c: "" for c in COLS}) | features(e)  # Titel/Variante auffrischen, Zahlen behalten
    return {k: r for k, r in rows.items() if k[1] not in WEG and (k in seen or r.get("views_last"))}

def save(rows):
    with open(DB, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS); w.writeheader()
        for k in sorted(rows): w.writerow({c: rows[k].get(c, "") for c in COLS})

def update(stats, now):
    rows = load(); n = 0
    for s in stats:
        k = (s["date"], s["channel"]); r = rows.get(k)
        if r is None: continue
        age = (now - parse(s["date"])).total_seconds() / 3600
        if age < 0: continue
        v = int(s.get("views", 0) or 0)
        r["views_last"], r["age_last_h"] = v, round(age)
        r["likes"], r["comments"] = s.get("likes", r.get("likes", "")), s.get("comments", r.get("comments", ""))
        for col, lo, hi in (("views_1d", 18, 40), ("views_3d", 60, 96), ("views_7d", 150, 200)):
            if lo <= age <= hi and not r.get(col): r[col] = v
        n += 1
    save(rows); print("aktualisiert", n, "von", len(stats))

def report():
    rows = [r for r in load().values() if r.get("views_1d")]
    longs = [r for r in rows if r["slot"] == "lang"]; rows = [r for r in rows if r["slot"] != "lang"]  # lange Videos getrennt, sonst verfälschen sie die Mediane
    if longs: print("\n## Lange Videos – Aufrufe nach 1 Tag"); [print(f"- {r['date'][:10]} {r['channel']}: {r['views_1d']} – {r['title']}") for r in longs]
    def grp(key):
        g = {}
        for r in rows: g.setdefault(key(r), []).append(int(r["views_1d"]))
        return sorted(((k, len(v), int(st.median(v))) for k, v in g.items()), key=lambda x: -x[2])
    for name, key in (("Kanal", lambda r: r["channel"]), ("Kanal+Slot", lambda r: r["channel"] + "/" + r["slot"]),
                      ("Kanal+Variante", lambda r: r["channel"] + "/" + r["variant"]),
                      ("Kanal+Slot+Variante", lambda r: r["channel"] + "/" + r["slot"] + "/" + r["variant"]),
                      ("Zahl im Titel", lambda r: r["has_number"]), ("Frage im Titel", lambda r: r["is_question"]),
                      ("Emoji im Titel", lambda r: r["emoji"])):
        print(f"\n## Median Aufrufe nach 1 Tag – {name} (n)")
        for k, cnt, med in grp(key): print(f"- {k}: {med} ({cnt})")

if __name__ == "__main__":
    if "--report" in sys.argv: report()
    else:
        now = dt.datetime.now(dt.timezone.utc)
        if "--now" in sys.argv: now = parse(sys.argv[sys.argv.index("--now") + 1])
        update(json.load(open(sys.argv[1])) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else [], now)
