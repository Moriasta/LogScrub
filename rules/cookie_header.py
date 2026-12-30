"""Scrub Cookie and Set-Cookie header session values while keeping flags."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "COOKIE_VAL"
PRIORITY = 80

_HEADER_RE = re.compile(r"(?im)^\s*(?:set-cookie|cookie)\s*:\s*(.+)$")
_PAIR_RE = re.compile(r"([A-Za-z0-9_.-]+)=([^;\r\n]+)")
_ATTR_NAMES = {"path", "domain", "expires", "max-age", "samesite", "priority", "version"}


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for line_match in _HEADER_RE.finditer(text):
        base = line_match.start(1)
        segment = line_match.group(1)
        for pair in _PAIR_RE.finditer(segment):
            key = pair.group(1).strip().lower()
            val = pair.group(2).strip()
            if key in _ATTR_NAMES or not val:
                continue
            val_start = base + pair.start(2)
            val_end = base + pair.start(2) + len(pair.group(2).rstrip())
            yield (val_start, val_end)


CASES = [
    (
        "Set-Cookie: sid=99a8b7c6d5e4; Path=/; HttpOnly; SameSite=Lax",
        "Set-Cookie: sid=<COOKIE_VAL_1>; Path=/; HttpOnly; SameSite=Lax",
    ),
    (
        "Cookie: session=abc123xyz; csrf_token=tok987654",
        "Cookie: session=<COOKIE_VAL_1>; csrf_token=<COOKIE_VAL_2>",
    ),
]
