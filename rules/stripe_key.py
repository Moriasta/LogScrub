"""Scrub Stripe live and test secret keys while leaving publishable keys visible."""

from __future__ import annotations

import re
from typing import Iterable

LABEL = "STRIPE_KEY"
PRIORITY = 87

_STRIPE_RE = re.compile(r"\b(?:sk|rk)_(?:live|test)_[0-9A-Za-z]{16,128}\b")


def find_spans(text: str) -> Iterable[tuple[int, int]]:
    for match in _STRIPE_RE.finditer(text):
        yield match.span()


CASES = [
    (
        "secret=" + "sk_test_" + "51H8abcDEF0123456789xyz publishable=" + "pk_test_" + "51H8abcDEF0123456789pub",
        "secret=<STRIPE_KEY_1> publishable=pk_test_51H8abcDEF0123456789pub",
    ),
    (
        "restricted=" + "rk_test_" + "998877665544332211aabbcc",
        "restricted=<STRIPE_KEY_1>",
    ),
]
