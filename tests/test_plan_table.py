"""Tests for tools/plan_table.py."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import plan_table  # noqa: E402


class RowsTest(unittest.TestCase):
    def test_lists_the_todo_rows_of_the_plan(self) -> None:
        """The README's TODO rows are listed, and a done row is not."""
        todo_rows = plan_table.rows(str(ROOT / "README.md"))
        self.assertIn("Our tickets and our team docs", todo_rows)
        self.assertNotIn("Reviewing a change for standards, tests and security", todo_rows)
        self.assertNotIn("Release, rollback and on-call handoff steps", todo_rows)


if __name__ == "__main__":
    unittest.main()
