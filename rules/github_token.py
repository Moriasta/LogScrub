"""Mask GitHub personal, OAuth and fine-grained access tokens."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "GH_TOKEN"
PRIORITY = 88

_GH_RE = re.compile(
    r"\b(?:gh[pousr]_[A-Za-z0-9]{20,255}|github_pat_[A-Za-z0-9_]{22,255})\b"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _GH_RE.finditer(text):
        yield match.span()


CASES = [
    (
        "cloning with ghp_1234567890abcdefghijKLMNOPQRST12 and github_pat_11ABCDEF0_9876543210abcdefghijk",
        "cloning with <GH_TOKEN_1> and <GH_TOKEN_2>",
    ),
    (
        "variable ghp_short is ignored",
        "variable ghp_short is ignored",
    ),
]
