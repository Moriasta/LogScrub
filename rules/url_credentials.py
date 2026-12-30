"""Scrub inline passwords from database and service connection URLs."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "URL_SECRET"
PRIORITY = 92

_URL_CRED_RE = re.compile(
    r"\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis(?:s)?|amqp(?:s)?|https?|ftp)"
    r"://[^/\s:@]+:([^/\s@]{3,128})@[A-Za-z0-9.-]+"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _URL_CRED_RE.finditer(text):
        yield match.span(1)


CASES = [
    (
        "connecting to postgres://app_user:Sup3rS3cret!@db.internal:5432/orders",
        "connecting to postgres://app_user:<URL_SECRET_1>@db.internal:5432/orders",
    ),
    (
        "cache url redis://default: cache_pw_9981@10.0.0.5:6379/0 vs https://example.com/docs",
        "cache url redis://default: cache_pw_9981@10.0.0.5:6379/0 vs https://example.com/docs",
    ),
    (
        "redis://default:cache_pw_9981@cache.local:6379/0",
        "redis://default:<URL_SECRET_1>@cache.local:6379/0",
    ),
]
