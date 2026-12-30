"""Detect AWS access key IDs while ignoring ordinary uppercase identifiers."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "AWS_KEY"
PRIORITY = 86

_AWS_RE = re.compile(r"\b(?:AKIA|ASIA|ABIA|ACCA)[A-Z0-9]{16}\b")


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _AWS_RE.finditer(text):
        yield match.span()


CASES = [
    (
        "aws_access_key_id=" + "AKIA" + "IOSFODNN7EXAMPLE" + " region=ap-northeast-1",
        "aws_access_key_id=<AWS_KEY_1> region=ap-northeast-1",
    ),
    (
        "temp session " + "ASIA" + "QWER2345TYUI6789" + " and non-key AKIA_INVALID",
        "temp session <AWS_KEY_1> and non-key AKIA_INVALID",
    ),
]
