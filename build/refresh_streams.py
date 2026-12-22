#!/usr/bin/env python3
"""
Refresh all-time Spotify stream counts in songs.json, and in extras.json (Buckhouse)
beside it, from kworb.net.

kworb.net publishes Spotify's own cumulative play counts as plain HTML, updated
once a day (Spotify itself only refreshes them daily). This script pulls today's
numbers and writes them back into songs.json:

    streams       cumulative all-time plays  (int)
    daily         plays in the last day      (int)
    tier          1B+ / 500M-1B / 100-500M / <100M   (derived)
    streamsAsOf   date of this refresh
  meta.streamsAsOf / meta.streamsRefreshed

The printed cards don't change - they show only the tier. This keeps Higher or
Lower and the number on the answer screen current. A song with no clear match
keeps its last known number and date.

Usage
-----
    python build/refresh_streams.py songs.json               # full (all artists)
    python build/refresh_streams.py songs.json --fast        # global top-2500 only
    python build/refresh_streams.py songs.json \
        --spotify-id XXX --spotify-secret YYY                 # faster artist-id lookup

Artist -> Spotify-id resolution is cached in build/artist_ids.json, so only the
first full run is slow (~12-15 min). Later runs are ~5 min, or seconds with --fast.

Be polite to kworb: one request/second, real User-Agent, pages cached per run.
"""

import argparse
import base64
import datetime
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

UA = "songdeck-refresh/0.1 (personal music-trivia project)"
KWORB_GLOBAL = "https://kworb.net/spotify/songs.html"
KWORB_ARTISTS = "https://kworb.net/spotify/artists.html"
KWORB_ARTIST = "https://kworb.net/spotify/artist/{id}_songs.html"
CACHE_PATH = os.path.join(os.path.dirname(__file__), "artist_ids.json")


# ----------------------------------------------------------------- helpers
def norm(s):
    s = unicodedata.normalize("NFKD", str(s) if s else "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\(.*?\)|\[.*?\]", "", s)
    s = re.sub(r"(?<=\S)\s+(feat|ft|with)\b.*", "", s)   # but keep "With You"
    s = re.sub(r"-\s*(remaster|remastered|mono|stereo|single version|radio edit).*", "", s)
    s = re.sub(r"[^a-z0-9 ]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def toks(s):
    return set(norm(s).split())


# Words that mark a different recording from the one on the card.
VARIANT = re.compile(
    r"\b(live|demo|remix|instrumental|acoustic|unplugged|karaoke|re-?record\w*|medley|sessions?|take \d+|"
    r"rockshow|extended|sped up|slowed|a cap+ella|blend|taylor'?s version|spotify sing\w*|club mix|dance mix)\b|12\"", re.I)


# Songs whose hit version is listed under another title.
LISTED_AS = {
    "x0436": "Jenny from the Block (Remix)",   # the hit is "Track Masters Remix"
    "x0085": "Wipe Out (Extended)",            # "Hit Version / Extended Ending"
}


def variants(raw):
    """The variant words in a title's brackets or after its " - "."""
    raw = raw.replace("\u2019", "'")
    extra = " ".join(re.findall(r"\(.*?\)|\[.*?\]", raw)) + " " + " ".join(raw.split(" - ")[1:])
    return {m.group(0).lower() for m in VARIANT.finditer(extra)}


def squash(s):
    """norm() that also ignores spaces, and treats Fallin' and Falling alike."""
    s = re.sub(r"[-/]", " ", str(s))
    return re.sub(r"ing\b", "in", norm(s)).replace(" ", "")


def title_keys(raw):
    raw = raw.lstrip("* ")
    head = raw.split(" - ")[0]
    opened = re.sub(r"[()\[\]]", " ", head)   # "Whoomp! (There It Is)" = "Whoomp! There It Is"
    return {k for k in (squash(raw), squash(head), squash(opened)) if k}


def primary(artist):
    """The first act named: "Luis Fonsi, Daddy Yankee" -> "Luis Fonsi"."""
    return re.split(r",|/|&", artist)[0].strip()


def best_match(rows, title, artist=""):
    """The main recording of a song: rows is [(title, total, daily)].

    Skips live takes, remixes and so on (unless the card is one), then takes the
    most played, since the same recording can be listed more than once.
    """
    want, kind = title_keys(title), variants(title) | variants(artist)   # "OMI (Felix Jaehn Remix)"
    good = [r for r in rows if want & title_keys(r[0]) and variants(r[0]) == kind]
    return max(good, key=lambda r: r[1])[1:] if good else None


def fetch(url, tries=3, timeout=30):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            return urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace")
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))
    return ""


def parse_kworb_table(page, with_artist):
    """Yield (artist_or_None, title, total, daily) from a kworb songs table."""
    for row in re.findall(r"<tr>(.*?)</tr>", page, re.S):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if with_artist:
            if len(cells) < 3 or " - " not in cells[0]:
                continue
            artist, title = cells[0].split(" - ", 1)
            total, daily = cells[1], cells[2]
        else:
            if len(cells) != 3:
                continue
            artist, title, (total, daily) = None, cells[0], (cells[1], cells[2])
        t = re.sub(r"[^0-9]", "", total)
        d = re.sub(r"[^0-9]", "", daily)
        if not t.isdigit():
            continue
        yield (norm(artist) if artist else None, title.strip(),
               int(t), int(d) if d.isdigit() else None)


def tier_of(streams):
    if streams >= 1_000_000_000:
        return "1B+"
    if streams >= 500_000_000:
        return "500M-1B"
    if streams >= 100_000_000:
        return "100-500M"
    return "<100M"


# ------------------------------------------------ artist -> spotify id
def ids_from_kworb():
    """{artist name: id} for the 3,000 most streamed artists (one page)."""
    out = {}
    for aid, name in re.findall(r'artist/(\w+)_songs\.html"[^>]*>([^<]*)<', fetch(KWORB_ARTISTS)):
        name = norm(html.unescape(name))
        out.setdefault(name, aid)
        out.setdefault("the " + name, aid)   # "Black Eyed Peas"
    return out


def spotify_token(cid, secret):
    data = urllib.parse.urlencode({"grant_type": "client_credentials"}).encode()
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token", data=data,
        headers={"Authorization": "Basic " + base64.b64encode(f"{cid}:{secret}".encode()).decode()})
    return json.loads(urllib.request.urlopen(req, timeout=20).read())["access_token"]


def id_via_spotify(name, token):
    q = urllib.parse.urlencode({"q": name, "type": "artist", "limit": 5})
    req = urllib.request.Request("https://api.spotify.com/v1/search?" + q,
                                 headers={"Authorization": "Bearer " + token})
    items = json.loads(urllib.request.urlopen(req, timeout=20).read())["artists"]["items"]
    for it in items:
        if norm(it["name"]) == norm(name):
            return it["id"]
    return items[0]["id"] if items else None


def id_via_musicbrainz(name):
    base = "https://musicbrainz.org/ws/2/"
    j = json.loads(fetch(base + "artist/?" + urllib.parse.urlencode(
        {"query": name, "fmt": "json", "limit": 1})))
    if not j.get("artists"):
        return None
    aid = j["artists"][0]["id"]
    time.sleep(1.1)
    rel = json.loads(fetch(base + f"artist/{aid}?inc=url-rels&fmt=json"))
    for r in rel.get("relations", []):
        u = r.get("url", {}).get("resource", "")
        if "open.spotify.com/artist/" in u:
            return u.split("/artist/")[-1].split("?")[0]
    return None


def load_cache():
    try:
        return json.load(open(CACHE_PATH, encoding="utf-8"))
    except Exception:
        return {}


def save_cache(cache):
    json.dump(cache, open(CACHE_PATH, "w", encoding="utf-8"), indent=1, ensure_ascii=False, sort_keys=True)


# ----------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("songs_json")
    ap.add_argument("--fast", action="store_true",
                    help="global top-2500 page only; skip per-artist pages")
    ap.add_argument("--spotify-id", default=os.environ.get("SPOTIFY_CLIENT_ID"))
    ap.add_argument("--spotify-secret", default=os.environ.get("SPOTIFY_CLIENT_SECRET"))
    ap.add_argument("--sleep", type=float, default=1.1, help="seconds between requests")
    args = ap.parse_args()

    data = json.load(open(args.songs_json, encoding="utf-8"))
    cards = data.get("songs", {})
    songs = dict(cards)
    # Buckhouse songs live next door in extras.json and get the same numbers
    extras_path = os.path.join(os.path.dirname(os.path.abspath(args.songs_json)), "extras.json")
    extras = None
    if os.path.exists(extras_path):
        extras = json.load(open(extras_path, encoding="utf-8"))
        songs.update(extras["songs"])
    if not cards:
        sys.exit("no songs in " + args.songs_json)
    today = datetime.date.today().isoformat()

    # 1) global page
    print("fetching kworb global top-2500 ...")
    by_name, by_title = {}, {}
    for a, ti, total, daily in parse_kworb_table(fetch(KWORB_GLOBAL), with_artist=True):
        by_name.setdefault(a, []).append((ti, total, daily))
        by_title.setdefault(norm(ti), {}).setdefault(a, []).append((ti, total, daily))
    if sum(map(len, by_name.values())) < 1000:
        sys.exit("kworb's global page came back short; nothing changed.")

    held = []

    def apply(sid, total, daily):
        # All-time counts only go up, so a clear drop means the wrong recording matched.
        s = songs[sid]
        old = s.get("streams")
        if isinstance(old, int) and total < old * 0.9:
            held.append(f'{sid} {s["title"]}: kept {old:,}, source said {total:,}')
            return False
        if isinstance(old, int) and total > old * 1.25:
            print(f'  big change: {sid} {s["title"]}: {old:,} -> {total:,}')
        s["streams"] = total
        s["daily"] = daily
        s["tier"] = tier_of(total)
        s["streamsAsOf"] = today
        return True

    matched, pending = 0, []
    for sid, s in songs.items():
        artist, title = s.get("artist", ""), LISTED_AS.get(sid, s.get("title", ""))
        hit = best_match(by_name.get(norm(artist)) or by_name.get(norm(primary(artist))) or [], title, artist)
        if not hit:
            # spelled differently ("All American Rejects"): fine if only one act has this title
            acts = by_title.get(norm(title), {})
            if len(acts) == 1:
                (name, rows), = acts.items()
                if toks(artist) & toks(name):
                    hit = best_match(rows, title, artist)
        if hit and apply(sid, *hit):
            matched += 1
        else:
            pending.append(sid)
    print(f"  matched {matched}/{len(songs)} from global page")

    # 2) per-artist pages
    if pending and not args.fast:
        cache = load_cache()
        try:
            known = ids_from_kworb()
        except Exception as e:
            print(f"  ! kworb artist list failed: {e}")
            known = {}
        token = None
        if args.spotify_id and args.spotify_secret:
            try:
                token = spotify_token(args.spotify_id, args.spotify_secret)
                print("  using Spotify API for artist-id lookup")
            except Exception as e:
                print(f"  Spotify auth failed ({e}); falling back to MusicBrainz")

        by_artist = {}
        for sid in pending:
            by_artist.setdefault(songs[sid].get("artist", ""), []).append(sid)

        print(f"resolving {len(by_artist)} artists + fetching kworb pages ...")
        for i, (artist, sids) in enumerate(sorted(by_artist.items()), 1):
            listed = known.get(norm(artist)) or known.get(norm(primary(artist)))
            aid = cache.get(artist, "MISS")
            if not aid and listed:
                aid = cache[artist] = listed
                save_cache(cache)
            if aid == "MISS":
                try:
                    aid = listed or (id_via_spotify(artist, token) if token
                                     else id_via_musicbrainz(artist))
                except Exception as e:
                    print(f"  ! id lookup failed for {artist}: {e}")
                    time.sleep(args.sleep)
                    continue  # not cached, so next week tries again
                cache[artist] = aid
                save_cache(cache)
                time.sleep(args.sleep)
            if not aid:
                continue
            # kworb's own id for the name first, then ours; pool both, as an act can have two pages
            rows = []
            for try_id in dict.fromkeys(x for x in (listed, aid) if x):
                try:
                    page = fetch(KWORB_ARTIST.format(id=try_id))
                    rows += [r[1:] for r in parse_kworb_table(page, with_artist=False)]
                except Exception as e:
                    print(f"  ! kworb page failed for {artist} ({try_id}): {e}")
                time.sleep(args.sleep)
            for sid in sids:
                hit = best_match(rows, LISTED_AS.get(sid, songs[sid]["title"]), artist)
                if hit and apply(sid, *hit):
                    matched += 1
            if i % 25 == 0:
                print(f"  {i}/{len(by_artist)} artists")
            time.sleep(args.sleep)

    # 3) write back, unless so little matched that the source must have changed
    fresh = sum(1 for s in cards.values() if s.get("streamsAsOf") == today)
    if not args.fast and fresh < 0.85 * len(cards):
        sys.exit(f"only {fresh}/{len(cards)} cards matched; songs.json left as it was.")
    old = [sid for sid, s in songs.items() if s.get("streamsAsOf") != today]
    data.setdefault("meta", {})["streamsAsOf"] = today
    data["meta"]["streamsRefreshed"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    json.dump(data, open(args.songs_json, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    if extras:
        with open(extras_path, "w", encoding="utf-8") as f:
            json.dump(extras, f, indent=1, ensure_ascii=False)
            f.write("\n")

    print(f"\ndone: {matched}/{len(songs)} songs refreshed.")
    if held:
        print("held back (looked like the wrong recording):\n  " + "\n  ".join(held))
    if old and not args.fast:
        print(f"{len(old)} kept their last known number:")
        for sid in old:
            s = songs[sid]
            print(f'  {sid} {s["artist"]} - {s["title"]} ({s.get("streamsAsOf") or "no number"})')


if __name__ == "__main__":
    main()
