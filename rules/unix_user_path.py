"""Normalize usernames in macOS and Linux home directory paths."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "UNIX_USER"
PRIORITY = 55

_UNIX_PATH_RE = re.compile(r"(?<![A-Za-z0-9._-])/(?:Users|home)/([A-Za-z0-9._-]+)(?=/)")
_SHARED = {"shared", "public", "guest"}


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _UNIX_PATH_RE.finditer(text):
        user = match.group(1)
        if user.lower() in _SHARED:
            continue
        yield match.span(1)


CASES = [
    (
        "reading /Users/kenji/.ssh/config and /Users/Shared/cache.bin",
        "reading /Users/<UNIX_USER_1>/.ssh/config and /Users/Shared/cache.bin",
    ),
    (
        "venv=/home/deploy_bot/.venv/bin/python",
        "venv=/home/<UNIX_USER_1>/.venv/bin/python",
    ),
]
