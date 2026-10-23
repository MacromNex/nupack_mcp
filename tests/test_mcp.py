#!/usr/bin/env python3
"""Exercise the FastMCP tools through mcp.call_tool (async in FastMCP 4)."""

import asyncio
import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO / "src"))
sys.path.insert(0, str(_REPO / "scripts"))

from server import mcp  # noqa: E402


def call(name, arguments):
    result = asyncio.run(mcp.call_tool(name, arguments))
    if getattr(result, "is_error", False):
        raise RuntimeError(f"{name} returned an error: {result.content}")
    if getattr(result, "structured_content", None):
        return result.structured_content
    return json.loads(result.content[0].text)


def main() -> int:
    checks = [
        ("analyze_thermodynamics", {"sequences": ["ATCGATCGATCG", "GGCCAATTCCGG"], "material": "DNA", "temperature": 37.0}),
        ("predict_structure", {"sequence": "GGCCAATTCCGG", "material": "RNA", "energy_gap": 3.0}),
        ("design_sequence", {"target_structure": "((((....))))", "material": "DNA", "num_designs": 3}),
    ]
    failures = 0
    for name, arguments in checks:
        try:
            result = call(name, arguments)
            assert result.get("status") == "success", result
            print(f"✅ {name}: success")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"❌ {name}: {type(exc).__name__}: {exc}")

    try:
        submitted = call("submit_thermodynamics_analysis", {"sequences": ["ATCGATCGATCG"], "material": "DNA"})
        assert submitted.get("status") == "submitted", submitted
        job_id = submitted["job_id"]
        for _ in range(20):
            status = call("get_job_status", {"job_id": job_id})
            if status["status"] in ("completed", "failed"):
                break
            asyncio.run(asyncio.sleep(0.5))
        assert status["status"] == "completed", status
        assert call("list_jobs", {})["total"] >= 1
        print(f"✅ job management: {job_id} completed")
    except Exception as exc:  # noqa: BLE001
        failures += 1
        print(f"❌ job management: {type(exc).__name__}: {exc}")

    print(f"🏁 {'All' if not failures else failures} MCP checks {'passed' if not failures else 'failed'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
