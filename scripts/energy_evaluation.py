#!/usr/bin/env python3
"""
Script: energy_evaluation.py
Description: Evaluate energy landscape and properties of nucleic acid structures

Original Use Case: examples/use_case_5_energy_evaluation.py
Dependencies Removed: None (already self-contained)

Usage:
    python scripts/energy_evaluation.py --input <sequence_file> --output <output_file>
    python scripts/energy_evaluation.py --sequence <sequence> --structure <structure> --output <output_file>

Example:
    python scripts/energy_evaluation.py --sequence GGCCAATTCCGG --structure "((((....))))" --output results/energy.json
"""

# ==============================================================================
# Minimal Imports (only essential packages)
# ==============================================================================
import argparse
from pathlib import Path
from typing import Union, Optional, Dict, Any, List, Tuple
import json
import numpy as np
import pandas as pd

from lib import nupack_engine as engine
from lib.config_utils import flatten_config

# ==============================================================================
# Configuration
# ==============================================================================
DEFAULT_CONFIG = {
    "material": "RNA",
    "temperature": 37.0,
    "parameter_file": None,
    "landscape_analysis": False,
    "landscape_size": 20,
    "sensitivity_analysis": False,
    "temperature_analysis": False,
    "temp_range": [25, 80, 5]
}

# ==============================================================================
# Core Classes
# ==============================================================================
class EnergyModel:
    """Energy model for nucleic acid structures"""
    def __init__(self, material: str = "RNA", temperature: float = 37.0, parameter_file: str = None):
        self.material = material
        self.temperature = temperature
        self.parameter_file = parameter_file
        self.parameters = self._load_parameters()

    def _load_parameters(self) -> Dict[str, float]:
        """Load thermodynamic parameters"""
        if self.parameter_file and Path(self.parameter_file).exists():
            try:
                with open(self.parameter_file) as f:
                    return json.load(f)
            except:
                pass

        # Default mock parameters
        return {
            "stack_energy_gc": -3.0,
            "stack_energy_au": -1.5,
            "loop_penalty": 4.2,
            "terminal_penalty": 0.8,
            "mismatch_penalty": 2.5
        }

class StructureEnergy:
    """Container for structure energy evaluation"""
    def __init__(self, sequence: str, structure: str, energy: float):
        self.sequence = sequence
        self.structure = structure
        self.energy = energy
        self.base_pairs = self._extract_base_pairs()
        self.energy_components = self._decompose_energy()

    def _extract_base_pairs(self) -> List[Tuple[int, int]]:
        """Extract base pairs from structure"""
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

    def _decompose_energy(self) -> Dict[str, float]:
        """Decompose energy into components"""
        # Mock energy decomposition
        stack_energy = len(self.base_pairs) * -2.0
        loop_energy = self.structure.count('.') * 0.5
        terminal_energy = 0.8 if self.base_pairs else 0.0

        return {
            "stack_energy": stack_energy,
            "loop_energy": loop_energy,
            "terminal_energy": terminal_energy,
            "total_energy": stack_energy + loop_energy + terminal_energy
        }

# ==============================================================================
# Core Functions
# ==============================================================================
def calculate_structure_energy(sequence: str, structure: str, model: EnergyModel) -> StructureEnergy:
    """Free energy of a sequence/structure pair from NUPACK structure_energy()."""
    nupack_model = engine.make_model(model.material, model.temperature, model.parameter_file)
    result = engine.structure_energy(sequence, structure, nupack_model)
    total = result["energy"]

    # NUPACK exposes a stacking-energy breakdown for the MFE structure.
    stack_energy = 0.0
    if str(result["mfe_structure"]) == structure:
        mfe_result = engine.mfe(sequence, nupack_model)
        stack_energy = float(getattr(mfe_result, "stack_energy", 0.0) or 0.0)

    evaluated = StructureEnergy(sequence, structure, total)
    evaluated.energy_components = {
        "stack_energy": stack_energy,
        "loop_energy": total - stack_energy,
        "terminal_energy": 0.0,
        "total_energy": total,
    }
    return evaluated


def generate_energy_landscape(sequence: str, model: EnergyModel,
                              num_structures: int = 20) -> List[StructureEnergy]:
    """Energy landscape from NUPACK suboptimal structures."""
    nupack_model = engine.make_model(model.material, model.temperature, model.parameter_file)
    suboptimal = engine.subopt(sequence, nupack_model, energy_gap=max(1.0, float(num_structures)))

    structures = []
    seen = set()
    for result in suboptimal:
        structure = str(result.structure)
        if structure in seen:
            continue
        seen.add(structure)
        structures.append(calculate_structure_energy(sequence, structure, model))
        if len(structures) >= num_structures:
            break
    return sorted(structures, key=lambda struct: struct.energy)


def predict_mfe_structure(sequence: str, material: str = "RNA",
                          temperature: float = 37.0) -> str:
    """Minimum free energy structure from NUPACK mfe()."""
    nupack_model = engine.make_model(material, temperature)
    return str(engine.mfe(sequence, nupack_model).structure)


def generate_alternative_structure(sequence: str, base_structure: str, variant: int) -> str:
    """Return the ``variant``-th NUPACK suboptimal structure."""
    nupack_model = engine.make_model("DNA", 37.0)
    suboptimal = engine.subopt(sequence, nupack_model, energy_gap=100.0)
    if variant < len(suboptimal):
        return str(suboptimal[variant].structure)
    return base_structure


def perform_sensitivity_analysis(sequence: str, structure: str,
                                 base_model: EnergyModel) -> Dict[str, Any]:
    """Sensitivity of the structure free energy to Na+ concentration (M)."""
    base_energy = calculate_structure_energy(sequence, structure, base_model)
    sensitivities: Dict[str, Any] = {}

    variations = [-0.1, 0.1]
    param_sensitivity = []
    base_sodium = 1.0
    for delta in variations:
        sodium = max(0.01, base_sodium + delta)
        try:
            nupack_model = engine.make_model(
                base_model.material, base_model.temperature, base_model.parameter_file,
                sodium=sodium,
            )
            energy = engine.structure_energy(sequence, structure, nupack_model)["energy"]
            energy_change = energy - base_energy.energy
            param_sensitivity.append({
                "parameter_change": delta,
                "energy_change": energy_change,
                "sensitivity": energy_change / delta if delta else 0.0,
            })
        except RuntimeError as exc:
            # rna99/rna99-nupack3 have a fixed 1.0 M sodium reference and
            # cannot evaluate 0.9/1.1 M perturbations. Keep the rest of the
            # energy analysis usable and report the unsupported perturbation.
            param_sensitivity.append({
                "parameter_change": delta,
                "status": "unsupported",
                "error": str(exc),
            })

    sensitivities["sodium_M"] = param_sensitivity
    return sensitivities


def analyze_temperature_dependence(sequence: str, structure: str,
                                 temp_range: List[int] = [25, 80, 5]) -> pd.DataFrame:
    """Analyze energy temperature dependence"""
    temperatures = np.arange(*temp_range)
    results = []

    for temp in temperatures:
        model = EnergyModel(temperature=temp)
        energy = calculate_structure_energy(sequence, structure, model)

        results.append({
            'temperature': temp,
            'energy': energy.energy,
            'stack_energy': energy.energy_components['stack_energy'],
            'loop_energy': energy.energy_components['loop_energy'],
            'terminal_energy': energy.energy_components['terminal_energy']
        })

    return pd.DataFrame(results)

# ==============================================================================
# Main Function (MCP-ready)
# ==============================================================================
def run_energy_evaluation(
    sequence: Optional[str] = None,
    structure: Optional[str] = None,
    input_file: Optional[Union[str, Path]] = None,
    output_file: Optional[Union[str, Path]] = None,
    config: Optional[Dict[str, Any]] = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Main function for energy evaluation.

    Args:
        sequence: DNA/RNA sequence
        structure: Secondary structure in dot-bracket notation
        input_file: Path to file with sequence and structure
        output_file: Path to save output (optional)
        config: Configuration dict (uses DEFAULT_CONFIG if not provided)
        **kwargs: Override specific config parameters

    Returns:
        Dict containing:
            - structure_energy: Energy evaluation for given structure
            - landscape_analysis: Energy landscape (if enabled)
            - sensitivity_analysis: Parameter sensitivity (if enabled)
            - temperature_analysis: Temperature dependence
            - output_file: Path to output file (if saved)
            - metadata: Execution metadata

    Example:
        >>> result = run_energy_evaluation(
        ...     sequence="GGCCAATTCCGG",
        ...     structure="((((....))))",
        ...     output_file="energy.json"
        ... )
    """
    # Setup configuration
    config = {**DEFAULT_CONFIG, **flatten_config(config, tool="energy"), **kwargs}

    # Get sequence and structure from input
    if input_file:
        input_file = Path(input_file)
        if not input_file.exists():
            raise FileNotFoundError(f"Input file not found: {input_file}")

        with open(input_file) as f:
            lines = [line.strip() for line in f if line.strip()]
            if len(lines) >= 1:
                sequence = lines[0]
            if len(lines) >= 2:
                structure = lines[1]

    if not sequence:
        raise ValueError("No sequence provided")

    if not structure:
        # Predict structure if not provided
        structure = predict_mfe_structure(sequence, config["material"], config["temperature"])

    # Validate inputs
    if len(sequence) != len(structure):
        raise ValueError("Sequence and structure must have same length")

    # Initialize energy model
    model = EnergyModel(
        material=config["material"],
        temperature=config["temperature"],
        parameter_file=config["parameter_file"]
    )

    # Calculate structure energy
    structure_energy = calculate_structure_energy(sequence, structure, model)

    # Energy landscape analysis
    landscape_results = None
    if config["landscape_analysis"]:
        landscape = generate_energy_landscape(sequence, model, config["landscape_size"])
        landscape_results = [
            {
                "structure": s.structure,
                "energy": round(s.energy, 2),
                "energy_components": {k: round(v, 2) for k, v in s.energy_components.items()}
            }
            for s in landscape
        ]

    # Sensitivity analysis
    sensitivity_results = None
    if config["sensitivity_analysis"]:
        sensitivity_results = perform_sensitivity_analysis(sequence, structure, model)

    # Temperature analysis (opt-in)
    temp_analysis = None
    if config["temperature_analysis"]:
        temp_analysis = analyze_temperature_dependence(sequence, structure, config["temp_range"])

    # Prepare structure energy result
    energy_result = {
        "sequence": structure_energy.sequence,
        "structure": structure_energy.structure,
        "total_energy_kcal_mol": round(structure_energy.energy, 2),
        "energy_components": {k: round(v, 2) for k, v in structure_energy.energy_components.items()},
        "base_pairs": structure_energy.base_pairs,
        "length": len(sequence)
    }

    # Prepare output data
    output_data = {
        "analysis_type": "energy_evaluation",
        "model_parameters": {
            "material": config["material"],
            "temperature": config["temperature"],
            "parameter_file": config["parameter_file"]
        },
        "structure_energy": energy_result
    }
    if temp_analysis is not None:
        output_data["temperature_analysis"] = temp_analysis.to_dict('records')

    if landscape_results:
        output_data["landscape_analysis"] = {
            "structures": landscape_results,
            "statistics": {
                "mean_energy": np.mean([s["energy"] for s in landscape_results]),
                "min_energy": min([s["energy"] for s in landscape_results]),
                "max_energy": max([s["energy"] for s in landscape_results]),
                "energy_range": max([s["energy"] for s in landscape_results]) - min([s["energy"] for s in landscape_results])
            }
        }

    if sensitivity_results:
        output_data["sensitivity_analysis"] = sensitivity_results

    # Save output if requested
    output_path = None
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(output_data, f, indent=2)

    return {
        "structure_energy": energy_result,
        "landscape_analysis": landscape_results,
        "sensitivity_analysis": sensitivity_results,
        "temperature_analysis": temp_analysis.to_dict('records') if temp_analysis is not None else None,
        "output_file": str(output_path) if output_path else None,
        "metadata": {
            "sequence_length": len(sequence),
            "num_base_pairs": len(structure_energy.base_pairs),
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
                       help='DNA/RNA sequence')
    parser.add_argument('--structure',
                       help='Structure in dot-bracket notation')
    parser.add_argument('--input', '-i', '--input-file',
                       help='Input file with sequence and structure')
    parser.add_argument('--output', '-o',
                       help='Output file path')
    parser.add_argument('--material', choices=['DNA', 'RNA'], default='RNA',
                       help='Material type (DNA or RNA)')
    parser.add_argument('--temperature', type=float, default=37.0,
                       help='Temperature in Celsius')
    parser.add_argument('--parameter-file',
                       help='Parameter file to use')
    parser.add_argument('--landscape', action='store_true',
                       help='Perform energy landscape analysis')
    parser.add_argument('--sensitivity', action='store_true',
                       help='Perform parameter sensitivity analysis')
    parser.add_argument('--temperature-analysis', action='store_true',
                       help='Perform temperature dependence analysis')
    parser.add_argument('--landscape-size', type=int, default=20,
                       help='Number of structures in the energy landscape')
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
    if args.parameter_file:
        kwargs['parameter_file'] = args.parameter_file
    if args.landscape:
        kwargs['landscape_analysis'] = True
    if args.sensitivity:
        kwargs['sensitivity_analysis'] = True
    if args.temperature_analysis:
        kwargs['temperature_analysis'] = True
    if args.landscape_size != 20:
        kwargs['landscape_size'] = args.landscape_size

    # Run evaluation
    result = run_energy_evaluation(
        sequence=args.sequence,
        structure=args.structure,
        input_file=args.input,
        output_file=args.output,
        config=config,
        **kwargs
    )

    print(f"✅ Energy evaluation completed")
    print(f"   Sequence length: {result['metadata']['sequence_length']}")
    print(f"   Base pairs: {result['metadata']['num_base_pairs']}")
    print(f"   Total energy: {result['structure_energy']['total_energy_kcal_mol']:.2f} kcal/mol")
    if result['output_file']:
        print(f"   Results saved to: {result['output_file']}")

    return result

if __name__ == '__main__':
    main()
