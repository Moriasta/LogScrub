"""Redact multiline PEM private key blocks in logs and stack traces."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "PRIVATE_KEY"
PRIORITY = 99

_PEM_RE = re.compile(
    r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----[\s\S]*?-----END (?:[A-Z0-9]+ )*PRIVATE KEY-----"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _PEM_RE.finditer(text):
        yield match.span()


CASES = [
    (
        "loaded key:\n-----BEGIN RSA PRIVATE KEY-----\nMIIBOgIBAAJBALe8...\n-----END RSA PRIVATE KEY-----\ndone",
        "loaded key:\n<PRIVATE_KEY_1>\ndone",
    ),
    (
        "cert header -----BEGIN CERTIFICATE----- stays visible",
        "cert header -----BEGIN CERTIFICATE----- stays visible",
    ),
]
