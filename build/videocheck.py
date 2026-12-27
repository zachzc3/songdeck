#!/usr/bin/env python3
"""
Shared check: will this YouTube video play inside another site (the Song Deck page)?

check_video(video_id) returns (status, detail):
    "ok"         YouTube's player said it plays
    "allowed"    public, embedding allowed and YouTube reported no block, but it wouldn't
                 let the checker press play (its bot check). The usual answer for a good video.
    "removed"    deleted, private or the id is wrong
    "embed_off"  the owner turned off playing on other sites
    "age"        age-restricted (YouTube won't play these embedded)
    "region"     blocked in the country we check from (US by default)
    "premium"    only for YouTube Music Premium members
    "unplayable" won't play, and YouTube didn't say why
    "unverified" public and embedding allowed (oEmbed), but no usable answer about blocks
    "unknown"    YouTube didn't give a clear answer (busy, network)

Two looks, both read-only:
  1. oEmbed (https://www.youtube.com/oembed): 404 = removed/private, 401/403 = embedding off.
  2. The web player's playability answer. YouTube names a block ("blocked due to the claimed
     content by...", "This video is not available", Music Premium only) before its bot check,
     and often lists the countries a video is open in. The embedded player isn't used: it gives a
     server the same "This video is unavailable" for every video, good or bad.

An age limit can hide behind the bot check, so "allowed" doesn't rule one out.

self_test() runs known-blocked and known-good videos through the same check. If it fails,
YouTube has changed its answers and no result from that run can be trusted.

It uses only the Python standard library. Run it on GitHub (YouTube is reachable
there), not from a network that blocks youtube.com.
"""

import concurrent.futures as cf
import json
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request

YT_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
WEB_CLIENT = {"clientName": "WEB", "clientVersion": "2.20251201.00.00", "hl": "en"}
WEB_CLIENT_ID = "1"

PLAYABLE = {"ok", "allowed"}
BLOCKED = {"removed", "embed_off", "age", "region", "premium", "unplayable"}

# For self_test(). The blocked ones are the videos 13 cards used until Dec 27, 2026.
KNOWN_BLOCKED = ["_CI-0E_jses", "NnIIvWnpaBU", "kvazBqAlx58", "E68N5E1d0_M", "EqWwy6BCxxU",
                 "V_FAqr6rP4w", "YO7M0Hx_1D8", "ihb56QpQ4ZM", "EKpHL483Bzw", "1tLYYSofs3U",
                 "XuY8Ck7-7z8", "5LFB3qdmZBM", "B3EN7Ewwwvs"]
KNOWN_GOOD = ["C14m0mX717E", "YBdyc1WDlBQ", "7wtfhZwyrcc", "eGkGNCUQtWY", "h-XI7n59EdA"]

REASONS = {
    "ok": "plays on the page",
    "allowed": "public, and YouTube reports no block (playback itself not tested)",
    "removed": "removed, private or wrong id",
    "embed_off": "owner turned off playing on other sites",
    "age": "age-restricted",
    "region": "blocked in this country",
    "premium": "only for YouTube Music Premium members",
    "unplayable": "won't play on the page (YouTube gave no clearer reason)",
    "unverified": "public and embedding allowed; age and region not confirmed",
    "unknown": "YouTube gave no clear answer (try again later)",
}


def _oembed(video_id):
    url = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(
        "https://www.youtube.com/watch?v=" + video_id, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


def _player(video_id, country):
    body = {
        "context": {"client": dict(WEB_CLIENT, gl=country)},
        "videoId": video_id,
        "contentCheckOk": False,
        "racyCheckOk": False,
    }
    req = urllib.request.Request(
        "https://www.youtube.com/youtubei/v1/player?prettyPrint=false",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "User-Agent": UA,
                 "X-YouTube-Client-Name": WEB_CLIENT_ID,
                 "X-YouTube-Client-Version": WEB_CLIENT["clientVersion"],
                 "Origin": "https://www.youtube.com"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None


def _text(obj):
    """All the human-readable strings in a playability answer, lower-cased."""
    out = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("simpleText", "text", "content", "reason") and isinstance(v, str):
                    out.append(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, str):
            pass
    walk(obj)
    return " ".join(out).lower()


def classify(oembed_status, player, country="US"):
    """Turn the two answers into (status, detail). Kept separate so it can be tested offline."""
    if oembed_status in (400, 404):
        return "removed", f"oEmbed {oembed_status}"
    if oembed_status in (401, 403):
        return "embed_off", f"oEmbed {oembed_status}"
    if not player:
        if oembed_status == 200:
            return "unverified", "player check failed"
        return "unknown", f"oEmbed {oembed_status}, player check failed"
    ps = player.get("playabilityStatus") or {}
    status = (ps.get("status") or "").upper()
    words = _text(ps).replace("\u2019", "'")
    why = re.search(r"it was blocked due to[^.]*|this video is not available", words)
    detail = (why.group(0) if why else ps.get("reason") or words[:120] or status).strip()
    public = oembed_status == 200
    mf = (player.get("microformat") or {}).get("playerMicroformatRenderer") or {}
    countries = mf.get("availableCountries")
    listed = isinstance(countries, list) and bool(countries)
    if "music premium" in words:
        return "premium", detail
    if listed and country not in countries:
        return "region", f"not in {country}" + (f" ({why.group(0)})" if why else "")
    if status == "OK":
        if ps.get("playableInEmbed") is False:
            return "embed_off", "playableInEmbed false"
        return "ok", ""
    if re.search(r"\b(age|inappropriate|mature)\b", words):   # whole words: "page" isn't an age limit
        return "age", detail
    if "not a bot" in words or "page needs to be reloaded" in words:
        # YouTube names a block before its bot check (self_test() makes sure that's still so),
        # so getting this far means it reported none
        return ("allowed", "") if public else ("unknown", "YouTube's bot check")
    if "private" in words or "removed" in words or "terminated" in words or "no longer available" in words \
            or "does not exist" in words:
        return "removed", detail
    if why or "country" in words or "region" in words:
        return "region", detail
    if "other websites" in words or "embed" in words or "watch on youtube" in words:
        return "embed_off", detail
    if status in ("CONTENT_CHECK_REQUIRED", "AGE_CHECK_REQUIRED"):
        return "age", detail
    if status == "UNPLAYABLE":
        return "unplayable", detail
    if public:
        return "unverified", detail or "no status"
    if status == "ERROR":
        return "removed", detail
    return "unknown", detail or "no status"


def check_video(video_id, country="US", tries=3):
    if not YT_RE.match(video_id or ""):
        return "removed", "not a valid video id"
    result = ("unknown", "")
    blocked_before = False
    for attempt in range(tries):
        oe = _oembed(video_id)
        pl = None if oe in (400, 401, 403, 404) else _player(video_id, country)
        result = classify(oe, pl, country)
        if result[0] in BLOCKED and not blocked_before:   # look twice before calling a video blocked
            blocked_before = True
            time.sleep(1 + random.random())
            continue
        if result[0] not in ("unknown", "unverified"):
            return result
        if attempt < tries - 1:
            time.sleep(2 + attempt * 4 + random.random() * 2)   # back off and look again
    return result


def self_test(country="US", check=check_video):
    """Returns (trusted, message). A few known videos can change over the years, so not all must match."""
    if country != "US":
        return True, "self-test skipped: the known videos are for the US"
    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        got = [r[0] for r in ex.map(lambda v: check(v, country), KNOWN_BLOCKED + KNOWN_GOOD)]
    caught = sum(s in BLOCKED for s in got[:len(KNOWN_BLOCKED)])
    clear = sum(s in PLAYABLE for s in got[len(KNOWN_BLOCKED):])
    return (caught >= 0.7 * len(KNOWN_BLOCKED) and clear >= 0.6 * len(KNOWN_GOOD),
            f"caught {caught} of {len(KNOWN_BLOCKED)} known-blocked videos, "
            f"cleared {clear} of {len(KNOWN_GOOD)} known-good ones")
