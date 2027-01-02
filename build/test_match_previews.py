#!/usr/bin/env python3
"""Offline test of the Quick clips matcher, with made-up Apple answers. Touches no real files."""

import contextlib
import csv
import io
import json
import os
import sys
import tempfile
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import match_previews as m  # noqa: E402

bad = total = 0


def check(name, want, got):
    global bad, total
    total += 1
    if want != got:
        bad += 1
        print(f"FAIL {name}: expected {want!r}, got {got!r}")


def song(title, artist, length="3:00"):
    return {"title": title, "artist": artist, "length": length, "year": 1970}


def apple(title, artist, length="3:00", album="Album", tid=1, host="audio-ssl.itunes.apple.com"):
    return {"trackId": tid, "trackName": title, "artistName": artist, "collectionName": album, "releaseDate": "1999-01-01T00:00:00Z",
            "trackTimeMillis": m.secs(length) * 1000, "previewUrl": f"https://{host}/{tid}.m4a", "trackViewUrl": f"https://music.apple.com/us/{tid}"}


CASES = [
    # name, want, our song, Apple's results
    ("same song", "accept", song("Rich Girl", "Daryl Hall & John Oates"), [apple("Rich Girl", "Daryl Hall & John Oates")]),
    ("remastered", "accept", song("Hey Jude", "The Beatles"), [apple("Hey Jude - Remastered 2015", "The Beatles")]),
    ("remastered, year first", "accept", song("Hey Jude", "The Beatles"), [apple("Hey Jude (2015 Remaster)", "Beatles")]),
    ("accents and quotes", "accept", song("Señorita", "Beyoncé"), [apple("Senorita", "Beyonce")]),
    ("feat. and &", "accept", song("Yeah!", "USHER, Lil Jon, Ludacris"), [apple("Yeah! (feat. Lil Jon & Ludacris)", "USHER")]),
    ("subtitle missing at Apple", "accept", song("(Sittin' On) The Dock of the Bay", "Otis Redding"), [apple("The Dock of the Bay", "Otis Redding")]),
    ("dollar sign", "accept", song("TiK ToK", "Kesha"), [apple("TiK ToK", "Ke$ha")]),
    ("word in our own title", "accept", song("Live and Let Die", "Paul McCartney & Wings"), [apple("Live and Let Die", "Paul McCartney & Wings", album="Live and Let Die")]),
    ("live take of it", "none", song("Live and Let Die", "Paul McCartney & Wings"), [apple("Live and Let Die (Live)", "Paul McCartney & Wings")]),
    ("10s apart", "accept", song("Layla", "Derek"), [apple("Layla", "Derek", "3:10")]),
    ("11s apart", "review", song("Layla", "Derek"), [apple("Layla", "Derek", "3:11")]),
    ("karaoke artist", "none", song("Layla", "Derek"), [apple("Layla", "Karaoke Stars")]),
    ("karaoke title", "none", song("Layla", "Derek"), [apple("Layla (Karaoke Version)", "Derek")]),
    ("tribute album", "none", song("Layla", "Derek"), [apple("Layla", "Derek", album="A Tribute to Derek")]),
    ("instrumental", "none", song("Layla", "Derek"), [apple("Layla (Instrumental)", "Derek")]),
    ("remix", "none", song("Layla", "Derek"), [apple("Layla (Bob Remix)", "Derek")]),
    ("sped up", "none", song("Layla", "Derek"), [apple("Layla - Sped Up", "Derek")]),
    ("slowed", "none", song("Layla", "Derek"), [apple("Layla (Slowed + Reverb)", "Derek")]),
    ("re-recorded", "none", song("Layla", "Derek"), [apple("Layla (Re-Recorded)", "Derek")]),
    ("rerecorded", "none", song("Layla", "Derek"), [apple("Layla (Rerecorded Version)", "Derek")]),
    ("Taylor's Version", "none", song("Love Story", "Taylor Swift"), [apple("Love Story (Taylor’s Version)", "Taylor Swift")]),
    ("live album", "none", song("Layla", "Derek"), [apple("Layla", "Derek", album="Live at Wembley")]),
    ("album that may be live", "review", song("Doll Parts", "Hole"), [apple("Doll Parts", "Hole", album="Live Through This")]),
    ("unknown subtitle", "review", song("Layla", "Derek"), [apple("Layla (Piano Coda)", "Derek")]),
    ("only the guest matches", "review", song("I'll Never Smile Again", "Tommy Dorsey with Frank Sinatra"), [apple("I'll Never Smile Again", "Frank Sinatra")]),
    ("other artist", "none", song("Layla", "Derek"), [apple("Layla", "Eric")]),
    ("artist inside another name", "none", song("Fire", "Train"), [apple("Fire", "Soul Train Band")]),
    ("other title", "none", song("Hello", "Adele"), [apple("Hello Again", "Adele")]),
    ("nothing found", "none", song("Layla", "Derek"), []),
    ("same recording, many albums", "accept", song("Layla", "Derek"), [apple("Layla", "Derek", "3:02"), apple("Layla", "Derek", "3:00", tid=2)]),
    ("two recordings", "review", song("Layla", "Derek"), [apple("Layla", "Derek", "3:08"), apple("Layla", "Derek", "3:00", tid=2)]),
    ("good one beside a live one", "accept", song("Layla", "Derek"), [apple("Layla (Live)", "Derek"), apple("Layla", "Derek", "3:01", tid=2)]),
    ("our remix", "accept", song("Cheerleader", "OMI (Felix Jaehn Remix)"), [apple("Cheerleader (Felix Jaehn Remix) [Radio Edit]", "OMI")]),
    ("someone else's remix", "review", song("Cheerleader", "OMI (Felix Jaehn Remix)"), [apple("Cheerleader (Bob Remix)", "OMI")]),
    ("not an Apple link", "none", song("Layla", "Derek"), [apple("Layla", "Derek", host="apple.com.evil.test")]),
]
for name, want, ours, results in CASES:
    check(name, want, m.match(ours, results)[0])
check("closest length wins", 2, m.match(song("Layla", "Derek"), [apple("Layla", "Derek", "3:03"), apple("Layla", "Derek", "3:00", tid=2)])[2]["trackId"])

# ---- whole runs, in a temp folder with a fake Apple
with tempfile.TemporaryDirectory() as tmp:
    os.mkdir(os.path.join(tmp, "build"))
    m.ROOT, m.PREVIEWS = tmp, os.path.join(tmp, "previews.json")
    m.REPORT, m.APPROVED = [os.path.join(tmp, "build", f) for f in ("preview-report.csv", "approved-previews.csv")]
    with open(os.path.join(tmp, "songs.json"), "w", encoding="utf-8") as f:
        json.dump({"songs": {"s001": song("One", "Ann"), "s002": song("Two", "Ánn"), "s003": song("Three", "Ann"), "s004": song("Four", "Ann")}}, f)
    with open(os.path.join(tmp, "extras.json"), "w", encoding="utf-8") as f:
        json.dump({"songs": {"x0001": song("Five", "Ann")}}, f)
    ANSWERS = {"One": [apple("One", "Ann", tid=11)], "Two": [apple("Two", "Ann", "4:00", tid=12)], "Three": [], "Four": [apple("Four", "Ann", tid=14)], "Five": [apple("Five", "Ann", tid=15)]}
    asked, naps, refuse = [], [], []
    m.time.sleep = naps.append

    class Answer(io.BytesIO):
        pass

    def urlopen(req, timeout=0):
        q = dict(m.urllib.parse.parse_qsl(m.urllib.parse.urlsplit(req.full_url).query))
        if refuse and refuse.pop(0):
            raise urllib.error.HTTPError(req.full_url, 403, "no", {}, None)
        asked.append(q.get("term") or q["id"])
        return Answer(json.dumps({"results": [apple("Other", "Ann", tid=int(q["id"]))] if "id" in q else ANSWERS[q["term"].split()[-1]]}).encode())
    m.urllib.request.urlopen = urlopen

    def go(*argv):
        sys.argv = ["match_previews.py", *argv]
        code = 0
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                m.main()
            except SystemExit as e:
                code = e.code
        return code, {k: v["id"] for k, v in json.load(open(m.PREVIEWS, encoding="utf-8"))["songs"].items()}

    def decide(*rows):
        with open(m.APPROVED, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([["id", "decision", "track_id"], *rows])

    check("trial", (0, {"s001": 11}), go("--limit", "2"))
    check("trial asked for two", 2, len(asked))
    check("carries on, no repeats", (0, {"s001": 11, "s004": 14, "x0001": 15}), go())
    check("asked once each", 5, len(asked))
    decide(["s001", "reject", ""], ["s002", "approve", ""], ["s003", "approve", "99"])
    check("decisions win", (0, {"s002": 12, "s003": 99, "s004": 14, "x0001": 15}), go("--rebuild"))
    check("only the named recording was looked up", ["99"], asked[5:])
    ANSWERS["Two"] = []
    check("a pinned approval survives a redo", 12, go("--ids", "s001,s002")[1].get("s002"))
    refuse[:] = [True, False]
    naps.clear()
    check("a short refusal is waited out", 0, go("--ids", "s004")[0])
    check("waited two minutes", True, 120 in naps)
    refuse[:] = [True] * 4
    naps.clear()
    check("a long refusal stops the run, saved songs stay", (2, 4), (lambda r: (r[0], len(r[1])))(go("--ids", "s004")))
    check("four tries, no more", ([], [120, 300, 600]), (refuse, [n for n in naps if n > 60]))
    decide(["s999", "approve", ""])
    check("a typo in the decisions stops", 2, go("--rebuild")[0])

print(f"{total - bad} of {total} matcher tests passed")
sys.exit(1 if bad else 0)
