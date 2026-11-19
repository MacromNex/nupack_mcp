#!/usr/bin/env python3
"""Regression checks for the README energy examples."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import energy_evaluation  # noqa: E402


class EnergyContractTests(unittest.TestCase):
    def test_valid_energy_example(self) -> None:
        result = energy_evaluation.run_energy_evaluation(
            sequence="GGGGAAAACCCC",
            structure="((((....))))",
            material="RNA",
            landscape=True,
            sensitivity=True,
        )
        self.assertIn("structure_energy", result)


if __name__ == "__main__":
    unittest.main()
