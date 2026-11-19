#!/usr/bin/env python3
"""Regression checks for README commands."""

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class ReadmeContractTests(unittest.TestCase):
    def test_readme_uses_current_fastmcp_commands(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("fastmcp install claude-code src/server.py --name NUPACK", readme)
        self.assertIn("fastmcp dev inspector src/server.py", readme)
        self.assertNotIn("fastmcp install src/server.py", readme)
        self.assertNotIn("fastmcp dev src/server.py", readme)

    def test_readme_examples_use_valid_single_inputs(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn('--sequence GGGGAAAACCCC', readme)
        self.assertIn('--target-structure "((((....))))"', readme)


if __name__ == "__main__":
    unittest.main()
