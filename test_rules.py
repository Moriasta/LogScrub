"""Automated verification suite for LogScrub rules and CLI behavior."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import scrub


class RuleContractTests(unittest.TestCase):
    def test_every_rule_satisfies_contract_and_cases(self) -> None:
        discovered = scrub.discover_rules()
        self.assertGreaterEqual(len(discovered), 1)
        seen_names: set[str] = set()
        for spec in discovered:
            with self.subTest(rule=spec.name):
                self.assertNotIn(spec.name, seen_names)
                seen_names.add(spec.name)
                self.assertTrue(spec.description, f"{spec.name} missing one-line docstring")
                self.assertRegex(spec.label, r"^[A-Z][A-Z0-9_]*$")
                self.assertIsInstance(spec.priority, int)
                cases = getattr(spec.module, "CASES", None)
                self.assertIsInstance(cases, list)
                self.assertGreaterEqual(len(cases), 2, f"{spec.name} should define >=2 CASES")
                for raw, expected in cases:
                    actual = scrub.scrub_text(raw, only=[spec.name])
                    self.assertEqual(actual, expected)

    def test_deterministic_placeholders_across_multiple_inputs(self) -> None:
        rules = scrub.select_rules(scrub.discover_rules(), only=["email_addr"])
        session = scrub.ScrubSession(rules)
        first = session.scrub_text("from a@test.io to b@test.io")
        second = session.scrub_text("reply b@test.io -> a@test.io")
        self.assertEqual(first, "from <EMAIL_1> to <EMAIL_2>")
        self.assertEqual(second, "reply <EMAIL_2> -> <EMAIL_1>")

    def test_cli_list_and_file_output(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = scrub.main(["--list"])
        self.assertEqual(code, 0)
        self.assertIn("email_addr", buf.getvalue())

        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "sample.log"
            dst = Path(tmp) / "sample.clean.log"
            src.write_text("contact ops@acme.dev\n", encoding="utf-8")
            err = io.StringIO()
            with redirect_stderr(err):
                code = scrub.main(["--only", "email_addr", "--summary", "--out", str(dst), str(src)])
            self.assertEqual(code, 0)
            self.assertEqual(dst.read_text(encoding="utf-8"), "contact <EMAIL_1>\n")
            self.assertIn('"email_addr": 1', err.getvalue())

            # Refuses to overwrite existing --out without --force
            err2 = io.StringIO()
            with redirect_stderr(err2):
                code2 = scrub.main(["--out", str(dst), str(src)])
            self.assertEqual(code2, 2)


    def test_stdin_stream_scrubbing(self) -> None:
        inp = io.StringIO('mail dev@acme.org\n')
        out = io.StringIO()
        old_stdin = scrub.sys.stdin
        try:
            scrub.sys.stdin = inp
            with redirect_stdout(out):
                code = scrub.main(['--only', 'email_addr', '-'])
        finally:
            scrub.sys.stdin = old_stdin
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue(), 'mail <EMAIL_1>\n')

    def test_unknown_rule_returns_exit_code_2(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err):
            code = scrub.main(['--only', 'nonexistent_rule', '-'])
        self.assertEqual(code, 2)

if __name__ == "__main__":
    unittest.main()
