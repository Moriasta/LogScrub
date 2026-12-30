"""Redact three-part JSON Web Tokens without matching dotted identifiers."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "JWT"
PRIORITY = 90

_JWT_RE = re.compile(
    r"(?<![A-Za-z0-9_-])"
    r"eyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}"
    r"(?![A-Za-z0-9_-])"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _JWT_RE.finditer(text):
        yield match.span()


CASES = [
    (
        "token=eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U",
        "token=<JWT_1>",
    ),
    (
        "logger=com.acme.auth.JwtFilter status=ok",
        "logger=com.acme.auth.JwtFilter status=ok",
    ),
]
