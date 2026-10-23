#!/usr/bin/env python3
"""Use case: Energy evaluation.

Thin wrapper over ``scripts/energy_evaluation.py`` so the example and the MCP tool
exercise exactly the same (real NUPACK 4) code path. Run with ``--help``
to see the supported options.
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "scripts"))

from energy_evaluation import main  # noqa: E402


if __name__ == "__main__":
    main()
