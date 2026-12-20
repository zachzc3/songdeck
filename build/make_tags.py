#!/usr/bin/env python3
"""
Build tags.json (the "Song types" choice in setup) from build/tags.csv.

You edit build/tags.csv, one row per song (cards and Buckhouse songs):
    id, title, artist   which song (title and artist are only there to read)
    genre               one of GENRES below
    christmas, movie, non_english
                        x = yes, blank = no
                        movie = made for, or made famous by, a movie, TV show or musical
                        non_english = the main part, or a big part, isn't sung in English

Then run:  python build/make_tags.py   and   python build/check_deck.py
A song with no row still plays, but the song types can't include or leave it out.
"""
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENRES = ["Pop", "Rock", "Alternative", "Hip-Hop", "R&B & Soul", "Country", "Dance & Electronic", "Disco & Funk",
          "Rock & Roll", "Jazz & Standards", "Metal", "Latin", "Reggae & Caribbean", "Folk", "Holiday"]


def main():
    with open(os.path.join(ROOT, "build", "tags.csv"), encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    bad = [r["id"] + ": " + r["genre"] for r in rows if r["genre"] not in GENRES]
    if bad:
        sys.exit("Unknown genre (see GENRES in this file):\n  " + "\n  ".join(bad))
    tags = {}
    for r in rows:
        t = {"g": r["genre"]}
        kinds = [k for k, col in (("xmas", "christmas"), ("movie", "movie"), ("lang", "non_english")) if r[col].strip()]
        if kinds:
            t["k"] = kinds
        tags[r["id"]] = t
    with open(os.path.join(ROOT, "tags.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(i)}:{json.dumps(t, separators=(',', ':'))}" for i, t in sorted(tags.items())) + "\n}\n")
    print(f"tags.json: {len(tags)} songs, " + ", ".join(f"{sum(k in t.get('k', []) for t in tags.values())} {k}" for k in ("xmas", "movie", "lang")))


if __name__ == "__main__":
    main()
