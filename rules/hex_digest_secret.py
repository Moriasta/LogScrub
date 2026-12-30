"""Scrub hexadecimal HMAC signatures and webhook digests in headers."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "HEX_SECRET"
PRIORITY = 68

_HEX_SIG_RE = re.compile(
    r"(?i)\b(?:x-hub-signature(?:-256)?|x-signature|hmac|webhook[_-]?signature)\s*[:=]\s*"
    r"(?:sha(?:1|256|512)=)?([0-9a-f]{32,128})\b"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _HEX_SIG_RE.finditer(text):
        yield match.span(1)


CASES = [
    (
        "X-Hub-Signature-256: sha256=757107ea0eb2509fc211221cce984b8a37570b6d7586c22c46f4379c8b043e17",
        "X-Hub-Signature-256: sha256=<HEX_SECRET_1>",
    ),
    (
        "commit 757107ea0eb2509fc211221cce984b8a37570b6d stays readable",
        "commit 757107ea0eb2509fc211221cce984b8a37570b6d stays readable",
    ),
]
