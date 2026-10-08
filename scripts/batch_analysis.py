#!/usr/bin/env python3
"""
Script: batch_analysis.py
Description: Run a NUPACK MCP analysis over many input files in one job.

The MCP batch tool submits a single job, so this runner walks every input
file and every requested analysis, recording per-file results (and per-file
errors) into one combined JSON document.

Usage:
    python scripts/batch_analysis.py --input-files a.txt b.txt \
        --analysis-type thermodynamics --output results/batch.json
"""

import argparse
import json
import traceback
from pathlib import Path
from typing import Any, Dict, List

from thermodynamic_analysis import run_thermodynamic_analysis
from structure_prediction import run_structure_prediction
from sequence_design import run_sequence_design
from complex_equilibrium import run_complex_equilibrium
from energy_evaluation import run_energy_evaluation

# Each analysis maps to the run_* entry point that accepts the script's
# --input argument (a file whose contents match that analysis' inputs).
ANALYSES = {
    "thermodynamics": run_thermodynamic_analysis,
    "structure": run_structure_prediction,
    "design": run_sequence_design,
    "equilibrium": run_complex_equilibrium,
    "energy": run_energy_evaluation,
}


def run_batch(
    input_files: List[str],
    analysis_type: str = "thermodynamics",
    material: str = "DNA",
    temperature: float = 37.0,
    output_file: Any = None,
) -> Dict[str, Any]:
    """Run one analysis over every input file, collecting all results."""
    if not input_files:
        raise ValueError("No input files provided")

    if analysis_type == "all":
        selected = list(ANALYSES)
    elif analysis_type in ANALYSES:
        selected = [analysis_type]
    else:
        raise ValueError(
            f"Invalid analysis type: {analysis_type!r}. "
            f"Expected one of {sorted(ANALYSES) + ['all']}"
        )

    results: List[Dict[str, Any]] = []
    failures = 0

    for file_name in input_files:
        for analysis in selected:
            entry: Dict[str, Any] = {"input_file": str(file_name), "analysis": analysis}
            try:
                entry["result"] = ANALYSES[analysis](
                    input_file=file_name,
                    material=material,
                    temperature=temperature,
                )
                entry["status"] = "success"
            except Exception as exc:  # keep processing the remaining files
                failures += 1
                entry["status"] = "error"
                entry["error"] = f"{type(exc).__name__}: {exc}"
                entry["traceback"] = traceback.format_exc()
            results.append(entry)

    report = {
        "analysis_type": analysis_type,
        "material": material,
        "temperature": temperature,
        "num_input_files": len(input_files),
        "analyses_per_file": selected,
        "num_analyses": len(results),
        "num_failed": failures,
        "results": results,
    }

    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(report, f, indent=2, default=str)
        report["output_file"] = str(output_path)

    return report


def main():
    parser = argparse.ArgumentParser(description="Batch NUPACK MCP analysis")
    parser.add_argument("--input-files", "-i", nargs="+", required=True,
                        help="Input files to process")
    parser.add_argument("--analysis-type", default="thermodynamics",
                        choices=sorted(ANALYSES) + ["all"],
                        help="Analysis to run for every input file")
    parser.add_argument("--material", default="DNA", choices=["DNA", "RNA"])
    parser.add_argument("--temperature", type=float, default=37.0)
    parser.add_argument("--output", "-o", help="Output JSON file path")
    args = parser.parse_args()

    report = run_batch(
        input_files=args.input_files,
        analysis_type=args.analysis_type,
        material=args.material,
        temperature=args.temperature,
        output_file=args.output,
    )

    print(f"Batch {report['analysis_type']} analysis completed")
    print(f"   Input files: {report['num_input_files']}")
    print(f"   Analyses run: {report['num_analyses']} (failed: {report['num_failed']})")
    if args.output:
        print(f"   Results saved to: {args.output}")


if __name__ == "__main__":
    main()
