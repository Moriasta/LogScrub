"""Redact SSH public key blobs while preserving key algorithm prefixes."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "SSH_PUBKEY"
PRIORITY = 65

_SSH_PUB_RE = re.compile(
    r"\b(?:ssh-ed25519|ssh-rsa|ssh-dss|ecdsa-sha2-nistp(?:256|384|521))\s+"
    r"(AAAA[A-Za-z0-9+/]{24,}={0,3})"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _SSH_PUB_RE.finditer(text):
        yield match.span(1)


CASES = [
    (
        "authorized: ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl deploy",
        "authorized: ssh-ed25519 <SSH_PUBKEY_1> deploy",
    ),
    (
        "algorithm ssh-ed25519 negotiated",
        "algorithm ssh-ed25519 negotiated",
    ),
]
