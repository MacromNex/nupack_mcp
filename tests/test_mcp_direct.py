#!/usr/bin/env python3
"""
Direct test of MCP tools to verify they work correctly.
"""

import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO))

from src.server import mcp

def test_mcp_tools():
    """Test MCP tools directly."""
    print("🧪 Testing NUPACK MCP Tools Directly")
    print("=" * 50)
    failures = []

    # Test 1: analyze_thermodynamics
    print("📊 Test 1: analyze_thermodynamics")
    try:
        from src.server import analyze_thermodynamics
        result = analyze_thermodynamics(
            sequences=["ATCGATCGATCG", "GGCCAATTCCGG"],
            material="DNA",
            temperature=37.0
        )
        print(f"✅ Result status: {result.get('status', 'unknown')}")
        print(f"   Keys returned: {list(result.keys())}")
        if result.get("status") == "success":
            print(f"   Sequences analyzed: {len(result.get('individual_results', []))}")
    except Exception as e:
        failures.append(f"{type(e).__name__}: {e}")
        print(f"❌ Error: {e}")

    print()

    # Test 2: predict_structure
    print("🧬 Test 2: predict_structure")
    try:
        from src.server import predict_structure
        result = predict_structure(
            sequence="GGCCAAUUCCGGAAGGCC",
            material="RNA",
            temperature=37.0
        )
        print(f"✅ Result status: {result.get('status', 'unknown')}")
        print(f"   Keys returned: {list(result.keys())}")
        if result.get("status") == "success":
            print(f"   MFE structure: {result.get('mfe_structure', 'unknown')}")
    except Exception as e:
        failures.append(f"{type(e).__name__}: {e}")
        print(f"❌ Error: {e}")

    print()

    # Test 3: design_sequence
    print("🎯 Test 3: design_sequence")
    try:
        from src.server import design_sequence
        result = design_sequence(
            target_structure="((((....))))",
            material="DNA",
            num_designs=3
        )
        print(f"✅ Result status: {result.get('status', 'unknown')}")
        print(f"   Keys returned: {list(result.keys())}")
        if result.get("status") == "success":
            print(f"   Number of designs: {len(result.get('designs', []))}")
    except Exception as e:
        failures.append(f"{type(e).__name__}: {e}")
        print(f"❌ Error: {e}")

    print()

    # Test 4: analyze_complex_equilibrium
    print("⚖️ Test 4: analyze_complex_equilibrium")
    try:
        from src.server import analyze_complex_equilibrium
        result = analyze_complex_equilibrium(
            strands=["ATCGATCGATCG", "CGAUCGAUCGAU"],
            concentrations=[1e-6, 1e-6],
            material="DNA"
        )
        print(f"✅ Result status: {result.get('status', 'unknown')}")
        print(f"   Keys returned: {list(result.keys())}")
    except Exception as e:
        failures.append(f"{type(e).__name__}: {e}")
        print(f"❌ Error: {e}")

    print()

    # Test 5: evaluate_energy (fix the sequence/structure length issue)
    print("⚡ Test 5: evaluate_energy")
    try:
        from src.server import evaluate_energy
        # Use matching sequence and structure lengths
        seq = "GGGAAACCC"  # 9 nucleotides
        struct = "(((...)))"  # 9 positions
        result = evaluate_energy(
            sequence=seq,
            structure=struct,
            material="RNA"
        )
        print(f"✅ Result status: {result.get('status', 'unknown')}")
        print(f"   Keys returned: {list(result.keys())}")
    except Exception as e:
        failures.append(f"{type(e).__name__}: {e}")
        print(f"❌ Error: {e}")

    print()

    # Test 6: Job management
    print("📋 Test 6: Job Management")
    try:
        from src.server import submit_thermodynamics_analysis, get_job_status, list_jobs

        # Submit a job
        submit_result = submit_thermodynamics_analysis(
            sequences=["ATCGATCGATCG", "GGCCAATTCCGG"],
            material="DNA",
            job_name="test_job_mgmt"
        )
        print(f"✅ Submit result: {submit_result}")

        if "job_id" in submit_result:
            job_id = submit_result["job_id"]

            # Check status
            status_result = get_job_status(job_id)
            print(f"✅ Status result: {status_result}")

            # List jobs
            jobs_result = list_jobs()
            print(f"✅ Jobs list: {len(jobs_result.get('jobs', []))} jobs")

    except Exception as e:
        failures.append(f"{type(e).__name__}: {e}")
        print(f"❌ Error: {e}")

    print("\n" + "=" * 50)
    print(f"🏁 Direct MCP testing completed ({len(failures)} failures)")
    return failures

if __name__ == "__main__":
    sys.exit(1 if test_mcp_tools() else 0)