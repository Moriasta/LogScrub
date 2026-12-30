"""Mask Taiwan mobile and international phone numbers without hitting dates."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "PHONE"
PRIORITY = 32

_PHONE_RE = re.compile(
    r"(?<![0-9A-Za-z+-])"
    r"(?:"
    r"\+886-?9\d{2}-?\d{3}-?\d{3}"
    r"|09\d{2}-\d{3}-\d{3}"
    r"|09\d{8}"
    r"|\+[1-9]\d{0,2}-[1-9]\d{1,3}-\d{3,4}-\d{4}"
    r")"
    r"(?![0-9])"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _PHONE_RE.finditer(text):
        yield match.span()


CASES = [
    (
        "sms to 0912-345-678 and +886-987-654-321 at 2026-12-30",
        "sms to <PHONE_1> and <PHONE_2> at 2026-12-30",
    ),
    (
        "hotline +1-415-555-0199 or 0922888777",
        "hotline <PHONE_1> or <PHONE_2>",
    ),
]
