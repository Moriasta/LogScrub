"""Redact standard and compressed IPv6 addresses excluding ::1 loopback."""

from __future__ import annotations

import ipaddress
import re
from typing import Iterable

LABEL = "IPV6"
PRIORITY = 36

_IPV6_TOKEN_RE = re.compile(r"(?<![0-9A-Fa-f:])[0-9A-Fa-f]{0,4}(?::[0-9A-Fa-f]{0,4}){2,7}(?![0-9A-Fa-f:])")


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _IPV6_TOKEN_RE.finditer(text):
        candidate = match.group(0)
        parts = candidate.split(":")
        # Skip 6-octet MAC addresses like aa:bb:cc:dd:ee:ff (handled by mac_addr)
        if len(parts) == 6 and all(len(p) == 2 for p in parts):
            continue
        try:
            parsed = ipaddress.IPv6Address(candidate)
        except ValueError:
            continue
        if parsed.is_loopback or parsed.is_unspecified:
            continue
        yield match.span()


CASES = [
    (
        "peer 2001:db8:85a3::8a2e:370:7334 connected to ::1",
        "peer <IPV6_1> connected to ::1",
    ),
    (
        "timestamp 12:34:56 is not an address, fe80::1a2b:3c4d is",
        "timestamp 12:34:56 is not an address, <IPV6_1> is",
    ),
]
