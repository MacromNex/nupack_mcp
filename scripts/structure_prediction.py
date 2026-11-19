#!/usr/bin/env python3
"""
Script: structure_prediction.py
Description: Predict secondary structure of nucleic acid sequences

Original Use Case: examples/use_case_2_structure_prediction.py
Dependencies Removed: None (already self-contained)

Usage:
    python scripts/structure_prediction.py --input <sequence_file> --output <output_file>
    python scripts/structure_prediction.py --sequence <sequence> --output <output_file>

Example:
    python scripts/structure_prediction.py --sequence GGCCAATTCCGG --output results/structure.json
"""

# ==============================================================================
# Minimal Imports (only essential packages)
# ==============================================================================
import argparse
from pathlib import Path
from typing import Union, Optional, Dict, Any, List, Tuple
import json
import numpy as np

from lib import nupack_engine as engine
from lib.config_utils import flatten_config

# ==============================================================================
# Configuration
# ==============================================================================


def _read_single_sequence(path: Union[str, Path]) -> str:
    """Read exactly one non-empty sequence line.

    The batch-oriented examples use multi-line files.  Silently concatenating
    those lines into one sequence produces a valid but semantically wrong
    structure prediction, so reject them and direct callers to the batch tool.
    """
    lines = [
        line.strip()
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    if len(lines) != 1:
        raise ValueError(
            "Structure prediction input file must contain exactly one "
            "non-empty sequence line; use submit_batch_nucleic_acid_analysis "
            "for multiple sequences."
        )
    return lines[0]


DEFAULT_CONFIG = {
    "material": "RNA",
    "temperature": 37.0,
    "energy_gap": 5.0,  # kcal/mol
    "max_suboptimal": 10,
    "probability_threshold": 0.5
}

# ==============================================================================
# Core Classes
# ==============================================================================
class StructurePrediction:
    """Structure prediction for nucleic acid sequences"""
    def __init__(self, sequence: str, material: str = "RNA", temperature: float = 37.0):
        self.sequence = sequence.upper()
        self.material = material
        self.temperature = temperature
        self.length = len(sequence)

class PredictedStructure:
    """Container for predicted structure data"""
    def __init__(self, sequence: str, structure: str, energy: float):
        self.sequence = sequence
        self.structure = structure
        self.energy = energy
        self.base_pairs = self._extract_base_pairs()

    def _extract_base_pairs(self) -> List[Tuple[int, int]]:
        """Extract base pairs from dot-bracket notation"""
        pairs = []
        stack = []

        for i, char in enumerate(self.structure):
            if char == '(':
                stack.append(i)
            elif char == ')':
                if stack:
                    j = stack.pop()
                    pairs.append((j, i))

        return pairs

# ==============================================================================
# Core Functions
# ==============================================================================
def predict_mfe_structure(sequence: str, material: str = "RNA",
                          temperature: float = 37.0) -> PredictedStructure:
    """Predict the minimum free energy structure with NUPACK mfe()."""
    nupack_model = engine.make_model(material, temperature)
    result = engine.mfe(sequence, nupack_model)
    return PredictedStructure(
        engine.normalize_sequence(sequence, material),
        str(result.structure),
        float(result.energy),
    )


def enumerate_suboptimal_structures(sequence: str, mfe_energy: float,
                                    energy_gap: float = 5.0,
                                    max_structures: int = 10,
                                    material: str = "RNA",
                                    temperature: float = 37.0) -> List[PredictedStructure]:
    """Enumerate structures within ``energy_gap`` of the MFE using NUPACK subopt()."""
    nupack_model = engine.make_model(material, temperature)
    normalized = engine.normalize_sequence(sequence, material)
    results = engine.subopt(normalized, nupack_model, energy_gap)
    structures = [
        PredictedStructure(normalized, str(result.structure), float(result.energy))
        for result in results[:max_structures]
    ]
    return sorted(structures, key=lambda struct: struct.energy)


def calculate_base_pair_probabilities(sequence: str, material: str = "RNA",
                                      temperature: float = 37.0) -> Dict[Tuple[int, int], float]:
    """Equilibrium base-pair probabilities from NUPACK pairs()."""
    nupack_model = engine.make_model(material, temperature)
    return engine.pair_probabilities(sequence, nupack_model, threshold=0.0)


# ==============================================================================
# Main Function (MCP-ready)
# ==============================================================================
def run_structure_prediction(
    sequence: Optional[str] = None,
    input_file: Optional[Union[str, Path]] = None,
    output_file: Optional[Union[str, Path]] = None,
    config: Optional[Dict[str, Any]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Main function for structure prediction.

    Args:
        sequence: DNA/RNA sequence to analyze
        input_file: Path to file with sequence
        output_file: Path to save output (optional)
        config: Configuration dict (uses DEFAULT_CONFIG if not provided)
        **kwargs: Override specific config parameters

    Returns:
        Dict containing:
            - mfe_structure: Minimum free energy structure
            - suboptimal_structures: List of suboptimal structures
            - base_pair_probabilities: Base pairing probabilities
            - output_file: Path to output file (if saved)
            - metadata: Execution metadata

    Example:
        >>> result = run_structure_prediction(
        ...     sequence="GGCCAATTCCGG",
        ...     output_file="structure.json"
        ... )
    """
    # Setup configuration
    config = {**DEFAULT_CONFIG, **flatten_config(config, tool="structure"), **kwargs}

    # Get sequence from input
    if input_file:
        input_file = Path(input_file)
        if not input_file.exists():
            raise FileNotFoundError(f"Input file not found: {input_file}")
        sequence = _read_single_sequence(input_file)

    if not sequence:
        raise ValueError("No sequence provided")

    # Clean sequence
    sequence = sequence.upper().replace(' ', '').replace('\n', '')

    # Predict MFE structure
    mfe = predict_mfe_structure(sequence, config["material"], config["temperature"])

    # Generate suboptimal structures
    suboptimal = enumerate_suboptimal_structures(
        sequence, mfe.energy, config["energy_gap"], config["max_suboptimal"],
        material=config["material"], temperature=config["temperature"]
    )

    # Calculate base pair probabilities
    bp_probabilities = calculate_base_pair_probabilities(
        sequence, config["material"], config["temperature"]
    )

    # Filter high-probability pairs
    high_prob_pairs = {
        pair: prob for pair, prob in bp_probabilities.items()
        if prob >= config["probability_threshold"]
    }

    # Prepare results
    mfe_result = {
        "sequence": mfe.sequence,
        "structure": mfe.structure,
        "energy_kcal_mol": round(mfe.energy, 2),
        "base_pairs": mfe.base_pairs,
        "length": len(mfe.sequence)
    }

    suboptimal_results = [
        {
            "structure": struct.structure,
            "energy_kcal_mol": round(struct.energy, 2),
            "base_pairs": struct.base_pairs
        }
        for struct in suboptimal[:config["max_suboptimal"]]
    ]

    bp_prob_results = [
        {
            "position_i": pair[0],
            "position_j": pair[1],
            "probability": round(prob, 3)
        }
        for pair, prob in sorted(bp_probabilities.items(), key=lambda x: -x[1])
    ]

    # Prepare output data
    output_data = {
        "analysis_type": "structure_prediction",
        "model_parameters": {
            "material": config["material"],
            "temperature": config["temperature"],
            "energy_gap": config["energy_gap"]
        },
        "mfe_structure": mfe_result,
        "suboptimal_structures": suboptimal_results,
        "base_pair_probabilities": bp_prob_results,
        "high_probability_pairs": [
            {"position_i": pair[0], "position_j": pair[1], "probability": round(prob, 3)}
            for pair, prob in sorted(high_prob_pairs.items(), key=lambda x: -x[1])
        ]
    }

    # Save output if requested
    output_path = None
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(output_data, f, indent=2)

    return {
        "mfe_structure": mfe_result,
        "suboptimal_structures": suboptimal_results,
        "base_pair_probabilities": bp_prob_results,
        "high_probability_pairs": list(high_prob_pairs.items()),
        "output_file": str(output_path) if output_path else None,
        "metadata": {
            "sequence_length": len(sequence),
            "config": config
        }
    }

# ==============================================================================
# CLI Interface
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument('--sequence',
                       help='DNA/RNA sequence to analyze')
    parser.add_argument('--input', '-i', '--input-file',
                       help='Input file with sequence')
    parser.add_argument('--output', '-o',
                       help='Output file path')
    parser.add_argument('--material', choices=['DNA', 'RNA'], default='RNA',
                       help='Material type (DNA or RNA)')
    parser.add_argument('--temperature', type=float, default=37.0,
                       help='Temperature in Celsius')
    parser.add_argument('--energy-gap', type=float, default=5.0,
                       help='Energy gap for suboptimal structures (kcal/mol)')
    parser.add_argument('--max-suboptimal', type=int, default=10,
                       help='Maximum number of suboptimal structures')
    parser.add_argument('--probability-threshold', type=float, default=0.5,
                       help='Minimum base-pair probability to report')
    parser.add_argument('--config', '-c',
                       help='Config file (JSON)')

    args = parser.parse_args()

    # Load config if provided
    config = None
    if args.config:
        with open(args.config) as f:
            config = json.load(f)

    # Override config with command line arguments
    kwargs = {}
    if args.material != 'RNA':
        kwargs['material'] = args.material
    if args.temperature != 37.0:
        kwargs['temperature'] = args.temperature
    if args.energy_gap != 5.0:
        kwargs['energy_gap'] = args.energy_gap
    if args.max_suboptimal != 10:
        kwargs['max_suboptimal'] = args.max_suboptimal
    if args.probability_threshold != 0.5:
        kwargs['probability_threshold'] = args.probability_threshold

    # Run prediction
    result = run_structure_prediction(
        sequence=args.sequence,
        input_file=args.input,
        output_file=args.output,
        config=config,
        **kwargs
    )

    print(f"✅ Structure prediction completed")
    print(f"   Sequence length: {result['metadata']['sequence_length']}")
    print(f"   MFE energy: {result['mfe_structure']['energy_kcal_mol']:.2f} kcal/mol")
    if result['output_file']:
        print(f"   Results saved to: {result['output_file']}")

    return result

if __name__ == '__main__':
    main()
