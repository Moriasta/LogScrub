"""Redact public and private IPv4 addresses while preserving loopback bindings."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "IPV4"
PRIORITY = 35

_IPV4_RE = re.compile(
    r"(?<![0-9A-Za-z._-])"
    r"(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})"
    r"(?![0-9.])"
)

_PRESERVED = {"127.0.0.1", "0.0.0.0", "255.255.255.255"}


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _IPV4_RE.finditer(text):
        octets = [int(g) for g in match.groups()]
        if any(o > 255 for o in octets):
            continue
        # Reject leading zeros like 01.02.03.04 often seen in date stamps
        if any(len(g) > 1 and g.startswith("0") for g in match.groups()):
            continue
        addr = match.group(0)
        if addr in _PRESERVED:
            continue
        yield match.span()


CASES = [
    (
        "client 203.0.113.42 forwarded to 127.0.0.1:8000 via 10.24.8.19",
        "client <IPV4_1> forwarded to 127.0.0.1:8000 via <IPV4_2>",
    ),
    (
        "release v1.2.3.4 and invalid 999.1.1.1 or date 2026.04.05.01",
        "release v1.2.3.4 and invalid 999.1.1.1 or date 2026.04.05.01",
    ),
]
