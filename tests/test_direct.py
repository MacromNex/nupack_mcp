#!/usr/bin/env python3
"""
Direct test of NUPACK functions
"""

import sys
from pathlib import Path
_REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO / "src"))
sys.path.insert(0, str(_REPO / "scripts"))

def test_direct_functions():
    """Test functions directly"""

    # Test thermodynamic analysis
    print("Testing thermodynamic analysis directly...")
    from thermodynamic_analysis import run_thermodynamic_analysis

    result = run_thermodynamic_analysis(
        sequences=["ATCGATCGATCG", "GGCCAATTCCGG"],
        material="DNA",
        temperature=37.0
    )
    print(f"✅ Thermodynamics: {len(result.get('individual_results', []))} sequences analyzed")

    # Test structure prediction
    print("\nTesting structure prediction directly...")
    from structure_prediction import run_structure_prediction

    result = run_structure_prediction(
        sequence="GGCCAATTCCGG",
        material="RNA",
        energy_gap=3.0
    )
    print(f"✅ Structure: MFE energy = {result.get('mfe_structure', {}).get('energy_kcal_mol', 'N/A')} kcal/mol")

    # Test sequence design
    print("\nTesting sequence design directly...")
    from sequence_design import run_sequence_design

    result = run_sequence_design(
        target_structure="((((....))))",
        material="DNA",
        num_designs=3
    )
    print(f"✅ Design: {len(result.get('designs', []))} sequences designed")

    # Test job manager
    print("\nTesting job manager...")
    from jobs.manager import job_manager

    jobs = job_manager.list_jobs()
    print(f"✅ Job manager: {jobs['total']} jobs found")

    print("\n🎉 All direct tests passed!")

if __name__ == "__main__":
    try:
        test_direct_functions()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)