"""Mask sensitive values in .env and INI key-value assignments."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "ENV_SECRET"
PRIORITY = 70

_ENV_RE = re.compile(
    r"(?im)^[ \t]*(?:export[ \t]+)?"
    r"[A-Za-z_][A-Za-z0-9_]*?(?:PASSWORD|PASSWD|SECRET|API_KEY|ACCESS_TOKEN|AUTH_TOKEN|PRIVATE_KEY|SIGNING_KEY)[A-Za-z0-9_]*"
    r"[ \t]*=[ \t]*"
    r"(?:(['\"])([^'\"\r\n]+)\1|([^\s#'\"\r\n]+))"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _ENV_RE.finditer(text):
        group_idx = 2 if match.group(2) is not None else 3
        val = match.group(group_idx)
        if val and not (val.startswith("<") and val.endswith(">")):
            yield match.span(group_idx)


CASES = [
    (
        "DB_PASSWORD=\"hunter2_prod!\"\nAPP_PORT=8080",
        "DB_PASSWORD=\"<ENV_SECRET_1>\"\nAPP_PORT=8080",
    ),
    (
        "export JWT_SIGNING_KEY=9f8e7d6c5b4a3210 # inline note",
        "export JWT_SIGNING_KEY=<ENV_SECRET_1> # inline note",
    ),
]
