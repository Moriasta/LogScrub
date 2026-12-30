"""Redact OpenAI and Anthropic style API keys in traces and configs."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "AI_KEY"
PRIORITY = 87

_AI_KEY_RE = re.compile(
    r"(?<![A-Za-z0-9_])sk-(?:ant-|proj-|svcacct-)?[A-Za-z0-9_-]{20,200}(?![A-Za-z0-9_-])"
)


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _AI_KEY_RE.finditer(text):
        yield match.span()


CASES = [
    (
        "OPENAI_API_KEY=" + "sk-proj-" + "AbCdEfGhIjKlMnOpQrStUvWxYz123456",
        "OPENAI_API_KEY=<AI_KEY_1>",
    ),
    (
        "ANTHROPIC_API_KEY=" + "sk-ant-" + "api03-9876543210abcdefghijKLMNOP and flag --sk-test",
        "ANTHROPIC_API_KEY=<AI_KEY_1> and flag --sk-test",
    ),
]
