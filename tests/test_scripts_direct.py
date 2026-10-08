#!/usr/bin/env python3
"""
Test the underlying script functions directly.
"""

import sys
from pathlib import Path

# Add scripts to path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

def test_scripts():
    """Test script functions directly."""
    print("🧪 Testing NUPACK Script Functions")
    print("=" * 50)

    # Test 1: thermodynamic_analysis
    print("📊 Test 1: thermodynamic_analysis")
    try:
        from thermodynamic_analysis import run_thermodynamic_analysis
        result = run_thermodynamic_analysis(
            sequences=["ATCGATCGATCG", "GGCCAATTCCGG"],
            material="DNA",
            temperature=37.0
        )
        print(f"✅ Success! Keys: {list(result.keys())}")
        print(f"   Metadata: {result.get('metadata', {})}")
    except Exception as e:
        print(f"❌ Error: {e}")

    print()

    # Test 2: structure_prediction
    print("🧬 Test 2: structure_prediction")
    try:
        from structure_prediction import run_structure_prediction
        result = run_structure_prediction(
            sequence="GGCCAAUUCCGGAAGGCC",
            material="RNA",
            temperature=37.0
        )
        print(f"✅ Success! Keys: {list(result.keys())}")
        print(f"   Metadata: {result.get('metadata', {})}")
    except Exception as e:
        print(f"❌ Error: {e}")

    print()

    # Test 3: sequence_design
    print("🎯 Test 3: sequence_design")
    try:
        from sequence_design import run_sequence_design
        result = run_sequence_design(
            target_structure="((((....))))",
            material="DNA",
            num_designs=3
        )
        print(f"✅ Success! Keys: {list(result.keys())}")
        print(f"   Metadata: {result.get('metadata', {})}")
    except Exception as e:
        print(f"❌ Error: {e}")

    print()

    # Test 4: complex_equilibrium
    print("⚖️ Test 4: complex_equilibrium")
    try:
        from complex_equilibrium import run_complex_equilibrium
        result = run_complex_equilibrium(
            strands=["ATCGATCGATCG", "CGAUCGAUCGAU"],
            concentrations=[1e-6, 1e-6],
            material="DNA"
        )
        print(f"✅ Success! Keys: {list(result.keys())}")
        print(f"   Metadata: {result.get('metadata', {})}")
    except Exception as e:
        print(f"❌ Error: {e}")

    print()

    # Test 5: energy_evaluation
    print("⚡ Test 5: energy_evaluation")
    try:
        from energy_evaluation import run_energy_evaluation
        # Use matching sequence and structure lengths
        seq = "GGCCAAUUCCGG"  # 12 nucleotides
        struct = "((((....))))"  # 12 positions
        result = run_energy_evaluation(
            sequence=seq,
            structure=struct,
            material="RNA"
        )
        print(f"✅ Success! Keys: {list(result.keys())}")
        print(f"   Metadata: {result.get('metadata', {})}")
    except Exception as e:
        print(f"❌ Error: {e}")

    print("\n" + "=" * 50)
    print("🏁 Script testing completed")

if __name__ == "__main__":
    test_scripts()