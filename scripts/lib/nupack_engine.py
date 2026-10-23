"""Thin wrappers around the real NUPACK 4 API.

Every helper here calls the installed ``nupack`` package.  If NUPACK is not
installed the import fails loudly instead of silently falling back to an
approximation, so callers can never mistake a heuristic for a NUPACK result.

Install NUPACK 4 with ``bash quick_setup.sh`` (see README "Installing
NUPACK 4").
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

try:  # pragma: no cover - exercised by the environment check
    import nupack
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "NUPACK 4 is required. Register at https://www.nupack.org/downloads, "
        "then run `bash quick_setup.sh` (or `pip install nupack -f <dir>`)."
    ) from exc


#: NUPACK 4 parameter-set names understood by ``nupack.Model(material=...)``.
PARAMETER_SETS = {
    "dna04",
    "rna06",
    "rna95",
    "rna99",
    "dna04-nupack3",
    "rna95-nupack3",
    "rna99-nupack3",
}

_MATERIAL_ALIASES = {
    "DNA": "dna04",
    "RNA": "rna06",
    "D": "dna04",
    "R": "rna06",
}


def resolve_material(material: Optional[str] = None,
                     parameter_file: Optional[Any] = None) -> str:
    """Map the project's DNA/RNA switch (or a parameter file) to a NUPACK set."""
    if parameter_file:
        stem = Path(str(parameter_file)).stem
        if stem in PARAMETER_SETS:
            return stem
    name = str(material or "DNA").strip()
    if name in PARAMETER_SETS:
        return name
    return _MATERIAL_ALIASES.get(name.upper(), name.lower())


#: NUPACK 4.1.0.1 ships rna99/rna99-nupack3 tables without the dH entries
#: needed for temperature extrapolation; they only load at exactly 37 C.
_RNA99_SETS = {"rna99", "rna99-nupack3"}


def make_model(material: str = "DNA",
               temperature: float = 37.0,
               parameter_file: Optional[Any] = None,
               sodium: float = 1.0,
               magnesium: float = 0.0) -> "nupack.Model":
    """Build a NUPACK model for the requested material and temperature."""
    material_name = resolve_material(material, parameter_file)
    if material_name in _RNA99_SETS and abs(float(temperature) - 37.0) > 1e-9:
        raise ValueError(
            f"NUPACK 4.1.0.1's {material_name} parameter set only supports "
            f"37.0 C (its table has no dH entries); requested {temperature} C. "
            "Use material rna95/rna06 or run at 37 C."
        )
    return nupack.Model(
        material=material_name,
        celsius=float(temperature),
        sodium=float(sodium),
        magnesium=float(magnesium),
    )


def normalize_sequence(sequence: str, material: str = "DNA") -> str:
    """Uppercase a sequence and use the alphabet of the requested material."""
    seq = "".join(str(sequence).split()).upper()
    if not seq:
        raise ValueError("Empty sequence")
    if resolve_material(material).startswith("dna"):
        return seq.replace("U", "T")
    return seq.replace("T", "U")


def mfe(sequence: str, model: "nupack.Model") -> "nupack.StructureEnergy":
    """Minimum-free-energy structure for a single strand."""
    seq = normalize_sequence(sequence, model.material)
    return nupack.mfe([seq], model=model)[0]


def mfe_complex(sequences: Sequence[str], model: "nupack.Model") -> "nupack.StructureEnergy":
    """Minimum-free-energy structure for a (possibly multi-strand) complex."""
    normalized = [normalize_sequence(seq, model.material) for seq in sequences]
    return nupack.mfe(normalized, model=model)[0]


def pfunc(sequence: str, model: "nupack.Model") -> Tuple[float, float]:
    """Partition function and ensemble free energy (kcal/mol)."""
    seq = normalize_sequence(sequence, model.material)
    partition_function, free_energy = nupack.pfunc([seq], model=model)
    return float(partition_function), float(free_energy)


def subopt(sequence: str, model: "nupack.Model",
           energy_gap: float = 5.0) -> List["nupack.StructureEnergy"]:
    """Suboptimal structures within ``energy_gap`` of the MFE."""
    seq = normalize_sequence(sequence, model.material)
    return list(nupack.subopt([seq], energy_gap=float(energy_gap), model=model))


def structure_energy(sequence: str, structure: str,
                     model: "nupack.Model") -> Dict[str, float]:
    """Free energy of one explicit structure, plus the MFE reference."""
    seq = normalize_sequence(sequence, model.material)
    if len(seq) != len(structure):
        raise ValueError(
            f"Sequence and structure must have same length ({len(seq)} != {len(structure)})"
        )
    energy = float(nupack.structure_energy([seq], structure, model))
    mfe_result = nupack.mfe([seq], model=model)[0]
    return {
        "energy": energy,
        "mfe_structure": str(mfe_result.structure),
        "mfe_energy": float(mfe_result.energy),
        "ensemble_free_energy": pfunc(seq, model)[1],
    }


def pair_probabilities(sequence: str, model: "nupack.Model",
                       threshold: float = 0.0) -> Dict[Tuple[int, int], float]:
    """Equilibrium base-pair probabilities, keyed by 0-based (i, j)."""
    seq = normalize_sequence(sequence, model.material)
    matrix = nupack.pairs([seq], model=model)
    pairs: Dict[Tuple[int, int], float] = {}
    for row, col, value in zip(matrix.rows, matrix.cols, matrix.values):
        probability = float(value)
        if probability > threshold:
            pairs[(int(row), int(col))] = probability
    return pairs


def tube_analysis(sequences: Sequence[str],
                  concentrations: Optional[Sequence[float]] = None,
                  material: str = "DNA",
                  temperature: float = 37.0,
                  max_complex_size: int = 2,
                  name: str = "tube") -> Dict[str, Any]:
    """Solve a tube of strands and return complex concentrations."""
    if not sequences:
        raise ValueError("No strands provided")
    if concentrations is None:
        concentrations = [1e-6] * len(sequences)
    if len(concentrations) != len(sequences):
        raise ValueError("concentrations must match strands")

    model = make_model(material, temperature)
    strands = [
        nupack.Strand(normalize_sequence(seq, model.material), name=f"s{index}")
        for index, seq in enumerate(sequences)
    ]
    tube = nupack.Tube(
        {strand: float(conc) for strand, conc in zip(strands, concentrations)},
        complexes=nupack.SetSpec(max_size=int(max_complex_size)),
        name=name,
    )
    result = nupack.tube_analysis([tube], model=model, compute=["pfunc"])

    complexes = []
    for complex_obj, conc in result.tubes[tube].complex_concentrations.items():
        complexes.append({
            "name": str(getattr(complex_obj, "name", complex_obj)),
            "strands": [str(getattr(strand, "name", strand)) for strand in complex_obj],
            "strand_sequences": [str(strand) for strand in complex_obj],
            "concentration": float(conc),
        })

    return {
        "model": model,
        "tube": tube,
        "complexes": complexes,
        "result": result,
    }


def design_complex(target_structure: str,
                   material: str = "DNA",
                   temperature: float = 37.0,
                   num_designs: int = 1,
                   ) -> List[str]:
    """Design sequences that fold into ``target_structure``.

    NUPACK's design API works on a target complex built from a single
    unconstrained strand (``N<length>`` pattern) with the requested target
    structure.  ``num_designs`` maps to the number of design trials.
    """
    length = len(target_structure)
    if length == 0:
        raise ValueError("Empty target structure")

    model = make_model(material, temperature)
    strand = nupack.TargetStrand([nupack.Domain(f"N{length}", name="target")], name="target")
    target = nupack.TargetComplex([strand], structure=target_structure, name="target")
    design = nupack.design.complex_design([target], model)
    # NUPACK can return duplicate sequences; over-sample so dedupe still fills the request.
    results = design.run(max(1, int(num_designs) * 3))
    sequences: List[str] = []
    for result in results:
        # Result.domains maps the requested pattern (N<length>) to the
        # designed domain, whose string form is the actual sequence.
        sequence = "".join(str(domain) for domain in result.domains.values())
        if sequence and sequence not in sequences:
            sequences.append(sequence)
    return sequences[:num_designs]
