"""Mask colon and hyphen separated MAC hardware addresses."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "MAC_ADDR"
PRIORITY = 38

_MAC_RE = re.compile(
    r"(?<![0-9A-Fa-f:-])"
    r"(?:(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}|(?:[0-9A-Fa-f]{2}-){5}[0-9A-Fa-f]{2})"
    r"(?![0-9A-Fa-f:-])"
)

_IGNORED = {"00:00:00:00:00:00", "ff:ff:ff:ff:ff:ff", "00-00-00-00-00-00", "ff-ff-ff-ff-ff-ff"}


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _MAC_RE.finditer(text):
        if match.group(0).lower() in _IGNORED:
            continue
        yield match.span()


CASES = [
    (
        "nic eth0 mac a4:83:e7:2c:91:0b broadcast ff:ff:ff:ff:ff:ff",
        "nic eth0 mac <MAC_ADDR_1> broadcast ff:ff:ff:ff:ff:ff",
    ),
    (
        "wifi D8-BB-C1-44-09-2E associated",
        "wifi <MAC_ADDR_1> associated",
    ),
]
