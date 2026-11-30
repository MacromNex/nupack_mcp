# NUPACK MCP

**Heuristic nucleic acid structure, energy, and design estimates with a NUPACK-style interface via Docker**

An MCP (Model Context Protocol) server with NUPACK-style tools for nucleic acid analysis. **Important:** the tools do not call NUPACK. They are self-contained Python approximations based on simple base-pairing and energy heuristics, so their structures, energies, and probabilities are rough estimates, not NUPACK thermodynamics. Use real NUPACK (or another validated folding package) for any result you plan to rely on.

The tools provide heuristic versions of:
- Secondary structure prediction (MFE-style structure and suboptimal list) for DNA or RNA
- Thermodynamic summaries (free energy, temperature dependence)
- Sequence design toward a target dot-bracket structure
- Multi-strand complex equilibrium and energy evaluation
- Background and batch jobs with status tracking

## Quick Start with Docker

### Approach 1: Pull Pre-built Image from GitHub
```bash
docker pull ghcr.io/macromnex/nupack_mcp:latest
claude mcp add nupack -- docker run -i --rm --user `id -u`:`id -g` -v `pwd`:`pwd` ghcr.io/macromnex/nupack_mcp:latest
```

### Approach 2: Build Docker Image Locally
```bash
git clone https://github.com/MacromNex/nupack_mcp.git
cd nupack_mcp
docker build -t nupack_mcp:latest .
claude mcp add nupack -- docker run -i --rm --user `id -u`:`id -g` -v `pwd`:`pwd` nupack_mcp:latest
```

**Note:** Run from your project directory; `` `pwd` `` is mounted so the server can read your inputs and write outputs.
Use absolute paths under that directory for input and output files.

**Note on NUPACK:** these tools are self-contained Python approximations (simple base-pairing and energy heuristics).
They do not call the NUPACK library, so the image does not include NUPACK. NUPACK is licensed for non-commercial
academic use only.

**Requirements:**
- Docker
- Claude Code installed
- Git (to clone the repository, Approach 2 only)

**About the Docker Flags:**
- `-i` — Interactive mode for Claude Code
- `--rm` — Automatically remove container after exit
- `` --user `id -u`:`id -g` `` — Runs the container as your current user, so output files are owned by you (not root)
- `-v` — Mounts your project directory so the container can access your data

---

## Verify Installation

After adding the MCP server, you can verify it's working:

```bash
# List registered MCP servers
claude mcp list

# You should see 'nupack' in the output
```

In Claude Code, you can now use all 16 tools (all analysis tools return heuristic estimates, not NUPACK results):
- `analyze_thermodynamics` — Analyze thermodynamic properties of nucleic acid sequences
- `predict_structure` — Predict secondary structure of a nucleic acid sequence
- `design_sequence` — Design nucleic acid sequences to fold into target secondary structures
- `analyze_complex_equilibrium` — Analyze complex equilibrium for multi-strand nucleic acid systems
- `evaluate_energy` — Evaluate energy landscape and properties of nucleic acid structures
- `submit_thermodynamics_analysis` — Submit thermodynamic analysis for background processing
- `submit_structure_prediction` — Submit structure prediction for background processing
- `submit_sequence_design` — Submit sequence design for background processing
- `submit_complex_equilibrium_analysis` — Submit complex equilibrium analysis for background processing
- `submit_energy_evaluation` — Submit energy evaluation for background processing
- `submit_batch_nucleic_acid_analysis` — Submit batch nucleic acid analysis for multiple input files
- `get_job_status` — Get the status of a submitted job
- `get_job_result` — Get the results of a completed job
- `get_job_log` — Get log output from a running or completed job
- `cancel_job` — Cancel a running job
- `list_jobs` — List all submitted jobs

---

## Next Steps

- **Detailed documentation**: See [detail.md](detail.md) for comprehensive guides on:
  - Local conda environment setup (alternative to Docker)
  - Standalone scripts (thermodynamics, structure prediction, sequence design, complex equilibrium, energy evaluation)
  - Full tool reference (sync, submit, batch, and job management tools)
  - Worked examples, demo data, and configuration files
  - Gemini CLI setup and development notes

---

## Usage Examples

Once registered, you can use the tools directly in Claude Code. Results are heuristic estimates; treat them as a quick sketch, not as NUPACK output.

### Example 1: Quick Hairpin Check

```
Can you use predict_structure on the RNA sequence GGGGAAAACCCC at 37 °C and show me the heuristic structure and estimated energy? Remind me these are not NUPACK values.
```

### Example 2: Save a Heuristic Structure Sketch

```
Can you use predict_structure on the DNA sequence GCGCTTTTGCGC with material DNA, save the output to /path/to/results/sketch.json, and list the predicted base pairs?
```

### Example 3: Background Structure Prediction

```
Can you submit the RNA sequence GGGCGAAAGCCC with submit_structure_prediction, track it with get_job_status, and show me the result from get_job_result?
```

---

## Troubleshooting

**Docker not found?**
```bash
docker --version  # Install Docker if missing
```

**Claude Code not found?**
```bash
# Install Claude Code
npm install -g @anthropic-ai/claude-code
```

**Energies or structures don't match NUPACK or other folding tools?**
- Expected: no tool calls NUPACK; all outputs come from simple heuristics. Suboptimal lists can be inconsistent (the same dot-bracket listed with different base pairs and energies). Validate anything important with real NUPACK

**Impossible structures such as `(())` or `()()()` (zero-length hairpin loops)?**
- The heuristic can produce physically impossible pairings, especially for longer sequences; such output is not meaningful
- `submit_structure_prediction` with `input_file` also concatenates every line of the file into one sequence. Pass a single sequence with `sequence` instead

**Output files missing after the run?**
- Only the mounted project directory persists; use absolute output paths under the directory you ran `claude mcp add` from

---

## License

These tools contain no NUPACK code, and the Docker image does not include NUPACK. NUPACK itself ([beliveau-lab/NUPACK](https://github.com/beliveau-lab/NUPACK), [nupack.org](http://www.nupack.org/)) is distributed under the NUPACK Software License Agreement for Non-Commercial Academic Use and Redistribution (Copyright (c) 2020 California Institute of Technology).
