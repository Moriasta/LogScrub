"""Offline deterministic secret and PII scrubber for UTF-8 logs and configs."""

from __future__ import annotations

import argparse
import importlib
import json
import pkgutil
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Iterable, Sequence

import rules


@dataclass(frozen=True)
class RuleSpec:
    name: str
    label: str
    priority: int
    description: str
    module: ModuleType


@dataclass(frozen=True)
class SpanMatch:
    start: int
    end: int
    rule_name: str
    label: str
    priority: int


def discover_rules() -> list[RuleSpec]:
    discovered: list[RuleSpec] = []
    for info in sorted(pkgutil.iter_modules(rules.__path__), key=lambda item: item.name):
        if info.name.startswith("_"):
            continue
        mod = importlib.import_module(f"rules.{info.name}")
        doc = (mod.__doc__ or "").strip().splitlines()[0] if mod.__doc__ else ""
        discovered.append(
            RuleSpec(
                name=info.name,
                label=str(mod.LABEL),
                priority=int(getattr(mod, "PRIORITY", 50)),
                description=doc,
                module=mod,
            )
        )
    return discovered


def select_rules(
    all_rules: Sequence[RuleSpec],
    only: Sequence[str] = (),
    exclude: Sequence[str] = (),
) -> list[RuleSpec]:
    by_name = {rule.name: rule for rule in all_rules}
    unknown = [name for name in (*only, *exclude) if name not in by_name]
    if unknown:
        raise ValueError(f"Unknown rule(s): {', '.join(sorted(set(unknown)))}")
    selected = list(all_rules)
    if only:
        allowed = set(only)
        selected = [rule for rule in selected if rule.name in allowed]
    if exclude:
        blocked = set(exclude)
        selected = [rule for rule in selected if rule.name not in blocked]
    return selected


def resolve_spans(text: str, active_rules: Sequence[RuleSpec]) -> list[SpanMatch]:
    candidates: list[SpanMatch] = []
    text_len = len(text)
    for rule in active_rules:
        spans: Iterable[tuple[int, int]] = rule.module.find_spans(text)
        for start, end in spans:
            if 0 <= start < end <= text_len:
                candidates.append(
                    SpanMatch(
                        start=start,
                        end=end,
                        rule_name=rule.name,
                        label=rule.label,
                        priority=rule.priority,
                    )
                )
    # Prefer higher priority first, then earlier start, then longer match.
    candidates.sort(key=lambda m: (-m.priority, m.start, -(m.end - m.start), m.rule_name))
    accepted: list[SpanMatch] = []
    for cand in candidates:
        if any(not (cand.end <= prev.start or cand.start >= prev.end) for prev in accepted):
            continue
        accepted.append(cand)
    accepted.sort(key=lambda m: m.start)
    return accepted


class ScrubSession:
    """Maintains deterministic placeholder numbering across one CLI invocation."""

    def __init__(self, active_rules: Sequence[RuleSpec]) -> None:
        self.active_rules = list(active_rules)
        self._placeholders: dict[tuple[str, str], str] = {}
        self._label_counters: dict[str, int] = {}
        self.rule_counts: dict[str, int] = {}

    def placeholder_for(self, label: str, raw_value: str) -> str:
        key = (label, raw_value)
        existing = self._placeholders.get(key)
        if existing is not None:
            return existing
        next_idx = self._label_counters.get(label, 0) + 1
        self._label_counters[label] = next_idx
        token = f"<{label}_{next_idx}>"
        self._placeholders[key] = token
        return token

    def scrub_text(self, text: str) -> str:
        matches = resolve_spans(text, self.active_rules)
        if not matches:
            return text
        parts: list[str] = []
        cursor = 0
        for match in matches:
            parts.append(text[cursor:match.start])
            raw_val = text[match.start:match.end]
            parts.append(self.placeholder_for(match.label, raw_val))
            self.rule_counts[match.rule_name] = self.rule_counts.get(match.rule_name, 0) + 1
            cursor = match.end
        parts.append(text[cursor:])
        return "".join(parts)


def scrub_text(
    text: str,
    only: Sequence[str] = (),
    exclude: Sequence[str] = (),
) -> str:
    active = select_rules(discover_rules(), only=only, exclude=exclude)
    return ScrubSession(active).scrub_text(text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scrub.py",
        description="Redact secrets, tokens, addresses and local paths from UTF-8 text offline.",
    )
    parser.add_argument("files", nargs="*", help="UTF-8 files to scrub, or '-' for stdin.")
    parser.add_argument("--list", action="store_true", help="List installed redaction rules.")
    parser.add_argument("--only", action="append", default=[], metavar="RULE", help="Enable only specified rule(s).")
    parser.add_argument("--exclude", action="append", default=[], metavar="RULE", help="Skip specified rule(s).")
    parser.add_argument("--out", metavar="PATH", help="Write scrubbed output to PATH instead of stdout.")
    parser.add_argument("--force", action="store_true", help="Allow overwriting an existing --out file.")
    parser.add_argument("--summary", action="store_true", help="Print JSON summary of redaction counts to stderr.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    all_rules = discover_rules()

    if args.list:
        for rule in all_rules:
            print(f"{rule.name:<22} [{rule.label}] (p={rule.priority}) {rule.description}")
        return 0

    if not args.files:
        parser.print_usage(sys.stderr)
        return 2

    try:
        active_rules = select_rules(all_rules, only=args.only, exclude=args.exclude)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    out_path: Path | None = None
    if args.out:
        out_path = Path(args.out)
        if out_path.exists() and not args.force:
            print(f"error: output file already exists: {out_path} (use --force to overwrite)", file=sys.stderr)
            return 2
        resolved_inputs = {Path(f).resolve() for f in args.files if f != "-" and Path(f).exists()}
        if out_path.resolve() in resolved_inputs:
            print("error: refusing to overwrite an input file in place", file=sys.stderr)
            return 2

    session = ScrubSession(active_rules)
    outputs: list[str] = []
    for target in args.files:
        if target == "-":
            raw = sys.stdin.read()
        else:
            path = Path(target)
            try:
                raw = path.read_text(encoding="utf-8")
            except OSError as exc:
                print(f"error: cannot read {target}: {exc}", file=sys.stderr)
                return 2
            except UnicodeDecodeError as exc:
                print(f"error: {target} is not valid UTF-8: {exc}", file=sys.stderr)
                return 2
        outputs.append(session.scrub_text(raw))

    combined = "".join(outputs)
    if out_path is not None:
        try:
            out_path.write_text(combined, encoding="utf-8")
        except OSError as exc:
            print(f"error: cannot write {out_path}: {exc}", file=sys.stderr)
            return 2
    else:
        sys.stdout.write(combined)

    if args.summary:
        print(json.dumps(session.rule_counts, sort_keys=True), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
