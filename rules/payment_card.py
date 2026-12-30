"""Scrub payment card numbers validated with Luhn checksum."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "CARD_NUM"
PRIORITY = 45

_CARD_RE = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")


def _luhn_ok(digits: str) -> bool:
    if not (13 <= len(digits) <= 19) or len(set(digits)) == 1:
        return False
    total = 0
    reverse_digits = digits[::-1]
    for idx, ch in enumerate(reverse_digits):
        n = ord(ch) - 48
        if idx % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _CARD_RE.finditer(text):
        raw = match.group(0)
        # Disallow mixed space and hyphen separators
        if " " in raw and "-" in raw:
            continue
        digits = raw.replace(" ", "").replace("-", "")
        if _luhn_ok(digits):
            yield match.span()


CASES = [
    (
        "card=4532-0151-1283-0366 trace_id=1234567890123456",
        "card=<CARD_NUM_1> trace_id=1234567890123456",
    ),
    (
        "pan 4111 1111 1111 1111 approved",
        "pan <CARD_NUM_1> approved",
    ),
]
