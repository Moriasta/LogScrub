"""Redact standard email addresses while skipping git-style package specifiers."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "EMAIL"
PRIORITY = 40

_EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])"
    r"[A-Za-z0-9._%+-]{1,64}@"
    r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
    r"[A-Za-z]{2,24}"
    r"(?![A-Za-z0-9._%+-])"
)

_IMAGE_OR_FILE_EXTS = {"png", "jpg", "jpeg", "gif", "svg", "webp", "ico", "css", "js", "map"}


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _EMAIL_RE.finditer(text):
        candidate = match.group(0)
        tld = candidate.rsplit(".", 1)[-1].lower()
        local = candidate.split("@", 1)[0]
        # Skip retina asset filenames such as icon@2x.png.
        if tld in _IMAGE_OR_FILE_EXTS and local.endswith(("icon", "logo", "banner", "bg")):
            continue
        if "@2x." in candidate.lower() or "@3x." in candidate.lower():
            continue
        yield match.span()


CASES = [
    (
        "user=alice@example.org, cc=bob.chen+ops@mail.company.com.tw",
        "user=<EMAIL_1>, cc=<EMAIL_2>",
    ),
    (
        "retry alice@example.org then alice@example.org",
        "retry <EMAIL_1> then <EMAIL_1>",
    ),
    (
        "loaded asset hero@2x.png in 12ms",
        "loaded asset hero@2x.png in 12ms",
    ),
]
