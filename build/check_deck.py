#!/usr/bin/env python3
"""
Guard for the printed Song Deck cards.

The 963 printed cards point at songs.json by id (s001 to s963). If a card's id,
year, title or artist ever changes, a printed card starts answering wrong.
This script compares songs.json with build/card-lock.json and fails if anything
a card depends on has moved. It also checks extras.json (Buckhouse bonus songs).

Run it locally:   python build/check_deck.py
It also runs on every push (.github/workflows/check-deck.yml).

What fails:
  - a card id added, removed or renamed
  - a card's year, title or artist changed (a year may differ from the printed
    card only where build/approved-years.json lists that card and its new year)
  - songs.json meta.count isn't 963
  - an extras id that isn't "x" plus digits, or that clashes with a card id
  - an extras year that isn't a whole number, or a yt id that isn't 11 characters
  - an extra that duplicates a card or another extra (same title + artist)
  - previews.json (Quick clips), if it's there: an id that isn't a song, or a link
    that isn't https on an Apple host
What only warns:
  - a card's yt id changed (you may swap a dead video, and that's fine)

The Monday streams job only touches stream fields, so it always passes.
"""

import json
import os
import re
import sys
import unicodedata
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECTED_CARDS = 963
YT_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
EXTRA_ID_RE = re.compile(r"^x\d{4,}$")


def load(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return json.load(f)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\(.*?\)|\[.*?\]", "", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def first_artist(a):
    # "Nelly, Kelly Rowland" / "Judy Garland/Wizard of Oz" / "X & Y" -> first name only
    return norm(re.split(r",|/|&| feat\.? | ft\.? | and ", str(a or ""), maxsplit=1)[0])


def apple_url(u):
    try:
        p = urllib.parse.urlsplit(str(u or ""))
        return p.scheme == "https" and (p.hostname or "").endswith(".apple.com")
    except ValueError:
        return False


def main():
    errors, warnings = [], []

    deck = load("songs.json")
    lock = load("build/card-lock.json")["cards"]
    try:
        approved = load("build/approved-years.json")["cards"]
    except FileNotFoundError:
        approved = {}
    for cid, a in approved.items():
        if cid not in lock:
            errors.append(f"approved-years.json lists {cid}, which isn't a printed card")
        elif a.get("printed") != lock[cid]["year"]:
            errors.append(f"approved-years.json says {cid} was printed as {a.get('printed')}, card-lock says {lock[cid]['year']}")
    songs = deck.get("songs", {})

    count = (deck.get("meta") or {}).get("count")
    if count != EXPECTED_CARDS:
        errors.append(f"songs.json meta.count is {count}, expected {EXPECTED_CARDS}")
    if len(songs) != EXPECTED_CARDS:
        errors.append(f"songs.json has {len(songs)} songs, expected {EXPECTED_CARDS}")

    for cid in sorted(set(lock) - set(songs)):
        errors.append(f"card {cid} is missing from songs.json")
    for cid in sorted(set(songs) - set(lock)):
        errors.append(f"songs.json has a new id {cid} that isn't a printed card")

    for cid, want in lock.items():
        have = songs.get(cid)
        if not have:
            continue
        for field in ("year", "title", "artist"):
            expect = approved[cid]["year"] if field == "year" and cid in approved else want[field]
            if have.get(field) != expect:
                errors.append(f"card {cid} {field} changed: {expect!r} -> {have.get(field)!r}")
        if not YT_RE.match(str(have.get("yt", ""))):
            warnings.append(f"card {cid} yt id looks wrong: {have.get('yt')!r}")

    # yt changes are only a warning; compare with the previous commit when git is around
    try:
        import subprocess
        prev = subprocess.run(["git", "show", "HEAD~1:songs.json"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout
        prev_songs = json.loads(prev).get("songs", {})
        for cid, s in songs.items():
            p = prev_songs.get(cid)
            if p and p.get("yt") != s.get("yt"):
                warnings.append(f"card {cid} yt changed: {p.get('yt')} -> {s.get('yt')}")
    except Exception:
        pass

    # ---- extras.json
    card_keys = {(norm(s["title"]), first_artist(s["artist"])) for s in songs.values()}
    try:
        extras = load("extras.json")
    except FileNotFoundError:
        extras = {"songs": {}}
        warnings.append("extras.json not found (Buckhouse will use the cards alone)")
    ex = extras.get("songs", {})
    ex_meta = extras.get("meta", {})
    if "count" in ex_meta and ex_meta["count"] != len(ex):
        errors.append(f"extras.json meta.count is {ex_meta['count']} but it holds {len(ex)} songs")
    seen = {}
    for xid, s in ex.items():
        if not EXTRA_ID_RE.match(xid):
            errors.append(f"extras id {xid!r} must be x plus digits (x0001)")
        if xid in songs:
            errors.append(f"extras id {xid} clashes with a card id")
        y = s.get("year")
        if not isinstance(y, int) or isinstance(y, bool):
            errors.append(f"extra {xid} year {y!r} isn't a whole number")
        if not YT_RE.match(str(s.get("yt", ""))):
            errors.append(f"extra {xid} yt id {s.get('yt')!r} isn't 11 characters")
        for field in ("title", "artist"):
            if not str(s.get(field, "")).strip():
                errors.append(f"extra {xid} has no {field}")
        key = (norm(s.get("title")), first_artist(s.get("artist")))
        if key in card_keys:
            errors.append(f"extra {xid} duplicates a card: {s.get('title')} / {s.get('artist')}")
        if key in seen:
            errors.append(f"extra {xid} duplicates extra {seen[key]}: {s.get('title')} / {s.get('artist')}")
        seen[key] = xid

    # ---- tags.json (song types). A song without a tag still plays, so that only warns
    try:
        tags = load("tags.json")
    except FileNotFoundError:
        tags = {}
        warnings.append("tags.json not found (the Song types choice will be hidden)")
    untagged = sorted((set(songs) | set(ex)) - set(tags))
    if tags and untagged:
        warnings.append(f"{len(untagged)} songs have no row in build/tags.csv: " + ", ".join(untagged[:10]))
    for i in sorted(set(tags) - set(songs) - set(ex)):
        errors.append(f"tags.json has {i}, which isn't a song")

    # ---- previews.json (Quick clips). Optional: without it the game looks clips up itself
    try:
        previews = load("previews.json")
    except FileNotFoundError:
        previews = {}
    clips = previews.get("songs", {})
    if previews and (previews.get("meta") or {}).get("count") != len(clips):
        errors.append(f"previews.json meta.count is {(previews.get('meta') or {}).get('count')} but it holds {len(clips)} songs")
    for i, c in clips.items():
        if i not in songs and i not in ex:
            errors.append(f"previews.json has {i}, which isn't a song")
        if not isinstance(c.get("id"), int) or isinstance(c.get("id"), bool):
            errors.append(f"previews.json {i} id {c.get('id')!r} isn't a whole number")
        for field in ("url", "link"):
            if not apple_url(c.get(field)):
                errors.append(f"previews.json {i} {field} isn't an https Apple link: {c.get(field)!r}")

    # ---- open tabs update themselves only if the page and sw.js name the same build
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    page, sorter = [re.search(r'<meta name="build" content="([^"]+)"', open(os.path.join(root, f), encoding="utf-8").read()) for f in ("game.html", "index.html")]
    cache = re.search(r'const CACHE = "([^"]+)"', open(os.path.join(root, "sw.js"), encoding="utf-8").read())
    if not page or not sorter or not cache or not page.group(1) == sorter.group(1) == cache.group(1):
        errors.append("the build in the <meta> of game.html and index.html and CACHE in sw.js must be the same")

    # ---- the printed QR codes open index.html?s=..., which has to hand them to cards.html
    if 'location.replace("./cards.html" + location.search' not in open(os.path.join(root, "index.html"), encoding="utf-8").read():
        errors.append("index.html no longer passes ?s= card links to cards.html, so the printed QR codes would stop working")
    if not os.path.exists(os.path.join(root, "cards.html")):
        errors.append("cards.html is missing: every printed QR code opens it")
    elif 'fetch("./game.html"' not in open(os.path.join(root, "cards.html"), encoding="utf-8").read():
        errors.append("cards.html no longer loads game.html, so the printed cards would open nothing")

    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:", e)
    if errors:
        print(f"\nDeck check FAILED with {len(errors)} problem(s). The printed cards depend on songs.json; see build/card-lock.json.")
        sys.exit(1)
    print(f"Deck check passed: {len(songs)} cards locked ({len(approved)} with an approved year correction), {len(ex)} Buckhouse extras OK.")


if __name__ == "__main__":
    main()
