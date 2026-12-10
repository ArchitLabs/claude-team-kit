"""Tests for evals/harness.py's checks. No model is called."""
import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))

import harness  # noqa: E402


class ChecksTest(unittest.TestCase):
    def setUp(self) -> None:
        """A workspace seeded as the standards-review case is."""
        self.ws = harness.workspace("standards-review")
        self.addCleanup(shutil.rmtree, self.ws)

    def test_our_review_passes_every_check(self) -> None:
        """file:line on real lines, a rule number, the swallow."""
        answer = ("plan_table.py:8, rule 1: `except"
                  " Exception: pass` swallows the error.")
        self.assertEqual(harness.missed(
            "standards-review", {"result": answer}, self.ws), [])

    def test_a_general_review_misses_our_rules(self) -> None:
        """Without a rule number, our_rules fails."""
        answer = "plan_table.py:7 swallows every error."
        self.assertEqual(harness.missed(
            "standards-review", {"result": answer}, self.ws),
            ["our_rules"])

    def test_a_line_past_the_end_fails(self) -> None:
        """A cited line the file does not have is not real."""
        answer = "plan_table.py:99, rule 1: swallows the error."
        self.assertEqual(harness.missed(
            "standards-review", {"result": answer}, self.ws),
            ["real_lines"])

    def test_an_error_run_is_named(self) -> None:
        """A run that ended in an error says which."""
        run = {"is_error": True, "subtype": "error_max_turns"}
        self.assertEqual(harness.missed(
            "standards-review", run, self.ws),
            ["error: error_max_turns"])

    def test_the_cases_read_their_settings(self) -> None:
        """Model, turns, timeout and tools come from prompt.md."""
        for case in harness.CHECKS:
            meta, prompt = harness.read_case(case)
            self.assertEqual(meta["model"], "sonnet")
            self.assertTrue(int(meta["max_turns"]) > 0)
            self.assertTrue(int(meta["timeout_seconds"]) > 0)
            self.assertIn("Read", meta["allowed_tools"])
            self.assertTrue(prompt)


if __name__ == "__main__":
    unittest.main()
