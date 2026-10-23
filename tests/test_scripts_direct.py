#!/usr/bin/env python3
"""Exercise every script's run_* entry point with real NUPACK data."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

CASES = [
    (
        "thermodynamic_analysis",
        "individual_results",
        lambda: __import__("thermodynamic_analysis").run_thermodynamic_analysis(
            sequences=["ATCGATCGATCG", "GGCCAATTCCGG"], material="DNA", temperature=37.0
        ),
    ),
    (
        "structure_prediction",
        "mfe_structure",
        lambda: __import__("structure_prediction").run_structure_prediction(
            sequence="GGCCAAUUCCGGAAGGCC", material="RNA", temperature=37.0
        ),
    ),
    (
        "sequence_design",
        "designs",
        lambda: __import__("sequence_design").run_sequence_design(
            target_structure="((((....))))", material="DNA", num_designs=3
        ),
    ),
    (
        "complex_equilibrium",
        "equilibrium_concentrations",
        lambda: __import__("complex_equilibrium").run_complex_equilibrium(
            strands=["ATCGATCGATCG", "CGAUCGAUCGAU"], concentrations=[1e-6, 1e-6], material="DNA"
        ),
    ),
    (
        "energy_evaluation",
        "structure_energy",
        lambda: __import__("energy_evaluation").run_energy_evaluation(
            # 9 nt sequence with valid pairs for (((...)))
            sequence="GGGAAACCC", structure="(((...)))", material="RNA"
        ),
    ),
]


def main() -> int:
    print("🧪 Testing NUPACK Script Functions")
    print("=" * 50)
    failures = 0
    for name, required_key, run in CASES:
        print(f"📊 {name}")
        try:
            result = run()
            assert required_key in result, f"missing {required_key}"
            print(f"   ✅ keys: {list(result.keys())}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"   ❌ {type(exc).__name__}: {exc}")
        print()
    print(f"🏁 {len(CASES) - failures}/{len(CASES)} script entry points passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
