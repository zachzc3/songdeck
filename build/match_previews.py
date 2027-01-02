#!/usr/bin/env python3
"""
Find Apple's 30-second preview for every song (Quick clips) and write previews.json.

Run it on your own computer, from the songdeck folder. Apple blocks cloud machines.

    python build/match_previews.py --limit 50          # trial: look up 50 songs, then stop
    python build/match_previews.py                     # the rest (about 2 hours)
    python build/match_previews.py --ids s001,x0001    # redo just these songs
    python build/match_previews.py --rebuild           # only apply approved-previews.csv

It saves after every song. Stop it any time with Ctrl+C and run it again to carry on.
Close the report in Excel first: an open spreadsheet can't be saved over.

Writes
  previews.json               accepted songs only. The game reads this.
  build/preview-report.csv    every song looked up so far, and why it got its status:
                              accept, review (you decide) or none (plays on YouTube)
Reads
  build/approved-previews.csv your decisions. These always win over the script.
      id        s001
      decision  approve or reject
      track_id  which Apple recording to approve. Blank means the one in the report;
                the script then fills it in, so a later run can't swap it.
      url, link filled in by the script
      note      anything you like
  "reject" means this song never gets a clip. To use a different recording than the
  one in the report, approve it with that recording's track_id.

Only links are saved, never audio. Apple's release years are often wrong for old songs,
so they appear in the report for reference and are never copied into the game.
"""

import argparse
import csv
import datetime
import difflib
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEWS = os.path.join(ROOT, "previews.json")
REPORT = os.path.join(ROOT, "build", "preview-report.csv")
APPROVED = os.path.join(ROOT, "build", "approved-previews.csv")

SEARCH = "https://itunes.apple.com/search"
LOOKUP = "https://itunes.apple.com/lookup"
UA = "songdeck-match/1.0"
GAP = 4.0                      # seconds between calls. Apple allows about 20 a minute
BACKOFF = (120, 300, 600)      # waits after a 403 or 429, then stop
CLOSE = 10                     # accept only within this many seconds of our length
SAME = 4                       # lengths further apart than this are different recordings

REPORT_COLS = ["id", "status", "reason", "title", "artist", "year", "length",
               "apple_title", "apple_artist", "apple_album", "apple_year", "apple_length",
               "track_id", "url", "link", "other_track_ids"]
APPROVED_COLS = ["id", "decision", "track_id", "url", "link", "note"]


class Stop(Exception):
    """End the run cleanly. Everything so far is already saved."""


# ----------------------------------------------------------------- text
def fold(s):
    """Lower case, no accents, straight quotes, & and + spelled out."""
    s = str(s or "").translate(str.maketrans({"ø": "o", "Ø": "O", "ß": "ss", "æ": "ae", "Æ": "AE",
                                            "’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-"}))
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()
    s = re.sub(r"(?<=[a-z])\$|\$(?=[a-z])", "s", s)      # Ke$ha, A$AP
    return s.replace("&", " and ").replace("+", " and ")


def key(s):
    return re.sub(r"[^\w]|_", "", fold(s))


def words(s):
    return " ".join(re.sub(r"[^\w]|_", " ", fold(s).replace("'", "")).split())


FEAT = re.compile(r"\b(feat|ft|featuring)\b.*", re.I)
# Said about the same recording, so it doesn't matter
HARMLESS = re.compile(
    r"\b(feat|ft|featuring|with|from)\b.*"
    r"|\b(digital(ly)? )?remaster(ed)?\b"
    r"|\b(mono|stereo|single|album|original|radio|main|lp|45|\d{4})( (version|edit|mix|recording|master))?\b"
    r"|\b(explicit|clean|bonus track|soundtrack|version|edit)\b")
# Said about a different recording
ODD = {
    "karaoke or tribute": r"karaoke|tribute|originally performed|in the style of|made (famous|popular) by|sing ?along|backing track",
    "cover": r"covers?|covered",
    "instrumental": r"instrumentals?",
    "live": r"live|unplugged|in concert",
    "remix": r"remix(es|ed)?|(club|dance|extended|dub|house|party|\d+ inch|12) (mix|version|edit)|megamix|mashup|extended|rework(ed)?",
    "changed speed": r"(sped|speed) up|slowed|nightcore|reverb",
    "re-recording": r"re ?record(ed|ing|ings)?|new(ly)? record(ed|ing)|taylors version|re ?recorded version",
    "other version": r"acoustic|demo|a ?cappella|reprise|interlude|outtake|alternate|alternative|take \d+|sessions?|8 bit|lullaby|workout|orchestral|(spanish|french|german|italian) version",
}
ODD = {name: re.compile(r"\b(%s)\b" % rx) for name, rx in ODD.items()}
# In an album name these settle it. Others ("Live Through This") might just be the name
SURE_ALBUM = re.compile(r"\b(live (at|in|from|on|version|album|\d{4})|unplugged|in concert|karaoke|tribute|originally performed|"
                        r"in the style of|made (famous|popular) by|re ?record(ed|ings?)|lullaby|8 bit|workout)\b|\blive$")


def split_title(t):
    """The main title, and the extra parts: (...), [...] and anything after " - "."""
    t = str(t or "")
    extras = [a or b for a, b in re.findall(r"\(([^()]*)\)|\[([^\[\]]*)\]", t)]
    main = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", " ", t)
    main, *tail = re.split(r"\s+[-–—]\s+", main)
    return FEAT.sub("", main).strip(), extras + tail


def titles(t):
    """Every way to write this title: without its (subtitle), and with it."""
    main, extras = split_title(t)
    own = [e for e in extras if HARMLESS.sub("", words(e)).strip()]
    whole = FEAT.sub("", re.sub(r"[()\[\]]", " ", t)) if own else main
    return {k for k in (key(main), key(whole)) if k}


def odd_kinds(text):
    return {name for name, rx in ODD.items() if rx.search(text)}


def leftovers(ours, theirs):
    """What Apple's title says beyond ours, minus harmless words."""
    known = titles(ours) | {key(e) for e in split_title(ours)[1]}
    out = []
    for e in split_title(theirs)[1]:
        if key(e) not in known:
            out.append(words(e))
    return out


SEP = re.compile(r"\s*(?:,|/|;|\s&\s|\s\+\s|\sx\s|\s(?:and|with|feat\.?|ft\.?|featuring|vs\.?)\s)\s*", re.I)


def credits(a):
    """(whole name, first name, every prefix, every single name), without a leading The."""
    a = re.sub(r"\([^()]*\)", " ", str(a or "")).strip()
    strip = lambda s: re.sub(r"^the(?=.)", "", key(s)) if re.match(r"the\s", s.strip(), re.I) else key(s)
    prefixes = {strip(a[:m.start()]) for m in SEP.finditer(a)} | {strip(a)}
    names = {strip(p) for p in SEP.split(a)}
    first = strip(SEP.split(a)[0])
    return first, {p for p in prefixes if p}, {n for n in names if n}


def artist_match(ours, theirs):
    """"yes", "maybe" (only a guest on one of them matches) or ""."""
    f1, p1, n1 = credits(ours)
    f2, p2, n2 = credits(theirs)
    if not f1 or not f2:
        return ""
    if p1 & p2 or f1 in n2:
        return "yes"
    return "maybe" if n1 & n2 else ""


def secs(length):
    m = re.match(r"^(?:(\d+):)?(\d+):(\d\d)$", str(length or ""))
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) if m else None


def mmss(s):
    return "" if s is None else "%d:%02d" % divmod(round(s), 60)


# ----------------------------------------------------------------- matching
def apple_url(u):
    try:
        p = urllib.parse.urlsplit(str(u or ""))
        return p.scheme == "https" and (p.hostname or "").endswith(".apple.com")
    except ValueError:
        return False


def judge(song, r):
    """One Apple result against our song: None, or {r, diff, doubts}."""
    if not (apple_url(r.get("previewUrl")) and apple_url(r.get("trackViewUrl")) and r.get("trackId")):
        return None
    who = artist_match(song["artist"], r.get("artistName"))
    if not who or not titles(song["title"]) & titles(r.get("trackName")):
        return None

    # A word in our own main title ("Live and Let Die") says nothing about the version
    ours = odd_kinds(" ".join(words(e) for e in split_title(song["title"])[1] + split_title(song["artist"])[1]))
    extra = leftovers(song["title"], r["trackName"])
    theirs = odd_kinds(" ".join(extra))
    if theirs - ours:
        return None
    main = words(split_title(song["title"])[0])
    album = re.sub(r"\b%s\b" % re.escape(main), " ", words(r.get("collectionName"))).strip()
    album_kinds = odd_kinds(album) - ours
    if album_kinds and SURE_ALBUM.search(album):
        return None

    doubts = []
    if who == "maybe":
        doubts.append("only a guest artist matches")
    if album_kinds:
        doubts.append("album name hints at a different version (%s)" % ", ".join(sorted(album_kinds)))
    # If ours is a named version ("Felix Jaehn Remix"), Apple has to name the same one
    named = [words(e) for e in split_title(song["title"])[1] + split_title(song["artist"])[1] if odd_kinds(words(e))]
    said = words(r["trackName"]) + " " + words(r.get("collectionName"))
    if any(n not in said for n in named):
        doubts.append('ours is the "%s", Apple\'s doesn\'t say so' % "; ".join(named))
    unknown = [e for e in extra if not odd_kinds(e) and re.sub(r"\W", "", HARMLESS.sub("", e))]
    if unknown:
        doubts.append('Apple\'s title adds "%s"' % "; ".join(unknown))
    want, ms = secs(song["length"]), r.get("trackTimeMillis")
    diff = abs(ms / 1000 - want) if ms and want is not None else None
    if diff is None:
        doubts.append("no length to compare")
    elif diff > CLOSE:
        doubts.append("length differs by %ds" % round(diff))
    return {"r": r, "diff": diff, "doubts": doubts}


def match(song, results):
    """(status, reason, chosen Apple result or None, other track ids)"""
    found = [c for c in (judge(song, r) for r in results) if c]
    if not found:
        near = [(difflib.SequenceMatcher(None, key(split_title(song["title"])[0]), key(split_title(r.get("trackName"))[0])).ratio(), i)
                for i, r in enumerate(results) if artist_match(song["artist"], r.get("artistName"))]
        reason = "no results from Apple" if not results else "no result fits our artist and title"
        if near:
            r = results[max(near, key=lambda n: (n[0], -n[1]))[1]]
            reason += '; closest: "%s" on %s, %s (track_id %s)' % (
                r.get("trackName"), r.get("collectionName"), mmss((r.get("trackTimeMillis") or 0) / 1000), r.get("trackId"))
        return "none", reason, None, []

    def rank(c):
        return (len(c["doubts"]), 9999 if c["diff"] is None else round(c["diff"]),
                c["r"].get("trackExplicitness") == "cleaned")
    found.sort(key=rank)
    best = found[0]
    others = [c["r"]["trackId"] for c in found[1:]]
    if best["doubts"]:
        return "review", "; ".join(best["doubts"]), best["r"], others
    # The same recording is on many albums, a second or two apart. A wider spread is another recording
    lengths = [c["r"]["trackTimeMillis"] / 1000 for c in found if not c["doubts"]]
    if max(lengths) - min(lengths) > SAME:
        return "review", "several recordings are close to our length (%s to %s)" % (mmss(min(lengths)), mmss(max(lengths))), best["r"], others
    return "accept", "artist, title and length match (%ds apart)" % round(best["diff"]), best["r"], others


def search_term(song):
    artist = re.sub(r"\([^()]*\)", " ", song["artist"]).strip()
    # Usually the first name finds more than the whole credit. But "Earth, Wind & Fire" is one
    # band, and "Simon" or "Big" alone is too vague, so those keep the other half
    who = SEP.split(artist)[0]
    band = re.match(r"^[^,&/]+, [^,&/]+ (&|and) [^,&/]+$|^(the )?[^\s,&/]+ (&|and) [^,&/]+", artist, re.I)
    if band:
        who = re.split(r"\s(?:feat\.?|ft\.?|with)\s", band.group(0), flags=re.I)[0]
    elif key(artist) == "acdc":
        who = artist
    return " ".join((who + " " + split_title(song["title"])[0]).split())


# ----------------------------------------------------------------- Apple
class Apple:
    def __init__(self):
        self.last = None

    def get(self, base, params):
        """Results list. Raises OSError/ValueError for network trouble, Stop if Apple says no."""
        url = base + "?" + urllib.parse.urlencode(params)
        for wait in BACKOFF + (None,):
            if self.last is not None:
                time.sleep(max(0, GAP - (time.monotonic() - self.last)))
            self.last = time.monotonic()
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=20) as res:
                    return json.loads(res.read().decode("utf-8"))["results"]
            except urllib.error.HTTPError as e:
                if e.code not in (403, 429):
                    raise
                if wait is None:
                    raise Stop("Apple is still refusing (%d). Wait a few hours, then run this again to carry on." % e.code)
                print("  Apple said slow down (%d). Waiting %d minutes." % (e.code, wait // 60), flush=True)
                time.sleep(wait)

    def search(self, song):
        return self.get(SEARCH, {"term": search_term(song), "media": "music", "entity": "song", "country": "US", "limit": 15})

    def lookup(self, track_id):
        return next((r for r in self.get(LOOKUP, {"id": track_id, "country": "US"}) if str(r.get("trackId")) == str(track_id)), None)


# ----------------------------------------------------------------- files
def write_file(path, write):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8-sig" if path.endswith(".csv") else "utf-8", newline="") as f:
        write(f)
    for attempt in range(5):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:          # open in Excel, or a virus scanner is looking at it
            time.sleep(1)
    os.remove(tmp)
    raise Stop("Can't save %s. Close it if it's open in Excel, then run this again." % os.path.relpath(path, ROOT))


def write_csv(path, cols, rows):
    def write(f):
        w = csv.DictWriter(f, cols, extrasaction="ignore", restval="")
        w.writeheader()
        w.writerows(rows)
    write_file(path, write)


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        return [{k: (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(f)]


def load_library():
    lib = {}
    for name in ("songs.json", "extras.json"):
        with open(os.path.join(ROOT, name), encoding="utf-8") as f:
            lib.update(json.load(f)["songs"])
    return lib


def load_approved(lib):
    out = {}
    for row in read_csv(APPROVED):
        i = row.get("id", "")
        if not any(row.values()):
            continue
        row["decision"] = row.get("decision", "").lower()
        if i not in lib:
            raise Stop("approved-previews.csv lists %r, which isn't a song." % i)
        if i in out:
            raise Stop("approved-previews.csv lists %s twice." % i)
        if row["decision"] not in ("approve", "reject"):
            raise Stop("approved-previews.csv: the decision for %s must be approve or reject, not %r." % (i, row["decision"]))
        if row.get("track_id") and not row["track_id"].isdigit():
            raise Stop("approved-previews.csv: the track_id for %s must be a plain number, not %r." % (i, row["track_id"]))
        out[i] = row
    return out


def settle_approved(approved, report, apple):
    """Pin each approval to one recording, so it holds even if the report changes."""
    changed = False
    for i, a in approved.items():
        if a["decision"] != "approve" or (a.get("track_id") and apple_url(a.get("url")) and apple_url(a.get("link"))):
            continue
        rep = report.get(i, {})
        if not a.get("track_id") and not rep.get("track_id"):
            print("warning: %s is approved, but the report has no recording for it yet. Add a track_id." % i)
            continue
        if not a.get("track_id") or a["track_id"] == rep.get("track_id"):
            a.update(track_id=rep["track_id"], url=rep["url"], link=rep["link"])
        else:
            try:
                r = apple.lookup(a["track_id"])
            except (OSError, ValueError, KeyError) as e:
                print("warning: couldn't look up track_id %s for %s (%s). Run this again." % (a["track_id"], i, e))
                continue
            if not r or not apple_url(r.get("previewUrl")) or not apple_url(r.get("trackViewUrl")):
                print("warning: Apple has no preview for track_id %s (%s)." % (a["track_id"], i))
                continue
            a.update(url=r["previewUrl"], link=r["trackViewUrl"])
        changed = True
    if changed:
        write_csv(APPROVED, APPROVED_COLS, approved.values())


def save_previews(lib, report, approved):
    songs = {}
    for i in lib:
        a = approved.get(i)
        src = (a if a["decision"] == "approve" else None) if a else report.get(i)
        if not src or (not a and src.get("status") != "accept"):
            continue
        if src.get("track_id") and apple_url(src.get("url")) and apple_url(src.get("link")):
            songs[i] = {"id": int(src["track_id"]), "url": src["url"], "link": src["link"]}
    data = {"meta": {"built": datetime.date.today().isoformat(), "count": len(songs), "source": "iTunes Search API (US)"}, "songs": songs}
    write_file(PREVIEWS, lambda f: f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n"))
    return len(songs)


def save_report(lib, report):
    write_csv(REPORT, REPORT_COLS, [dict(report[i], id=i, **{k: lib[i][k] for k in ("title", "artist", "year", "length")})
                                    for i in lib if i in report])


def report_row(song, results):
    status, reason, r, others = match(song, results)
    row = {"status": status, "reason": reason, "other_track_ids": " ".join(map(str, others))}
    if r:
        row.update(apple_title=r.get("trackName"), apple_artist=r.get("artistName"), apple_album=r.get("collectionName"),
                   apple_year=str(r.get("releaseDate") or "")[:4],
                   apple_length=mmss(r["trackTimeMillis"] / 1000) if r.get("trackTimeMillis") else "",
                   track_id=str(r["trackId"]), url=r["previewUrl"], link=r["trackViewUrl"])
    return row


# ----------------------------------------------------------------- run
def run(args):
    lib = load_library()
    approved = load_approved(lib)
    report = {r["id"]: r for r in read_csv(REPORT) if r.get("id") in lib and r.get("status") in ("accept", "review", "none")}
    apple = Apple()

    if args.ids:
        todo = [i.strip() for i in args.ids.split(",") if i.strip()]
        bad = [i for i in todo if i not in lib]
        if bad:
            raise Stop("Not in the library: " + ", ".join(bad))
    else:
        todo = [] if args.rebuild else [i for i in lib if i not in report]
    if args.limit is not None:
        todo = todo[:args.limit]

    settle_approved(approved, report, apple)
    try:
        if todo:
            print("%d of %d songs done. Looking up %d now, about %d minutes." % (len(report), len(lib), len(todo), max(1, round(len(todo) * 4.5 / 60))))
        failed = 0
        for n, i in enumerate(todo, 1):
            song = lib[i]
            try:
                results = apple.search(song)
            except (OSError, ValueError, KeyError) as e:
                failed += 1
                print("[%d/%d] %s  network trouble, will retry next run: %s" % (n, len(todo), i, e), flush=True)
                if failed >= 5:
                    raise Stop("Five failures in a row. Check the connection, then run this again to carry on.")
                continue
            failed = 0
            report[i] = report_row(song, results)
            save_report(lib, report)
            save_previews(lib, report, approved)
            print("[%d/%d] %s  %-6s  %s / %s  (%s)" % (n, len(todo), i, report[i]["status"], song["title"], song["artist"], report[i]["reason"]), flush=True)
        if todo:
            settle_approved(approved, report, apple)     # an approval may have been waiting for its report row
    finally:
        count = save_previews(lib, report, approved)
        tally = {s: sum(r["status"] == s for r in report.values()) for s in ("accept", "review", "none")}
        print("\n%d of %d songs looked up: %d accept, %d review, %d none. %d of your decisions applied." % (len(report), len(lib), tally["accept"], tally["review"], tally["none"], len(approved)))
        print("previews.json has %d songs. Details are in build/preview-report.csv." % count)


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")     # Windows consoles choke on accents
    ap = argparse.ArgumentParser(description="Match every song to Apple's 30-second preview.")
    ap.add_argument("--limit", type=int, help="look up at most this many songs, then stop")
    ap.add_argument("--ids", help="redo these songs, for example s001,x0001")
    ap.add_argument("--rebuild", action="store_true", help="look nothing new up, just apply approved-previews.csv")
    try:
        run(ap.parse_args())
    except Stop as e:
        print("\nStopped: %s" % e)
        sys.exit(2)
    except KeyboardInterrupt:
        print("\nStopped. Run it again to carry on.")
        sys.exit(130)


if __name__ == "__main__":
    main()
