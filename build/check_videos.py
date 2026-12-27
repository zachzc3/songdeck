#!/usr/bin/env python3
"""
Check every card video (songs.json) and every bonus song (extras.json) for
whether it plays on the page, and write a report of the ones that don't.

Writes:
    build/video-report.json   full results (machine-readable, used by suggest_swaps.py)
    build/video-report.md     the same, as a readable list

Usage:
    python build/check_videos.py               # everything
    python build/check_videos.py --limit 20    # first 20 only (quick test)
    python build/check_videos.py --only s042,s500
    python build/check_videos.py --country GB  # check as if from another country

It only reads YouTube; it never changes songs.json. Needs youtube.com to be
reachable, so it's meant to run on GitHub (Actions tab, "Check card videos").
"""

import argparse
import concurrent.futures as cf
import datetime
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from videocheck import check_video, self_test, BLOCKED, PLAYABLE, REASONS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_JSON = os.path.join(ROOT, "build", "video-report.json")
REPORT_MD = os.path.join(ROOT, "build", "video-report.md")
ORDER = ["allowed", "unverified", "removed", "embed_off", "age", "region", "premium", "unplayable", "unknown"]


def load_songs():
    items = []
    deck = json.load(open(os.path.join(ROOT, "songs.json"), encoding="utf-8"))
    for sid, s in deck["songs"].items():
        items.append((sid, s, "card"))
    xp = os.path.join(ROOT, "extras.json")
    if os.path.exists(xp):
        for sid, s in (json.load(open(xp, encoding="utf-8")).get("songs") or {}).items():
            items.append((sid, s, "bonus"))
    return items


def write_md(report):
    c = report["counts"]
    lines = [
        "# Card videos that won't play on the page",
        "",
        f"Checked {report['checked']} from {report['country']}: {report['total']} videos "
        f"({report['cards']} cards, {report['bonus']} bonus songs).",
        "",
        f"Self-test: {report['selfTest']}.",
        "",
    ]
    if c.get("ok"):
        lines.append(f"- Plays on the page: **{c['ok']}**")
    for k in ORDER:
        if c.get(k):
            lines.append(f"- {REASONS[k][0].upper() + REASONS[k][1:]}: **{c[k]}**")
    lines.append("")
    unv = c.get("unverified", 0)
    if unv:
        lines += [f"The {unv} *unverified* videos are public and allow playing on other sites, "
                  "but YouTube didn't say whether they're blocked. They're left out of the swap list.", ""]
    bad = [r for r in report["results"] if r["status"] not in PLAYABLE]
    if not bad:
        lines.append("No video was found blocked.")
    for k in ORDER:
        rows = [r for r in bad if r["status"] == k]
        if not rows:
            continue
        lines += ["", f"## {REASONS[k][0].upper() + REASONS[k][1:]} ({len(rows)})", "",
                  "| Card | Year | Title | Artist | Video | Detail |", "|---|---|---|---|---|---|"]
        for r in rows:
            t = r["title"].replace("|", "/")
            a = r["artist"].replace("|", "/")
            d = (r.get("detail") or "").replace("|", "/")[:80]
            lines.append(f"| {r['id']} | {r['year']} | {t} | {a} | "
                         f"[{r['yt']}](https://www.youtube.com/watch?v={r['yt']}) | {d} |")
    lines += ["", "Cards marked *unknown* are worth a second run before swapping anything.",
              "Next step: run \"Suggest replacement videos\" (or build/suggest_swaps.py)."]
    with open(REPORT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="", help="comma-separated card ids")
    ap.add_argument("--country", default="US")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    items = load_songs()
    if args.only:
        want = {x.strip() for x in args.only.split(",") if x.strip()}
        items = [i for i in items if i[0] in want]
    if args.limit:
        items = items[:args.limit]

    t0 = time.time()
    trusted, tested = self_test(args.country)
    print(f"Self-test: {tested}")
    if not trusted:
        print("The check can't tell blocked videos from good ones right now, so nothing was saved. "
              "YouTube probably changed its answers: see classify() in build/videocheck.py.")
        sys.exit(2)
    results = []

    def one(item):
        sid, s, kind = item
        time.sleep(random.random() * 0.4)   # spread requests out a little
        status, detail = check_video(s.get("yt") or "", args.country)
        return {"id": sid, "kind": kind, "year": s.get("year"), "title": s.get("title", ""),
                "artist": s.get("artist", ""), "yt": s.get("yt") or "", "status": status,
                "detail": detail}

    with cf.ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        for n, r in enumerate(ex.map(one, items), 1):
            results.append(r)
            if r["status"] not in PLAYABLE:
                print(f"  {r['id']} {r['title']} - {r['artist']}: {r['status']} {r['detail']}", flush=True)
            if n % 100 == 0:
                print(f"... {n}/{len(items)} checked")

    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print(f"\nChecked {len(results)} videos in {time.time() - t0:.0f}s: " +
          ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    trusted, tested = self_test(args.country)   # again, in case YouTube changed its answers partway
    print(f"Self-test afterwards: {tested}")
    if not trusted:
        print("The check stopped telling blocked videos from good ones partway, so nothing was saved. Try again later.")
        sys.exit(2)
    # Too many of either means YouTube was turning the checker away, not that the songs broke.
    unsure = counts.get("unverified", 0) + counts.get("unknown", 0)
    blocked = sum(n for k, n in counts.items() if k in BLOCKED)
    if len(results) >= 50 and (unsure > 0.2 * len(results) or blocked > 0.2 * len(results)):
        print(f"{unsure} unclear and {blocked} blocked is too many to believe, so nothing was saved. Try again later.")
        sys.exit(2)
    report = {
        "checked": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "country": args.country,
        "total": len(results),
        "cards": sum(1 for r in results if r["kind"] == "card"),
        "bonus": sum(1 for r in results if r["kind"] == "bonus"),
        "counts": counts,
        "selfTest": tested,
        "partial": bool(args.limit or args.only),
        "results": results,
    }
    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
        f.write("\n")
    write_md(report)


if __name__ == "__main__":
    main()
