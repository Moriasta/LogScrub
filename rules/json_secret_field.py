"""Mask JSON payload fields for passwords, secrets and tokens."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "JSON_SECRET"
PRIORITY = 75

_JSON_SECRET_RE = re.compile(
    r'(?i)"(?:password|passwd|client_secret|access_token|refresh_token|api_key|secret_key|private_key|auth_token)"'
    r'\s*:\s*"([^"\\\r\n]{3,256})"'
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _JSON_SECRET_RE.finditer(text):
        yield match.span(1)


CASES = [
    (
        '{"username": "mori", "password": "MyS3cretPassword!", "active": true}',
        '{"username": "mori", "password": "<JSON_SECRET_1>", "active": true}',
    ),
    (
        '{"refresh_token": "rt_9988776655aabb", "expires_in": 3600}',
        '{"refresh_token": "<JSON_SECRET_1>", "expires_in": 3600}',
    ),
]
