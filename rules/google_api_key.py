"""Scrub Google Cloud API keys and OAuth2 access tokens."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "GCP_KEY"
PRIORITY = 86

_GCP_RE = re.compile(
    r"\b(?:AIza[0-9A-Za-z_-]{35}|ya29\.[0-9A-Za-z_-]{24,512})\b"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _GCP_RE.finditer(text):
        yield match.span()


CASES = [
    (
        "maps_key=" + "AIza" + "SyDaGmWKa4JsXZ-HjP7p9876543210abcde",
        "maps_key=<GCP_KEY_1>",
    ),
    (
        "oauth=" + "ya29." + "a0AfH6SMBx9876543210abcdefghijKLMNOP",
        "oauth=<GCP_KEY_1>",
    ),
]
