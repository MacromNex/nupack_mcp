#!/usr/bin/env python3
"""Regression test: the batch tool must process every input file."""

import sys
import time
from pathlib import Path

_REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO / "src"))
sys.path.insert(0, str(_REPO / "scripts"))

from server import (
    submit_batch_nucleic_acid_analysis,
    get_job_status,
    get_job_result,
)


def test_batch_processes_all_files():
    inputs = [
        "examples/data/sequences/test_dna.txt",
        "examples/data/sequences/test_rna.txt",
    ]
    print("🧪 Testing batch tool over", len(inputs), "input files")

    submitted = submit_batch_nucleic_acid_analysis(
        input_files=inputs, analysis_type="thermodynamics", material="DNA"
    )
    assert submitted["status"] == "submitted", submitted
    job_id = submitted["job_id"]

    for _ in range(60):
        status = get_job_status(job_id)
        if status["status"] in ("completed", "failed"):
            break
        time.sleep(0.5)
    assert status["status"] == "completed", status

    result = get_job_result(job_id)
    report = result.get("result", result)
    assert report["num_input_files"] == len(inputs), report["num_input_files"]
    assert report["num_analyses"] == len(inputs), report["num_analyses"]
    assert report["num_failed"] == 0, report

    seen = [entry["input_file"] for entry in report["results"]]
    for path in inputs:
        assert path in seen, f"{path} was not analysed (only got {seen})"

    print("✅ All", len(inputs), "input files were analysed")
    return True


if __name__ == "__main__":
    ok = test_batch_processes_all_files()
    print("🎉 batch analysis test passed" if ok else "❌ batch analysis test failed")
    sys.exit(0 if ok else 1)
