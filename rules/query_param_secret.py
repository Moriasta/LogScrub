"""Redact sensitive query parameters in logged HTTP request URLs."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "QUERY_SECRET"
PRIORITY = 78

_QUERY_RE = re.compile(
    r"(?i)(?<=[?&])"
    r"(?:api[_-]?key|access[_-]?token|refresh[_-]?token|auth[_-]?token|token|secret|client[_-]?secret|password|sig|signature)"
    r"=([^&#\s\"'<>]{4,256})"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _QUERY_RE.finditer(text):
        yield match.span(1)


CASES = [
    (
        "GET /v1/items?page=2&api_key= secret? no: /v1/items?page=2&api_key=987654abcdef&limit=20",
        "GET /v1/items?page=2&api_key= secret? no: /v1/items?page=2&api_key=<QUERY_SECRET_1>&limit=20",
    ),
    (
        "redirect https://app.example/cb?code=ok&access_token=tok_xyz987654#done",
        "redirect https://app.example/cb?code=ok&access_token=<QUERY_SECRET_1>#done",
    ),
]
