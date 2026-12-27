#!/usr/bin/env python3
"""Offline test of classify() and self_test(), using answers YouTube gave on Dec 27, 2026."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from videocheck import classify, self_test, KNOWN_BLOCKED  # noqa: E402


def answer(status, reason, more="", countries=None):
    p = {"playabilityStatus": {"status": status, "reason": reason, "errorScreen": {"description": {"content": more}}}}
    if countries is not None:
        p["microformat"] = {"playerMicroformatRenderer": {"availableCountries": countries}}
    return p


RELOAD = "The page needs to be reloaded."
CASES = [
    ("label claim", "region", 200, answer("UNPLAYABLE", "Video unavailable", "It was blocked due to the claimed content by WMG.")),
    ("US not listed", "region", 200, answer("UNPLAYABLE", "Video unavailable", "This video is not available", ["CA", "GB"])),
    ("no country list", "region", 200, answer("UNPLAYABLE", "Video unavailable", "This video is not available")),
    ("premium only", "premium", 200, answer("UNPLAYABLE", "This video is only available to Music Premium members", "", ["US"])),
    ("good, bot check", "allowed", 200, answer("UNPLAYABLE", RELOAD, "", ["US", "CA"])),
    ("good, sign-in bot check", "allowed", 200, answer("LOGIN_REQUIRED", "Sign in to confirm you\u2019re not a bot", "", ["US"])),
    ("bot check, blocked in US", "region", 200, answer("UNPLAYABLE", RELOAD, "", ["CA"])),
    ("bot check, no list", "allowed", 200, answer("UNPLAYABLE", RELOAD)),
    ("plays", "ok", 200, answer("OK", "", "", ["US"])),
    ("age limit", "age", 200, answer("LOGIN_REQUIRED", "Sign in to confirm your age", "", ["US"])),
    ("generic error", "unverified", 200, answer("ERROR", "This video is unavailable")),
    ("no answer", "unverified", 200, None),
    ("deleted", "removed", 404, None),
    ("embedding off", "embed_off", 401, None),
]

bad = 0
for name, want, oembed, player in CASES:
    got = classify(oembed, player)[0]
    if got != want:
        bad += 1
        print(f"FAIL {name}: expected {want}, got {got}")
SELF = [("a working checker", True, lambda v, c: ("region" if v in KNOWN_BLOCKED else "allowed", "")),
        ("one that clears everything", False, lambda v, c: ("allowed", "")),
        ("one that can't tell", False, lambda v, c: ("unverified", "")),
        ("one that blocks everything", False, lambda v, c: ("region", ""))]
for name, want, check in SELF:
    if self_test(check=check)[0] is not want:
        bad += 1
        print(f"FAIL self-test with {name}")
print(f"{len(CASES) + len(SELF) - bad} of {len(CASES) + len(SELF)} checker tests passed")
sys.exit(1 if bad else 0)
