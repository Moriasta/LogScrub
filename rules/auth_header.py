"""Mask Bearer and Basic authorization header credentials in HTTP traces."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "AUTH_TOKEN"
PRIORITY = 85

_AUTH_RE = re.compile(
    r"(?i)\b(?:authorization|proxy-authorization)\s*[:=]\s*"
    r"(?:bearer|basic|token|digest)\s+"
    r"([A-Za-z0-9._~+/=-]{8,512})"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _AUTH_RE.finditer(text):
        yield match.span(1)


CASES = [
    (
        "Authorization: Bearer sk_live_9876543210abcdef",
        "Authorization: Bearer <AUTH_TOKEN_1>",
    ),
    (
        "Proxy-Authorization: Basic dXNlcjpzZWNyZXRfcGFzcw==\nAuthorization: Bearer sk_live_9876543210abcdef",
        "Proxy-Authorization: Basic <AUTH_TOKEN_1>\nAuthorization: Bearer <AUTH_TOKEN_2>",
    ),
    (
        "Authorization: Bearer short",
        "Authorization: Bearer short",
    ),
]
