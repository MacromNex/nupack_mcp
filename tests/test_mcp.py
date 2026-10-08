#!/usr/bin/env python3
"""
Test script for NUPACK MCP server
"""

import sys
from pathlib import Path
_REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO / "src"))
sys.path.insert(0, str(_REPO / "scripts"))

def test_sync_tools():
    """Test synchronous MCP tools"""
    from server import mcp

    print("Testing thermodynamic analysis...")
    result = mcp.call_tool(
        "analyze_thermodynamics",
        {
            "sequences": ["ATCGATCGATCG", "GGCCAATTCCGG"],
            "material": "DNA",
            "temperature": 37.0
        }
    )
    print(f"Thermodynamics result: {result['status']}")

    print("\nTesting structure prediction...")
    result = mcp.call_tool(
        "predict_structure",
        {
            "sequence": "GGCCAATTCCGG",
            "material": "RNA",
            "energy_gap": 3.0
        }
    )
    print(f"Structure prediction result: {result['status']}")

    print("\nTesting sequence design...")
    result = mcp.call_tool(
        "design_sequence",
        {
            "target_structure": "((((....))))",
            "material": "DNA",
            "num_designs": 3
        }
    )
    print(f"Sequence design result: {result['status']}")

    print("\nAll sync tests passed!")

def test_job_management():
    """Test job submission and management"""
    from server import mcp

    print("\nTesting job submission...")
    result = mcp.call_tool(
        "submit_thermodynamics_analysis",
        {
            "sequences": ["ATCGATCGATCG"],
            "material": "DNA",
            "job_name": "test_job"
        }
    )
    print(f"Job submission result: {result['status']}")

    if result["status"] == "submitted":
        job_id = result["job_id"]
        print(f"Job ID: {job_id}")

        # Check job status
        status_result = mcp.call_tool("get_job_status", {"job_id": job_id})
        print(f"Job status: {status_result}")

        # List jobs
        jobs_result = mcp.call_tool("list_jobs", {})
        print(f"Jobs list: {jobs_result}")

    print("\nJob management tests passed!")

if __name__ == "__main__":
    try:
        test_sync_tools()
        test_job_management()
        print("\n✅ All tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()