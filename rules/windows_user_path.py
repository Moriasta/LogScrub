"""Normalize usernames in Windows home directory paths."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "WIN_USER"
PRIORITY = 55

_WIN_PATH_RE = re.compile(r"(?i)\b[A-Z]:\\Users\\([^\\/:*?\"<>|\r\n\t ]+)(?=\\)")
_SYSTEM_DIRS = {"public", "default", "default user", "all users"}


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _WIN_PATH_RE.finditer(text):
        user = match.group(1)
        if user.lower() in _SYSTEM_DIRS or user.startswith("<"):
            continue
        yield match.span(1)


CASES = [
    (
        r"File C:\Users\moriasta\AppData\Local\app.db and C:\Users\Public\Documents\readme.txt",
        r"File C:\Users\<WIN_USER_1>\AppData\Local\app.db and C:\Users\Public\Documents\readme.txt",
    ),
    (
        r"Traceback in D:\Users\alice.chen\projects\demo\main.py",
        r"Traceback in D:\Users\<WIN_USER_1>\projects\demo\main.py",
    ),
]
