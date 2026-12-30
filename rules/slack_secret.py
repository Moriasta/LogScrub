"""Mask Slack bot, user and incoming webhook credentials."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "SLACK_SECRET"
PRIORITY = 87

_SLACK_TOKEN_RE = re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{16,200}\b")
_SLACK_WEBHOOK_RE = re.compile(
    r"https://hooks\.slack\.com/services/(T[A-Z0-9]{6,16}/B[A-Z0-9]{6,16}/[A-Za-z0-9]{16,64})"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _SLACK_TOKEN_RE.finditer(text):
        yield match.span()
    for match in _SLACK_WEBHOOK_RE.finditer(text):
        yield match.span(1)


CASES = [
    (
        "bot=" + "xoxb-" + "123456789012-987654321098-AbCdEfGhIjKlMnOpQrStUvWx",
        "bot=<SLACK_SECRET_1>",
    ),
    (
        "POST https://hooks.slack.com/" + "services/T01234567/" + "B89ABCDEF/0123456789abcdefghijKLMN 200",
        "POST https://hooks.slack.com/services/<SLACK_SECRET_1> 200",
    ),
]
