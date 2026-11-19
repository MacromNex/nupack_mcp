#!/usr/bin/env python3
"""Regression checks for single-input script contracts."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import structure_prediction  # noqa: E402
import sequence_design  # noqa: E402


class InputContractTests(unittest.TestCase):
    def test_structure_prediction_rejects_multiline_file(self) -> None:
        with tempfile.TemporaryDirectory(prefix="nupack-input-") as tmp:
            path = Path(tmp) / "multi.txt"
            path.write_text("GGCCAATTCCGG\nGGGGAAAACCCC\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exactly one"):
                structure_prediction.run_structure_prediction(input_file=path)

    def test_sequence_design_rejects_multiline_file(self) -> None:
        with tempfile.TemporaryDirectory(prefix="nupack-structure-") as tmp:
            path = Path(tmp) / "multi.txt"
            path.write_text("((((....))))\n...........\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exactly one"):
                sequence_design.run_sequence_design(input_file=path)


if __name__ == "__main__":
    unittest.main()
