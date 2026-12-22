#!/usr/bin/env python3
"""
Build extras.json (Buckhouse bonus songs) from build/extras.csv.

You edit build/extras.csv (one row per song: year, title, artist, genre).
This script fills in the YouTube video for each row that doesn't have one yet,
checks the video is allowed to play inside another site (embeddable), writes the
video id, start and length back into the CSV, and then writes extras.json.

It never guesses video ids. Each id comes from a real YouTube search, and each
one is checked for embedding before it's used. Rows it can't fill are left
blank in the CSV and skipped in extras.json, and it prints them at the end.

Setup (once):
    python -m pip install yt-dlp

Usage:
    python build/build_extras.py              # look up missing ids, then write extras.json
    python build/build_extras.py --limit 10   # only look up 10 rows (good first test)
    python build/build_extras.py --no-search  # just rebuild extras.json from the CSV
    python build/build_extras.py --recheck    # re-check every filled id still embeds

You can also paste a video id into the yt column yourself; the script keeps it
(and checks it embeds). Then run build/check_deck.py before you push.

CSV columns:
    id          x0001, x0002 ... (stable; new rows without an id get the next number)
    year        the year the song came out (same rule as the cards)
    title, artist, genre
    confidence  "sure" or "check" (check = I wasn't certain of the year; have a look)
    note        why it's marked check
    yt, start, length   filled by this script
"""

import argparse
import csv
import json
import os
import re
import sys
import time
import datetime
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "build", "extras.csv")
OUT_PATH = os.path.join(ROOT, "extras.json")
FIELDS = ["id", "year", "title", "artist", "genre", "confidence", "note", "yt", "start", "length"]
YT_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
BAD_WORDS = ("live", "cover", "karaoke", "instrumental", "remix", "reaction", "8d", "slowed",
             "sped up", "nightcore", "tutorial", "lesson", "piano version", "acoustic")


def mmss(sec):
    sec = int(round(sec or 0))
    return f"{sec // 60}:{sec % 60:02d}"


def embeddable(video_id):
    """YouTube's oEmbed answers 200 for embeddable videos and 401/403/404 otherwise."""
    url = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
        "https://www.youtube.com/watch?v=" + video_id, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": "songdeck-extras/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status == 200
    except Exception:
        return False


def score(entry, title, artist):
    t = (entry.get("title") or "").lower()
    ch = (entry.get("channel") or entry.get("uploader") or "").lower()
    dur = entry.get("duration") or 0
    s = 0
    if not (60 <= dur <= 900):
        return -999
    for w in BAD_WORDS:
        if w in t and w not in title.lower():
            s -= 50
    a = artist.lower().split("&")[0].split(",")[0].strip()
    if a and a in ch:
        s += 40
    if ch.endswith("- topic"):
        s += 35          # YouTube's auto-generated "Artist - Topic" audio uploads
    if "vevo" in ch:
        s += 30
    if "official" in t:
        s += 15
    if title.lower()[:20] in t:
        s += 20
    if "lyric" in t:
        s -= 5
    return s


def search(ydl, title, artist):
    query = f"ytsearch8:{artist} - {title} official audio"
    info = ydl.extract_info(query, download=False)
    entries = [e for e in (info.get("entries") or []) if e and e.get("id")]
    entries.sort(key=lambda e: score(e, title, artist), reverse=True)
    for e in entries:
        if score(e, title, artist) < 0:
            break
        if e.get("playable_in_embed") is False:
            continue
        if embeddable(e["id"]):
            return e
    return None


def load_rows():
    with open(CSV_PATH, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    used = {int(r["id"][1:]) for r in rows if re.match(r"^x\d+$", r.get("id") or "")}
    nxt = max(used or {0}) + 1
    for r in rows:
        for k in FIELDS:
            r.setdefault(k, "")
        if not re.match(r"^x\d+$", r["id"] or ""):
            r["id"] = f"x{nxt:04d}"
            nxt += 1
    return rows


def save_rows(rows):
    with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_json(rows):
    try:
        with open(OUT_PATH, encoding="utf-8") as f:
            before = json.load(f)["songs"]
    except FileNotFoundError:
        before = {}
    songs = {}
    for r in rows:
        if not YT_RE.match(r["yt"] or ""):
            continue
        songs[r["id"]] = {
            "yt": r["yt"],
            "start": int(r["start"] or 0),
            "year": int(r["year"]),
            "title": r["title"],
            "artist": r["artist"],
            "length": r["length"] or "",
            "genre": r["genre"] or "",
        }
        if r.get("confidence") == "check":
            songs[r["id"]]["check"] = True
        # keep the stream numbers the Monday job added
        was = before.get(r["id"]) or {}
        if (was.get("title"), was.get("artist")) == (r["title"], r["artist"]):
            songs[r["id"]].update({k: was[k] for k in ("streams", "daily", "tier", "streamsAsOf") if k in was})
    out = {
        "meta": {
            "built": datetime.date.today().isoformat(),
            "count": len(songs),
            "note": "Buckhouse bonus songs. Built from build/extras.csv by build/build_extras.py. "
                    "Ids are x0001, x0002 ... and never clash with cards s001-s963.",
        },
        "songs": dict(sorted(songs.items())),
    }
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return len(songs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="only look up this many rows")
    ap.add_argument("--no-search", action="store_true", help="don't search, just rebuild extras.json")
    ap.add_argument("--recheck", action="store_true", help="re-check filled ids still embed")
    args = ap.parse_args()

    rows = load_rows()
    missing = []

    if not args.no_search:
        try:
            import yt_dlp
        except ImportError:
            sys.exit("yt-dlp isn't installed. Run: python -m pip install yt-dlp")
        opts = {"quiet": True, "no_warnings": True, "extract_flat": False, "skip_download": True}
        done = 0
        with yt_dlp.YoutubeDL(opts) as ydl:
            for r in rows:
                if r["yt"]:
                    if args.recheck and not embeddable(r["yt"]):
                        print(f"  {r['id']} {r['title']}: {r['yt']} no longer embeds, clearing it")
                        r["yt"] = r["length"] = ""
                    if r["yt"]:
                        continue
                if args.limit and done >= args.limit:
                    continue
                done += 1
                try:
                    hit = search(ydl, r["title"], r["artist"])
                except Exception as e:
                    print(f"  {r['id']} {r['title']}: search failed ({e.__class__.__name__}: {e})")
                    hit = None
                if hit:
                    r["yt"] = hit["id"]
                    r["start"] = r["start"] or "0"
                    r["length"] = mmss(hit.get("duration"))
                    print(f"  {r['id']} {r['year']} {r['title']} / {r['artist']} -> {hit['id']}  "
                          f"[{hit.get('channel') or hit.get('uploader')}] {hit.get('title')}")
                else:
                    print(f"  {r['id']} {r['title']}: no embeddable official upload found")
                save_rows(rows)       # save as we go, so a stop part-way keeps the work
                time.sleep(1)

    missing = [r for r in rows if not r["yt"]]
    save_rows(rows)
    n = write_json(rows)
    print(f"\nextras.json now has {n} songs.")
    if missing:
        print(f"{len(missing)} rows still have no video (left out of extras.json):")
        for r in missing:
            print(f"  {r['id']} {r['year']} {r['title']} / {r['artist']}")
    print("Next: python build/check_deck.py, then listen to a few per decade before you push.")


if __name__ == "__main__":
    main()
