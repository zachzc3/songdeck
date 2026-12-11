#!/usr/bin/env python3
"""
Apply the video swaps you approved in build/video-swaps.csv.

Only rows with "yes" in the apply column are used (or every row with a new_yt
when you pass --all). For each one it re-checks that the new video plays on the
page, then changes ONLY that song's video id (and sets its start to 0). Card
number, title, artist and year are never touched, so the printed cards keep
working and build/check_deck.py still passes. Applied rows are marked "done".

Cards (s001-s963) are changed in songs.json. Bonus songs (x0001...) are changed
in build/extras.csv, then extras.json is rebuilt.

Usage:
    python build/apply_swaps.py            # rows marked yes
    python build/apply_swaps.py --all      # every proposal that has a new_yt
    python build/apply_swaps.py --no-check # skip the re-check (offline)
"""

import argparse
import csv
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from videocheck import check_video, YT_RE  # noqa: E402

ROOT = os.path.dirname(HERE)
SWAPS_CSV = os.path.join(HERE, "video-swaps.csv")
SONGS = os.path.join(ROOT, "songs.json")
EXTRAS_CSV = os.path.join(HERE, "extras.csv")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="apply every proposal with a new_yt")
    ap.add_argument("--no-check", action="store_true", help="don't re-check the new videos")
    args = ap.parse_args()

    if not os.path.exists(SWAPS_CSV):
        sys.exit("No build/video-swaps.csv yet. Run build/suggest_swaps.py first.")
    with open(SWAPS_CSV, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)

    deck = json.load(open(SONGS, encoding="utf-8"))
    with open(EXTRAS_CSV, encoding="utf-8", newline="") as f:
        xr = csv.DictReader(f)
        xfields = xr.fieldnames
        extras = list(xr)
    xby = {r["id"]: r for r in extras}

    applied = skipped = 0
    for r in rows:
        mark = (r.get("apply") or "").strip().lower()
        if mark == "done":
            continue
        if not (mark in ("yes", "y", "1", "true") or (args.all and r.get("new_yt"))):
            continue
        sid, new = r["id"], (r.get("new_yt") or "").strip()
        if not YT_RE.match(new):
            print(f"  {sid}: no valid new_yt, skipped")
            skipped += 1
            continue
        target = deck["songs"].get(sid) if sid.startswith("s") else xby.get(sid)
        if target is None:
            print(f"  {sid}: not found, skipped")
            skipped += 1
            continue
        if (target.get("yt") or "") != r.get("old_yt"):
            print(f"  {sid}: its video changed since the proposal ({target.get('yt')}), skipped")
            skipped += 1
            continue
        if not args.no_check:
            status, detail = check_video(new)
            if status not in ("ok", "unverified"):
                print(f"  {sid}: new video {new} doesn't play on the page ({status} {detail}), skipped")
                skipped += 1
                continue
        target["yt"] = new
        target["start"] = 0 if sid.startswith("s") else "0"
        r["apply"] = "done"
        applied += 1
        print(f"  {sid} {r['title']}: {r['old_yt']} -> {new}")

    if applied:
        with open(SONGS, "w", encoding="utf-8") as f:
            json.dump(deck, f, indent=1, ensure_ascii=False)   # same layout as refresh_streams.py
        with open(EXTRAS_CSV, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=xfields, lineterminator="\n")
            w.writeheader()
            w.writerows(extras)
        if any(r["id"].startswith("x") and r["apply"] == "done" for r in rows):
            subprocess.run([sys.executable, os.path.join(HERE, "build_extras.py"), "--no-search"], check=True)
        with open(SWAPS_CSV, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print(f"\nApplied {applied} swaps, skipped {skipped}. Run build/check_deck.py before pushing.")


if __name__ == "__main__":
    main()
