# Step 7: MCP Integration Test Prompts

## Tool Discovery Tests

### Prompt 1: List All Tools
"What MCP tools are available from NUPACK? Give me a brief description of each."

### Prompt 2: Tool Details
"Explain how to use the analyze_thermodynamics tool, including all parameters."

## Sync Tool Tests

### Prompt 3: Basic Execution - Thermodynamics
"Use analyze_thermodynamics with sequences=['ATCGATCGATCG', 'GGCCAATTCCGG'] and material='DNA'"

### Prompt 4: Basic Execution - Structure Prediction
"Use predict_structure with sequence='GGCCAAUUCCGGAAGGCC' and material='RNA'"

### Prompt 5: Basic Execution - Sequence Design
"Use design_sequence with target_structure='((((....))))' and material='DNA' and num_designs=3"

### Prompt 6: With Input File
"Use analyze_thermodynamics with input_file='examples/data/sequences/test_dna.txt' and material='DNA'"

### Prompt 7: With Custom Parameters
"Run predict_structure on sequence='GGCCAAUUCCGGAAGGCC' with temperature=25.0 and energy_gap=3.0 and save output to results/test_output.json"

### Prompt 8: Error Handling
"Try running analyze_thermodynamics with input_file='/fake/path.txt'"

## Submit API Tests

### Prompt 9: Submit Long Task
"Submit a thermodynamics analysis job using submit_thermodynamics_analysis with sequences=['ATCGATCGATCG'*20, 'GGCCAATTCCGG'*20] and temp_scan=True"

### Prompt 10: Check Job Status
"What's the status of job <job_id>?"

### Prompt 11: Get Results
"Show me the results of job <job_id>"

### Prompt 12: View Logs
"Show the last 30 lines of logs for job <job_id>"

### Prompt 13: List Jobs
"List all jobs with their current status"

### Prompt 14: Cancel Job
"Cancel job <job_id>"

## Batch Processing Tests

### Prompt 15: Batch Submit
"Process multiple files in batch using submit_batch_nucleic_acid_analysis with input_files=['examples/data/sequences/test_dna.txt', 'examples/data/sequences/test_rna.txt'] and analysis_type='thermodynamics'"

### Prompt 16: Batch Results
"Get all results from batch job <batch_job_id>"

## End-to-End Scenarios

### Prompt 17: Full Workflow
"Analyze the sequences in examples/data/sequences/test_dna.txt:
1. First analyze their thermodynamic properties
2. Then predict their secondary structures
3. Finally summarize the results"

### Prompt 18: Conditional Processing
"If any sequence in examples/data/sequences/test_dna.txt is longer than 20 nucleotides, submit it for structure prediction. Otherwise, analyze thermodynamics directly."

### Prompt 19: Error Recovery
"Submit a structure prediction job for a very long sequence. If it fails, show me the error log and suggest what might be wrong."

## Complex Analysis Scenarios

### Prompt 20: Multi-strand Analysis
"Use analyze_complex_equilibrium with strands=['ATCGATCGATCG', 'CGAUCGAUCGAU'] and concentrations=[1e-6, 1e-6] and thermal_scan=True"

### Prompt 21: Energy Evaluation
"Use evaluate_energy with sequence='GGCCAAUUCCGGAAGGCC' and structure='((((....))))' and landscape=True"

### Prompt 22: Temperature Scan
"Analyze thermodynamics of sequence 'ATCGATCGATCG' with temp_scan=True and temp_range=[20.0, 50.0, 5.0]"

### Prompt 23: Design Validation
"Design 5 DNA sequences to fold into structure '((((....))))' then predict their actual structures to validate the design"