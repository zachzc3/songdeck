"""Build dates.json (exact release dates) from the release-date check CSV.

Usage: python build/make_dates.py path/to/release-dates-all-963.csv

dates.json maps each card to the first release date that was found for it:
"YYYY-MM-DD" (exact day), "YYYY-MM" (month only) or "YYYY" (year only).
It never changes songs.json or the printed card years. The page uses a date
only when it falls in the card's own year; otherwise it uses the card's year.
"""
import csv, json, os, re, sys, datetime

src = sys.argv[1]
songs = json.load(open("songs.json"))["songs"]
dates = {}
for row in csv.DictReader(open(src, newline="", encoding="utf-8")):
    card, d = row["card"].strip(), row["found_date"].strip()
    if card in songs and re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", d):
        dates[card] = d
out = {"meta": {"built": datetime.date.today().isoformat(), "count": len(dates),
                "note": "First release dates from the Dec 2026 check. Used only to split years finer; card years come from songs.json."},
       "dates": dict(sorted(dates.items()))}
# keep the hand-made lists: noMonth (month in doubt, skipped by the Month + year timeline) and playMonth (most likely month)
if os.path.exists("dates.json"):
    old = json.load(open("dates.json", encoding="utf-8"))
    # The printed-card CSV does not contain bonus tracks.
    out["dates"].update({k: v for k, v in old.get("dates", {}).items() if k.startswith("x")})
    out["meta"]["count"] = len(out["dates"])
    for key in ("noMonth", "playMonth"):
        if old.get(key):
            out[key] = old[key]
json.dump(out, open("dates.json", "w"), indent=0, ensure_ascii=False)
print(len(out["dates"]), "dates written")
