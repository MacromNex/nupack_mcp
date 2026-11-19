# NUPACK MCP

> Comprehensive nucleic acid analysis toolkit providing thermodynamic analysis, structure prediction, sequence design, complex equilibrium modeling, and energy evaluation through both local scripts and MCP server integration.

## Table of Contents
- [Overview](#overview)
- [Installation](#installation)
- [Local Usage (Scripts)](#local-usage-scripts)
- [MCP Server Installation](#mcp-server-installation)
- [Using with Claude Code](#using-with-claude-code)
- [Using with Gemini CLI](#using-with-gemini-cli)
- [Available Tools](#available-tools)
- [Examples](#examples)
- [Demo Data](#demo-data)
- [Configuration Files](#configuration-files)
- [Troubleshooting](#troubleshooting)
- [Development](#development)
- [Workflow Examples](#workflow-examples)
- [Technical Details](#technical-details)
- [Repository Analysis](#repository-analysis)
- [Verified Examples](#verified-examples)
- [Use Cases](#use-cases)
- [Development Notes](#development-notes)
- [Dependencies](#dependencies)
- [Error Handling](#error-handling)
- [Performance Considerations](#performance-considerations)
- [Future Extensions](#future-extensions)
- [References](#references)
- [License](#license)
- [Credits](#credits)

## Overview

The NUPACK MCP provides a comprehensive suite of tools for nucleic acid computational biology, including thermodynamic analysis, secondary structure prediction, sequence design, complex equilibrium modeling, and energy evaluation. This toolkit offers both standalone Python scripts for local use and an integrated MCP server for seamless integration with Claude Code and other MCP clients.

> **Implementation status — read this first**
>
> The scripts under `scripts/` call the real **NUPACK 4** API
> (`Model`, `Strand`, `Complex`, `Tube`, `mfe`, `pfunc`, `subopt`, `pairs`,
> `structure_energy`, `tube_analysis`, `complex_design`). They do **not**
> contain a numpy/pandas approximation fallback: if `nupack` cannot be
> imported the scripts fail with an explicit error.
>
> `nupack` is **not bundled and not on PyPI**. Each fresh checkout must
> install NUPACK 4 (free for non-commercial academic use) — see
> [Installing NUPACK 4](#installing-nupack-4-required-for-real-results).
> This workspace uses **NUPACK 4.1.0.1** in `./env` (Python 3.10).
>
> The five `examples/use_case_*.py` demos are still the older standalone
> implementations and are pending migration; prefer `scripts/` and the MCP
> tools for NUPACK-backed results.

### Features
- **Thermodynamic Analysis**: Calculate partition functions, free energies, and temperature dependencies
- **Structure Prediction**: Predict secondary structures using minimum free energy approaches
- **Sequence Design**: Design sequences that fold into target secondary structures
- **Complex Equilibrium**: Analyze multi-strand nucleic acid systems and competitive binding
- **Energy Evaluation**: Detailed energy landscape analysis and parameter sensitivity studies
- **Dual APIs**: Both synchronous (quick analysis) and asynchronous (long-running tasks) APIs
- **Batch Processing**: Process multiple sequences or files efficiently
- **Job Management**: Full job lifecycle management for background processing

### Directory Structure
```
./
├── README.md               # This file
├── env/                    # Conda environment
├── src/
│   ├── server.py           # MCP server
│   └── jobs/               # Job management system
├── scripts/
│   ├── thermodynamic_analysis.py    # Thermodynamic analysis
│   ├── structure_prediction.py      # Structure prediction
│   ├── sequence_design.py          # Sequence design
│   ├── complex_equilibrium.py      # Complex equilibrium
│   ├── energy_evaluation.py        # Energy evaluation
│   └── lib/                        # Shared utilities
├── examples/
│   └── data/               # Demo data
│       ├── sequences/      # Test DNA/RNA sequences
│       ├── structures/     # Test secondary structures
│       └── parameters/     # Thermodynamic parameters
├── configs/                # Configuration files
└── reports/                # Setup and integration reports
```

---

## Installation

### Prerequisites
- Conda or Mamba (mamba recommended for faster installation)
- Python 3.10+

### Quick Setup

The easiest way to set up the environment is using the provided setup script:

```bash
cd nupack_mcp
bash quick_setup.sh
```

This creates the environment and installs the scientific computing and MCP
dependencies.

### Installing NUPACK 4 (required for real results)

NUPACK 4 is **not on PyPI** and is **not redistributed by this repository**.
It is free for non-commercial academic use under its own licence.

1. Register at <https://www.nupack.org/downloads> and accept the licence.
2. Download the **NUPACK 4 archive for Linux**, or obtain a Linux wheel
   (e.g. `nupack-4.1.0.1-cp310-cp310-linux_x86_64.whl`, the version used
   here).
3. Place it next to `quick_setup.sh` as `nupack-4*.zip` / `nupack-4*.whl`
   (or set `NUPACK_ZIP=...` / `NUPACK_WHEEL=...`).
4. Re-run `bash quick_setup.sh` (Python version follows the wheel's
   `cp3XX` tag; this workspace uses 3.10).

`quick_setup.sh` reads the wheel's `cp3XX` tag from the archive, creates `./env`
with the matching Python version, extracts the archive into `repo/` (git-ignored)
and runs `pip install nupack -f <extracted package dir>`.

Without this step the scripts fall back to their built-in approximations and
will **not** produce NUPACK results.

### Manual Installation (Alternative)

If you prefer manual installation:

```bash
# Create conda environment
mamba create -p ./env python=3.10 -y
mamba activate ./env

# Install core scientific computing packages
mamba install -c conda-forge numpy scipy pandas matplotlib seaborn jinja2 -y

# Install MCP dependencies
pip install fastmcp loguru

# Install NUPACK 4 (see 'Installing NUPACK 4' above for how to obtain it)
pip install nupack -f /path/to/nupack-4.x/package
```

---

## Local Usage (Scripts)

You can use the scripts directly without MCP for local processing.

### Available Scripts

| Script | Description | Example |
|--------|-------------|---------|
| `scripts/thermodynamic_analysis.py` | Analyze thermodynamic properties of nucleic acids | See below |
| `scripts/structure_prediction.py` | Predict secondary structure from sequences | See below |
| `scripts/sequence_design.py` | Design sequences for target structures | See below |
| `scripts/complex_equilibrium.py` | Analyze multi-strand complex equilibrium | See below |
| `scripts/energy_evaluation.py` | Evaluate energy landscape and properties | See below |

### Script Examples

#### Thermodynamic Analysis

```bash
# Activate environment
mamba activate ./env

# Run script
python scripts/thermodynamic_analysis.py \
  --sequences ATCGATCGATCG GGCCAATTCCGG \
  --material DNA \
  --temperature 37 \
  --output results/thermo.json
```

**Parameters:**
- `--sequences`: DNA/RNA sequences to analyze (required)
- `--input-file`: File with sequences (one per line)
- `--material`: Nucleic acid type (DNA/RNA, default: DNA)
- `--temperature`: Temperature in Celsius (default: 37.0)
- `--temp-scan`: Perform temperature scan analysis
- `--output`: Output file path (default: results/)

#### Structure Prediction

```bash
python scripts/structure_prediction.py \
  --sequence GGCCAATTCCGG \
  --material RNA \
  --energy-gap 5.0 \
  --output results/structure.json
```

**Parameters:**
- `--sequence`: DNA/RNA sequence to analyze (required)
- `--input-file`: File with sequence
- `--material`: Nucleic acid type (default: RNA)
- `--energy-gap`: Energy gap for suboptimal structures (default: 5.0)
- `--max-suboptimal`: Maximum suboptimal structures (default: 10)

#### Sequence Design

```bash
python scripts/sequence_design.py \
  --target-structure "((((....))))" \
  --material DNA \
  --num-designs 5 \
  --output results/design.json
```

**Parameters:**
- `--target-structure`: Target structure in dot-bracket notation (required)
- `--material`: Nucleic acid type (default: DNA)
- `--num-designs`: Number of designs to generate (default: 5)
- `--gc-content`: Target GC content (0.0-1.0)

#### Complex Equilibrium

```bash
python scripts/complex_equilibrium.py \
  --strands ATCGATCGATCG CGAUCGAUCGAU \
  --concentrations 1e-6 1e-6 \
  --thermal-scan \
  --output results/equilibrium.json
```

**Parameters:**
- `--strands`: List of strand sequences (required)
- `--concentrations`: Initial concentrations in M
- `--material`: Nucleic acid type (default: DNA)
- `--thermal-scan`: Perform temperature scan

#### Energy Evaluation

```bash
python scripts/energy_evaluation.py \
  --sequence GGGGAAAACCCC \
  --structure "((((....))))" \
  --material RNA \
  --landscape \
  --sensitivity \
  --output results/energy.json
```

**Parameters:**
- `--sequence`: DNA/RNA sequence (required)
- `--structure`: Secondary structure in dot-bracket notation (required)
- `--material`: Nucleic acid type (default: RNA)
- `--landscape`: Generate energy landscape
- `--sensitivity`: Perform parameter sensitivity analysis

---

## MCP Server Installation

### Option 1: Using fastmcp (Recommended)

```bash
# Install MCP server for Claude Code
fastmcp install claude-code src/server.py --name NUPACK
```

> `fastmcp install` uses `uv` to create an isolated client environment. If
> `uv` is not installed, use Option 2 below; the `claude mcp add` path uses the
> project environment directly and does not require `uv`.

### Option 2: Manual Installation for Claude Code

```bash
# Add MCP server to Claude Code
claude mcp add NUPACK -- $(pwd)/env/bin/python $(pwd)/src/server.py

# Verify installation
claude mcp list
```

### Option 3: Configure in settings.json

Add to `~/.claude/settings.json`:

```json
{
  "mcpServers": {
    "NUPACK": {
      "command": "/absolute/path/to/nupack_mcp/env/bin/python",
      "args": ["/absolute/path/to/nupack_mcp/src/server.py"]
    }
  }
}
```

---

## Using with Claude Code

After installing the MCP server, you can use it directly in Claude Code.

### Quick Start

```bash
# Start Claude Code
claude
```

### Example Prompts

#### Tool Discovery
```
What tools are available from NUPACK?
```

#### Basic Usage
```
Use analyze_thermodynamics with sequences ["ATCGATCGATCG", "GGCCAATTCCGG"] and material "DNA"
```

#### Structure Analysis
```
Use predict_structure with sequence "GGCCAAUUCCGGAAGGCC" and material "RNA"
```

#### Sequence Design
```
Use design_sequence with target_structure "((((....))))" and material "DNA" and num_designs 3
```

#### Long-Running Tasks (Submit API)
```
Submit a thermodynamics analysis using submit_thermodynamics_analysis with sequences ["ATCGATCGATCG"] and material "DNA"
Then check the job status
```

#### Batch Processing
```
Process these files in batch using submit_batch_nucleic_acid_analysis:
- @examples/data/sequences/test_dna.txt
- @examples/data/sequences/test_rna.txt
```

### Using @ References

In Claude Code, use `@` to reference files and directories:

| Reference | Description |
|-----------|-------------|
| `@examples/data/sequences/test_dna.txt` | Reference DNA test sequences |
| `@examples/data/structures/test_structure.txt` | Reference structure file |
| `@configs/thermodynamic_analysis_config.json` | Reference config file |
| `@results/` | Reference output directory |

---

## Using with Gemini CLI

### Configuration

Add to `~/.gemini/settings.json`:

```json
{
  "mcpServers": {
    "NUPACK": {
      "command": "/absolute/path/to/nupack_mcp/env/bin/python",
      "args": ["/absolute/path/to/nupack_mcp/src/server.py"]
    }
  }
}
```

### Example Prompts

```bash
# Start Gemini CLI
gemini

# Example prompts (same as Claude Code)
> What tools are available?
> Use analyze_thermodynamics with sequences ["ATCGATCGATCG"] and material "DNA"
```

---

## Available Tools

### Quick Operations (Sync API)

These tools return results immediately (< 10 minutes):

| Tool | Description | Parameters |
|------|-------------|------------|
| `analyze_thermodynamics` | Thermodynamic analysis of sequences | `sequences`, `material`, `temperature`, `temp_scan` |
| `predict_structure` | Secondary structure prediction | `sequence`, `material`, `energy_gap`, `max_suboptimal` |
| `design_sequence` | Design sequences for target structures | `target_structure`, `material`, `num_designs`, `gc_content` |
| `analyze_complex_equilibrium` | Multi-strand complex analysis | `strands`, `concentrations`, `material`, `thermal_scan` |
| `evaluate_energy` | Energy landscape evaluation | `sequence`, `structure`, `material`, `landscape`, `sensitivity` |

### Long-Running Tasks (Submit API)

These tools return a job_id for tracking (> 10 minutes):

| Tool | Description | Parameters |
|------|-------------|------------|
| `submit_thermodynamics_analysis` | Background thermodynamics analysis | `sequences`, `material`, `temp_scan`, `job_name` |
| `submit_structure_prediction` | Background structure prediction | `sequence`, `material`, `energy_gap`, `job_name` |
| `submit_sequence_design` | Background sequence design | `target_structure`, `material`, `num_designs`, `job_name` |
| `submit_complex_equilibrium_analysis` | Background complex equilibrium | `strands`, `concentrations`, `thermal_scan`, `job_name` |
| `submit_energy_evaluation` | Background energy evaluation | `sequence`, `structure`, `landscape`, `sensitivity`, `job_name` |
| `submit_batch_nucleic_acid_analysis` | Batch processing multiple files | `input_files`, `analysis_type`, `job_name` |

### Job Management Tools

| Tool | Description |
|------|-------------|
| `get_job_status` | Check job progress |
| `get_job_result` | Get results when completed |
| `get_job_log` | View execution logs |
| `cancel_job` | Cancel running job |
| `list_jobs` | List all jobs |

---

## Examples

### Example 1: DNA Hairpin Analysis

**Goal:** Analyze thermodynamic properties of DNA hairpins

**Using Script:**
```bash
python scripts/thermodynamic_analysis.py \
  --input-file examples/data/sequences/test_dna.txt \
  --material DNA \
  --temperature 37 \
  --output results/hairpin_analysis/
```

**Using MCP (in Claude Code):**
```
Use analyze_thermodynamics to process @examples/data/sequences/test_dna.txt with material "DNA"
```

**Expected Output:**
- Individual sequence thermodynamic properties
- Free energy calculations
- Temperature dependency analysis

### Example 2: RNA Structure Prediction

**Goal:** Predict secondary structures for RNA sequences

**Using Script:**
```bash
python scripts/structure_prediction.py \
  --sequence GGCCAATTCCGG \
  --material RNA \
  --energy-gap 5.0 \
  --output results/structure.json
```

**Using MCP (in Claude Code):**
```
Use predict_structure with sequence "GGCCAATTCCGG" and material "RNA"
```

> `examples/data/sequences/test_rna.txt` contains multiple sequences and is
> intended for the batch analysis tool. The single-sequence script expects
> exactly one non-empty line.

**Expected Output:**
- MFE structures in dot-bracket notation
- Suboptimal structures within energy gap
- Base pair probabilities

### Example 3: Sequence Design for Target Structure

**Goal:** Design DNA sequences that fold into specific structures

**Using Script:**
```bash
python scripts/sequence_design.py \
  --target-structure "((((....))))" \
  --material DNA \
  --num-designs 5 \
  --output results/design.json
```

**Using MCP (in Claude Code):**
```
Use design_sequence with target_structure "((((....))))" and material "DNA" and num_designs 5
```

> `examples/data/structures/test_structure.txt` contains multiple structures
> and is intended for the batch analysis tool.

**Expected Output:**
- Multiple designed sequences
- Design quality scores
- Structure compatibility metrics

### Example 4: Batch Processing

**Goal:** Process multiple files at once

**Using Scripts:**
```bash
for f in examples/data/sequences/*.txt; do
  python scripts/thermodynamic_analysis.py --input-file "$f" --output results/batch/
done
```

**Using MCP (in Claude Code):**
```
Submit batch processing using submit_batch_nucleic_acid_analysis with input_files ["@examples/data/sequences/test_dna.txt", "@examples/data/sequences/test_rna.txt"] and analysis_type "thermodynamics"
```

### Example 5: Energy Landscape Analysis

**Goal:** Detailed energy analysis of RNA structures

**Using Script:**
```bash
python scripts/energy_evaluation.py \
  --sequence GGGGAAAACCCC \
  --structure "((((....))))" \
  --material RNA \
  --landscape \
  --sensitivity \
  --output results/energy_landscape/
```

**Using MCP (in Claude Code):**
```
Use evaluate_energy with sequence "GGGGAAAACCCC" and structure "((((....))))" and material "RNA" and landscape true and sensitivity true
```

---

## Demo Data

The `examples/data/` directory contains sample data for testing:

| File | Description | Use With |
|------|-------------|----------|
| `sequences/test_dna.txt` | Test DNA sequences (4 sequences, 13-27 nt) | thermodynamic_analysis, complex_equilibrium |
| `sequences/test_rna.txt` | Test RNA sequences (4 sequences, 10-18 nt) | structure_prediction, energy_evaluation |
| `structures/test_structure.txt` | Test secondary structures (dot-bracket) | sequence_design, energy_evaluation |
| `parameters/dna04.json` | DNA thermodynamic parameters (Turner 2004) | All DNA analyses (default) |
| `parameters/rna06.json` | RNA thermodynamic parameters (2006 model) | All RNA analyses (default) |
| `parameters/rna95.json` | RNA thermodynamic parameters (1995 model) | Alternative RNA model |
| `parameters/rna99.json` | RNA thermodynamic parameters (Turner 1999) | RNA **at 37 C only** (NUPACK 4.1.0.1 lacks dH) |
| `parameters/*-nupack3.json` | NUPACK 3-compatible variants of the above | Legacy comparisons |

### File Formats

**Input Sequences**: Plain text, one sequence per line
**Structures**: Dot-bracket notation (e.g., `(((...)))`)
**Parameters**: JSON format with NUPACK thermodynamic data
**Output**: JSON format with analysis results

## Configuration Files

The `configs/` directory contains configuration templates:

| Config | Description | Parameters |
|--------|-------------|------------|
| `thermodynamic_analysis_config.json` | Thermodynamic analysis settings | `temperature`, `material`, `temp_range` |
| `structure_prediction_config.json` | Structure prediction settings | `energy_gap`, `max_suboptimal`, `probability_threshold` |
| `sequence_design_config.json` | Sequence design settings | `num_designs`, `gc_content`, `constraints` |
| `complex_equilibrium_config.json` | Complex equilibrium settings | `concentrations`, `thermal_scan`, `stoichiometry_scan` |
| `energy_evaluation_config.json` | Energy evaluation settings | `landscape_analysis`, `sensitivity_analysis`, `temperature_analysis` |
| `default_config.json` | Global default settings | Common parameters across all tools |

### Config Example

```json
{
  "_description": "Thermodynamic analysis configuration",
  "_source": "thermodynamic_analysis.py",
  "model": {
    "material": "DNA",
    "temperature": 37.0,
    "total_concentration": 1e-6
  },
  "analysis": {
    "temp_scan": false,
    "temp_range": [25, 65, 5]
  },
  "output": {
    "format": "json",
    "precision": 3
  }
}
```

---

## Troubleshooting

### Environment Issues

**Problem:** Environment not found
```bash
# Recreate environment
mamba create -p ./env python=3.10 -y
mamba activate ./env
mamba install -c conda-forge numpy scipy pandas matplotlib seaborn jinja2 -y
pip install fastmcp loguru
```

**Problem:** Import errors
```bash
# Verify installation
python -c "from src.server import mcp"
python -c "import numpy, scipy, pandas; print('Dependencies OK')"
```

### MCP Issues

**Problem:** Server not found in Claude Code
```bash
# Check MCP registration
claude mcp list

# Re-add if needed
claude mcp remove NUPACK
claude mcp add NUPACK -- $(pwd)/env/bin/python $(pwd)/src/server.py
```

**Problem:** Tools not working
```bash
# Test server directly
python -c "
from src.server import mcp
print('Server loaded successfully')
"
```

### Job Issues

**Problem:** Job stuck in pending
```bash
# Check job directory
ls -la jobs/

# View job log
tail -50 jobs/*/job.log
```

**Problem:** Job failed
```
Use get_job_log with job_id "your_job_id" and tail 100 to see error details
```

### Script Issues

**Problem:** Script execution fails
```bash
# Check input file format
head -5 examples/data/sequences/test_dna.txt

# Verify script help
python scripts/thermodynamic_analysis.py --help
```

**Problem:** Invalid sequence format
```bash
# Ensure sequences contain only valid nucleotides (A,T,C,G for DNA; A,U,C,G for RNA)
# Check for line breaks, spaces, or invalid characters
```

---

### Additional Issues

#### Issue: `ModuleNotFoundError: No module named 'matplotlib'`
Only occurs in a hand-built environment; `quick_setup.sh` installs matplotlib.
```bash
mamba install -p ./env matplotlib --yes
```

#### Issue: Environment activation fails
Use the environment interpreter directly; activation is not required:
```bash
./env/bin/python scripts/thermodynamic_analysis.py \
  --sequences ATCGATCGATCG \
  --material DNA \
  --output results/thermo.json

# If mamba is installed, this is equivalent:
mamba run -p ./env python scripts/thermodynamic_analysis.py \
  --sequences ATCGATCGATCG \
  --material DNA \
  --output results/thermo.json
```

#### Issue: Parameter file not found
Run from the repository root and check that the file exists:
```bash
ls examples/data/parameters/
python scripts/thermodynamic_analysis.py \
  --sequences ATCGATCGATCG \
  --material DNA \
  --parameter-file examples/data/parameters/dna04.json \
  --output results/thermo.json
```

### Performance Tips

- Short sequences complete in well under a second
- Use `--output` to save results for later analysis
- `rna99` only supports 37 C in NUPACK 4.1.0.1; use `rna06` or `rna95` at other temperatures


## Development

### Running Tests

```bash
# Activate environment
mamba activate ./env

# Test scripts directly (run from the repository root)
python tests/test_mcp_direct.py

# Test MCP integration
python tests/test_real_world_scenarios.py
```

### Starting Dev Server

```bash
# Run MCP server in dev mode
fastmcp dev inspector src/server.py

# Test with MCP inspector
fastmcp dev inspector src/server.py
```

### Adding New Tools

To add a new NUPACK tool:

1. Create script in `scripts/` following existing patterns
2. Add sync tool in `src/server.py`
3. Add submit tool for long operations
4. Create configuration file in `configs/`
5. Add documentation and examples

## Workflow Examples

### Quick Analysis (Sync)
```
Use the analyze_thermodynamics tool with sequences ["ATCGATCGATCG", "GGCCAATTCCGG"] and material "DNA"
```

### Long-Running Prediction (Async)
```
1. Submit: Use submit_structure_prediction with sequence "GGCC"*100 and energy_gap 10.0
   → Returns: {"job_id": "abc123", "status": "submitted"}

2. Check: Use get_job_status with job_id "abc123"
   → Returns: {"status": "running", ...}

3. Get result: Use get_job_result with job_id "abc123"
   → Returns: {"status": "success", "result": {...}}
```

### Batch Processing
```
Use submit_batch_nucleic_acid_analysis with input_files ["file1.txt", "file2.txt", "file3.txt"] and analysis_type "structure"
→ Processes all files in a single job
```

## Technical Details

**Single Environment Approach**: Used because Python 3.10+ was available, which supports all required dependencies. This approach provides:
- Simplified dependency management
- Consistent package versions
- Easier maintenance and deployment

## Repository Analysis

### NUPACK Source Analysis

This repository does **not** vendor the NUPACK source tree. The `repo/`
directory referenced by earlier revisions of this document is not part of the
checkout (it is git-ignored and must be supplied locally).

- **Core Library**: provided by the installed `nupack` Python package, not by a
  checked-in `repo/NUPACK/` tree
- **Parameter Files**: built into the `nupack` package and mirrored for
  reference in `examples/data/parameters/`
- **Dependencies**: scipy>=1.0, numpy>=1.17, pandas>=1.1.0, jinja2>=2.0

### Installation Challenges

NUPACK 4 is now installed from a prebuilt Linux wheel; no C++ build is
required. See [Installing NUPACK 4](#installing-nupack-4-required-for-real-results).

### NUPACK Implementation Strategy

The scripts call NUPACK 4 directly:
- `pfunc`, `mfe`, `subopt`, `pairs`, `structure_energy`, `tube_analysis`, `design`
- Results are NUPACK free energies and structures, not approximations
- Workflow examples exercise the same code paths as the MCP tools

## Verified Examples

These examples have been tested and verified to work with the current environment setup:

### Example 1: Thermodynamic Analysis
```bash
# Activate environment (use mamba if available, otherwise conda)
mamba activate ./env  # or: conda activate ./env

# Run thermodynamic analysis with temperature scan
mamba run -p ./env python examples/use_case_1_thermodynamics.py \
  --sequences ATCGATCGATCG GGCCAATTCCGG \
  --material DNA \
  --temperature 37 \
  --parameter-file examples/data/parameters/dna04.json \
  --temp-scan \
  --output results/thermodynamics_output.json

# Expected output: results/thermodynamics_output.json with temperature-dependent free energies
# Execution time: ~0.5 seconds
```

### Example 2: Structure Prediction
```bash
# Activate environment
mamba activate ./env

# Run structure prediction with suboptimal analysis
mamba run -p ./env python examples/use_case_2_structure_prediction.py \
  --sequence GGCCAATTCCGG \
  --material RNA \
  --temperature 37 \
  --energy-gap 2.0 \
  --output results/structure_output.json

# Expected output: MFE structure ((((....))) with base pair probabilities
# Execution time: ~0.5 seconds
```

### Example 3: Sequence Design
```bash
# Activate environment
mamba activate ./env

# Run sequence design for target structure
mamba run -p ./env python examples/use_case_3_sequence_design.py \
  --target-structure "((((....))))" \
  --material DNA \
  --temperature 37 \
  --num-designs 3 \
  --output results/design_output.json

# Expected output: 3 designed sequences that fold into target structure
# Execution time: ~0.5 seconds
```

### Example 4: Complex Equilibrium
```bash
# Activate environment
mamba activate ./env

# Run complex equilibrium analysis
mamba run -p ./env python examples/use_case_4_complex_equilibrium.py \
  --strands ATCGATCGATCG CGAUCGAUCGAU \
  --concentrations 1e-6 1e-6 \
  --material DNA \
  --temperature 37 \
  --thermal-scan \
  --output results/equilibrium_output.json

# Expected output: Complex formation analysis with thermal stability data
# Execution time: ~0.8 seconds
```

### Example 5: Energy Evaluation
```bash
# Activate environment
mamba activate ./env

# Run energy evaluation with landscape analysis
mamba run -p ./env python examples/use_case_5_energy_evaluation.py \
  --sequence GGGGAAAACCCC \
  --structure "((((....))))" \
  --material RNA \
  --temperature 37 \
  --parameter-file examples/data/parameters/rna99.json \
  --landscape \
  --sensitivity \
  --output results/energy_output.json

# Expected output: Detailed energy breakdown and landscape analysis
# Execution time: ~0.5 seconds
```

## Use Cases

### 1. Thermodynamic Analysis (`use_case_1_thermodynamics.py`)

**Purpose**: Calculate thermodynamic properties of nucleic acid sequences

**Features**:
- Partition function calculation
- Free energy evaluation
- Temperature scanning (25-65°C)
- Complex concentration analysis
- Material support (DNA/RNA)

**Key Parameters**:
- `--sequences`: DNA/RNA sequences to analyze
- `--material`: DNA or RNA
- `--temperature`: Temperature in Celsius
- `--temp-scan`: Enable temperature scanning
- `--output`: Save results to JSON file

### 2. Structure Prediction (`use_case_2_structure_prediction.py`)

**Purpose**: Predict secondary structures and analyze structural ensembles

**Features**:
- NUPACK MFE structure prediction
- NUPACK suboptimal structure enumeration
- NUPACK base-pair probability matrix
- Ensemble free energy

**Key Parameters**:
- `--sequence`: Single sequence to analyze
- `--input-file`: File containing one sequence
- `--energy-gap`: Energy gap for suboptimal structures (kcal/mol)
- `--max-suboptimal`: Maximum number of suboptimal structures
- `--probability-threshold`: Minimum pair probability to report

### 3. Sequence Design (`use_case_3_sequence_design.py`)

**Purpose**: Design sequences for target secondary structures

**Features**:
- NUPACK target-structure design
- GC-content targeting
- Fixed-base / forbidden-substring constraints
- Ensemble-defect scoring

**Key Parameters**:
- `--target-structure`: Target structure in dot-bracket notation
- `--num-designs`: Number of designs
- `--gc-content`: Target GC fraction (0.0-1.0)
- `--constraints`: Constraint JSON file/string or an N-pattern

### 4. Complex Equilibrium (`use_case_4_complex_equilibrium.py`)

**Purpose**: Analyze equilibrium in multi-strand nucleic acid systems

**Features**:
- Multi-strand complex analysis
- Competitive binding studies
- Thermal stability analysis
- Stoichiometric ratio scan
- NUPACK complex distribution calculation

**Key Parameters**:
- `--strands`: Multiple strand sequences
- `--input-file`: File with one strand per line
- `--concentrations`: Initial concentrations (M)
- `--thermal-scan`: Enable thermal stability analysis
- `--stoichiometry-scan`: Enable stoichiometric ratio analysis
- `--max-complex-size`: Maximum number of strands per complex

### 5. Energy Evaluation (`use_case_5_energy_evaluation.py`)

**Purpose**: Evaluate and analyze structure energies

**Features**:
- NUPACK structure energy calculation
- Energy landscape analysis (suboptimal structures)
- Na+ sensitivity analysis
- Structural decomposition

**Key Parameters**:
- `--sequence`: Sequence to analyze
- `--structure`: Structure in dot-bracket notation
- `--input-file`: File with sequence then structure
- `--landscape`: Enable energy landscape scanning
- `--landscape-size`: Number of structures in the landscape
- `--sensitivity`: Enable Na+ sensitivity analysis
- `--temperature-analysis`: Enable temperature dependence analysis

## Development Notes

### NUPACK Implementation Details

The scripts call the installed NUPACK 4 API:

1. **Thermodynamic Models**: NUPACK `pfunc` + `tube_analysis`
2. **Structure Prediction**: NUPACK `mfe` + `subopt` + `pairs`
3. **Sequence Design**: NUPACK `design.complex_design`
4. **Energy Calculations**: NUPACK `structure_energy`
5. **Statistical Analysis**: NUPACK ensemble averages and pair probabilities

### API Patterns

Key NUPACK calls:

```python
import nupack

model = nupack.Model(material='rna06', celsius=37.0)
pfunc, free_energy = nupack.pfunc(['GGGAAACCC'], model=model)
mfe = nupack.mfe(['GGGAAACCC'], model=model)[0]
print(mfe.structure, mfe.energy)
```

### Parameter Usage

Demo parameter files are actual NUPACK thermodynamic parameters:
- Loaded from JSON format
- Used in energy calculations
- Support both DNA and RNA materials
- Temperature-dependent scaling

## Dependencies

### Core Dependencies
- `numpy>=1.17.0`: Numerical computations
- `scipy>=1.0.0`: Scientific computing
- `pandas>=1.1.0`: Data analysis and manipulation
- `matplotlib>=3.0.0`: Plotting and visualization
- `seaborn>=0.11.0`: Statistical data visualization

### Development Dependencies
- `fastmcp`: MCP server framework
- `jinja2>=2.0`: Template engine
- `argparse`: Command line argument parsing
- `pathlib`: Path manipulation utilities

## Error Handling

The examples include comprehensive error handling for:
- Invalid sequence formats
- Missing parameter files
- Incorrect structure notation
- Temperature range validation
- File I/O operations

## Performance Considerations

The MCP wrappers are optimized for:
- Fast computation suitable for development/testing
- Realistic parameter ranges
- Memory-efficient matrix operations
- Scalable to medium-sized problems

## Future Extensions

Potential areas for extending the MCP server:
1. Integration with actual NUPACK compilation
2. Advanced visualization capabilities
3. Machine learning-based predictions
4. High-throughput batch processing
5. Web-based interface integration

## References

- NUPACK: Nucleic acid package for analysis and design
- NUPACK Web Application: http://www.nupack.org/
- Original NUPACK publications for thermodynamic models and algorithms

---

*Note: this implementation requires NUPACK 4. Install it with `bash quick_setup.sh`; see [Installing NUPACK 4](#installing-nupack-4-required-for-real-results).*

## License

Based on the NUPACK nucleic acid analysis package. NUPACK is licensed for
non-commercial academic use and redistribution; see the NUPACK licence for the
full terms. This implementation follows the academic and research use patterns
of NUPACK. For production use, ensure compliance with NUPACK licensing terms.

## Credits

Based on [NUPACK](https://github.com/beliveau-lab/NUPACK) - Nucleic Acid Package for analysis and design.

**Built with:**
- FastMCP framework for MCP server functionality
- NumPy, SciPy, Pandas for scientific computing
- NUPACK 4 (nupack 4.1.0.1) for all thermodynamic calculations and design

---

**Integration Status:** ✅ Real NUPACK 4.1.0.1 backend; the scripts fail loudly if `nupack` is missing (see [Implementation status](#overview)).
