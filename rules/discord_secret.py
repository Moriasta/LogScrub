"""Mask Discord bot tokens and incoming webhook credentials."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "DISCORD_SECRET"
PRIORITY = 86

_DISCORD_WEBHOOK_RE = re.compile(
    r"https://(?:(?:ptb|canary)\.)?discord(?:app)?\.com/api/webhooks/(\d{15,22}/[A-Za-z0-9_-]{24,120})"
)
_DISCORD_BOT_RE = re.compile(
    r"(?<![A-Za-z0-9_-])[MN][A-Za-z0-9]{23,28}\.[A-Za-z0-9_-]{6}\.[A-Za-z0-9_-]{27,45}(?![A-Za-z0-9_-])"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _DISCORD_WEBHOOK_RE.finditer(text):
        yield match.span(1)
    for match in _DISCORD_BOT_RE.finditer(text):
        yield match.span()


CASES = [
    (
        "webhook https://discord.com/api/" + "webhooks/109876543210987654/" + "AbCdEfGhIjKlMnOpQrStUvWxYz0123456789",
        "webhook https://discord.com/api/webhooks/<DISCORD_SECRET_1>",
    ),
    (
        "bot=" + "MTk4NjIyNDgzNDcxOTI1MjQ4." + "Cl2FMQ." + "ZnCjm1XVW7vRze4b7Cq4se7kKWs",
        "bot=<DISCORD_SECRET_1>",
    ),
]
