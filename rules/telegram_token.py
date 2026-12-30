"""Redact Telegram Bot API tokens in URLs and config snippets."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "TG_TOKEN"
PRIORITY = 86

_TG_RE = re.compile(r"(?<![0-9A-Za-z_])\d{8,12}:AA[A-Za-z0-9_-]{33}(?![0-9A-Za-z_-])")


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _TG_RE.finditer(text):
        yield match.span()


CASES = [
    (
        "GET https://api.telegram.org/bot/" + "123456789:AA" + "HdqTcvCH1vGWJxfSeofSAs0K5PALDsaw1/getMe",
        "GET https://api.telegram.org/bot/<TG_TOKEN_1>/getMe",
    ),
    (
        "TELEGRAM_TOKEN=" + "9876543210:AA" + "F1234567890abcdefghijKLMNOPQRSTuv",
        "TELEGRAM_TOKEN=<TG_TOKEN_1>",
    ),
]
