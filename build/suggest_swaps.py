#!/usr/bin/env python3
"""
For every video in build/video-report.json that won't play on the page, look for
another upload of the same song that does, and write it down as a proposal.

Nothing in songs.json changes here. Proposals go to build/video-swaps.csv:

    id, year, title, artist, problem, old_yt, new_yt, new_video_title, new_channel,
    new_length, new_start (seconds, blank = 0), apply

Look them over (open the new_yt link), then put "yes" in the apply column for the
swaps you want and run build/apply_swaps.py (or the "Apply video swaps" action).
A swap changes only the video id (and resets its start offset to 0). The card
number, title, artist and year stay the same, so the printed cards and the card
guard are unaffected.

Rows already in the CSV keep your apply choices. Cards with no good match get a
row with an empty new_yt so you can paste one in by hand.

Usage:
    python -m pip install yt-dlp
    python build/suggest_swaps.py            # every blocked video in the report
    python build/suggest_swaps.py --limit 5  # first 5 only
    python build/suggest_swaps.py --include-unknown
"""

import argparse
import csv
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from videocheck import check_video, REASONS  # noqa: E402
from build_extras import score, mmss  # noqa: E402  (same search scoring as the bonus songs)

ROOT = os.path.dirname(HERE)
REPORT_JSON = os.path.join(HERE, "video-report.json")
SWAPS_CSV = os.path.join(HERE, "video-swaps.csv")
FIELDS = ["id", "year", "title", "artist", "problem", "old_yt", "new_yt", "new_video_title",
          "new_channel", "new_length", "new_start", "apply"]
BLOCKED = {"removed", "embed_off", "age", "region", "unplayable"}


def load_existing():
    if not os.path.exists(SWAPS_CSV):
        return {}
    with open(SWAPS_CSV, encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def save(rows):
    with open(SWAPS_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["id"]))


def find_replacement(ydl, title, artist, old_yt, country):
    queries = [f"ytsearch10:{artist} - {title} official audio",
               f"ytsearch10:{artist} {title}",
               f"ytsearch10:{title} {artist} lyrics"]
    seen = {old_yt}
    for q in queries:
        try:
            info = ydl.extract_info(q, download=False)
        except Exception as e:
            print(f"    search failed: {e.__class__.__name__}")
            continue
        entries = [e for e in (info.get("entries") or []) if e and e.get("id") and e["id"] not in seen]
        entries.sort(key=lambda e: score(e, title, artist), reverse=True)
        for e in entries:
            seen.add(e["id"])
            if score(e, title, artist) < 0:
                break
            if e.get("playable_in_embed") is False or (e.get("age_limit") or 0) >= 18:
                continue
            status, _ = check_video(e["id"], country)
            if status in ("ok", "unverified"):   # public and embeddable per oEmbed
                return e
            time.sleep(0.5)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-minutes", type=float, default=0,
                    help="stop after this long and save what's found (run again to continue)")
    ap.add_argument("--include-unknown", action="store_true",
                    help="also look for swaps for videos the check couldn't decide on")
    args = ap.parse_args()

    if not os.path.exists(REPORT_JSON):
        sys.exit("No build/video-report.json yet. Run build/check_videos.py first.")
    report = json.load(open(REPORT_JSON, encoding="utf-8"))
    country = report.get("country", "US")
    want = BLOCKED | ({"unknown"} if args.include_unknown else set())
    todo = [r for r in report["results"] if r["status"] in want]
    existing = load_existing()

    try:
        import yt_dlp
    except ImportError:
        sys.exit("yt-dlp isn't installed. Run: python -m pip install yt-dlp")

    rows = dict(existing)
    done = found = 0
    # flat search results (id, title, channel, duration) are enough to rank;
    # each candidate is then checked with the same embed check as the report
    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "extract_flat": "in_playlist",
            "socket_timeout": 20}
    deadline = time.time() + args.max_minutes * 60 if args.max_minutes else None
    stopped_early = False
    # cards never looked up come first, then retries of ones with no pick yet
    todo.sort(key=lambda r: bool(existing.get(r["id"]) and existing[r["id"]].get("old_yt") == r["yt"]))
    with yt_dlp.YoutubeDL(opts) as ydl:
        for r in todo:
            old = existing.get(r["id"])
            # keep a proposal that still targets the same broken video and still has a pick
            if old and old.get("old_yt") == r["yt"] and old.get("new_yt"):
                continue
            if args.limit and done >= args.limit:
                break
            if deadline and time.time() > deadline:
                stopped_early = True
                break
            done += 1
            print(f"  {r['id']} {r['title']} - {r['artist']} ({r['status']})")
            hit = find_replacement(ydl, r["title"], r["artist"], r["yt"], country)
            row = {"id": r["id"], "year": r["year"], "title": r["title"], "artist": r["artist"],
                   "problem": REASONS.get(r["status"], r["status"]), "old_yt": r["yt"],
                   "new_yt": "", "new_video_title": "", "new_channel": "", "new_length": "",
                   "apply": (old or {}).get("apply", "") if old and old.get("old_yt") == r["yt"] else ""}
            if hit:
                found += 1
                row.update(new_yt=hit["id"], new_video_title=hit.get("title", ""),
                           new_channel=hit.get("channel") or hit.get("uploader") or "",
                           new_length=mmss(hit.get("duration")))
                print(f"    -> {hit['id']} {hit.get('title', '')}")
            else:
                print("    -> no playable upload found; left blank for a hand pick")
            rows[r["id"]] = row
            if done % 10 == 0:
                save(list(rows.values()))   # keep progress if the run is cut short

    # drop proposals for cards that now play fine (fixed already, or the video came back)
    still_bad = {r["id"] for r in report["results"] if r["status"] in BLOCKED | {"unknown"}}
    if not report.get("partial") and not stopped_early:
        rows = {k: v for k, v in rows.items() if k in still_bad or (v.get("apply") or "").lower() == "done"}
    save(list(rows.values()))
    print(f"\nLooked for {done} swaps, found {found}. Proposals are in build/video-swaps.csv.")
    if stopped_early:
        left = sum(1 for r in todo if not (rows.get(r["id"]) or {}).get("old_yt") == r["yt"])
        print(f"Stopped at the time limit; {left} still to look up. Run it again to continue.")


if __name__ == "__main__":
    main()
