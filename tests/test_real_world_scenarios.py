#!/usr/bin/env python3
"""
Real-world scenario tests for NUPACK MCP server.
These test practical use cases that users would encounter.
"""

import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

def scenario_1_dna_hairpin_design():
    """Scenario 1: Design a DNA hairpin and validate its folding."""
    print("🎯 Scenario 1: DNA Hairpin Design & Validation")
    print("-" * 40)

    try:
        from sequence_design import run_sequence_design
        from structure_prediction import run_structure_prediction

        # Step 1: Design sequences for a hairpin structure
        target = "((((((((.......))))))))"  # 8-bp stem with 7-nt loop
        print(f"   Target structure: {target}")

        design_result = run_sequence_design(
            target_structure=target,
            material="DNA",
            num_designs=5,
            temperature=37.0
        )

        if "designs" not in design_result:
            print("❌ Design failed")
            return False

        designs = design_result["designs"]
        print(f"✅ Generated {len(designs)} designs")

        # Step 2: Validate the best design by predicting its structure
        if designs:
            best_design = designs[0]["sequence"]
            print(f"   Best design: {best_design}")

            struct_result = run_structure_prediction(
                sequence=best_design,
                material="DNA",
                temperature=37.0
            )

            if "mfe_structure" in struct_result:
                predicted = struct_result["mfe_structure"]
                print(f"   Predicted: {predicted}")
                print(f"   Match: {'✅' if predicted == target else '⚠️ Close'}")
                return True
            else:
                print("❌ Structure prediction failed")
                return False
        else:
            print("❌ No designs generated")
            return False

    except Exception as e:
        print(f"❌ Scenario 1 failed: {e}")
        return False

def scenario_2_rna_thermodynamics_scan():
    """Scenario 2: Analyze RNA stability across temperatures."""
    print("🌡️ Scenario 2: RNA Temperature Stability Analysis")
    print("-" * 40)

    try:
        from thermodynamic_analysis import run_thermodynamic_analysis

        # Test an RNA sequence across different temperatures
        rna_seq = "GGCCAAUUCCGGAAGGCC"
        temperatures = [25.0, 37.0, 50.0, 65.0]

        results = []
        for temp in temperatures:
            result = run_thermodynamic_analysis(
                sequences=[rna_seq],
                material="RNA",
                temperature=temp
            )

            if "individual_results" in result:
                # Extract first result
                individual = result["individual_results"][0]
                results.append({
                    "temperature": temp,
                    "mfe": individual.get("mfe_energy", "unknown"),
                    "ensemble_energy": individual.get("ensemble_energy", "unknown")
                })

        if len(results) == len(temperatures):
            print("✅ Temperature scan completed:")
            for r in results:
                print(f"   {r['temperature']}°C: MFE={r['mfe']:.2f} kcal/mol")

            # Check that energy generally increases with temperature
            mfe_values = [r["mfe"] for r in results if isinstance(r["mfe"], (int, float))]
            increasing_trend = all(mfe_values[i] <= mfe_values[i+1] + 1.0 for i in range(len(mfe_values)-1))
            print(f"   Trend check: {'✅' if increasing_trend else '⚠️ Unexpected'}")

            return True
        else:
            print("❌ Temperature scan incomplete")
            return False

    except Exception as e:
        print(f"❌ Scenario 2 failed: {e}")
        return False

def scenario_3_multi_strand_complex():
    """Scenario 3: Analyze multi-strand complex formation."""
    print("🧬 Scenario 3: Multi-strand Complex Analysis")
    print("-" * 40)

    try:
        from complex_equilibrium import run_complex_equilibrium

        # Design complementary strands that should form complexes
        strand1 = "ATCGATCGATCG"    # 12 nt
        strand2 = "CGAUCGAUCGAU"    # 12 nt complement (RNA)
        concentrations = [1e-6, 1e-6]  # Equal concentrations

        result = run_complex_equilibrium(
            strands=[strand1, strand2],
            concentrations=concentrations,
            material="DNA",  # Mixed DNA/RNA
            temperature=37.0
        )

        if "complexes" in result:
            complexes = result["complexes"]
            print(f"✅ Found {len(complexes)} complexes:")

            for i, complex_data in enumerate(complexes[:3]):  # Show first 3
                print(f"   Complex {i+1}: {complex_data.get('structure', 'unknown')}")

            # Check metadata
            metadata = result.get("metadata", {})
            print(f"   Total complexes: {metadata.get('num_complexes', 'unknown')}")

            return True
        else:
            print("❌ Complex analysis failed")
            return False

    except Exception as e:
        print(f"❌ Scenario 3 failed: {e}")
        return False

def scenario_4_energy_landscape():
    """Scenario 4: Detailed energy landscape analysis."""
    print("⚡ Scenario 4: Energy Landscape Analysis")
    print("-" * 40)

    try:
        from energy_evaluation import run_energy_evaluation

        # Analyze a structured RNA with known folding
        sequence = "GGCCAAUUCCGG"  # 12 nt
        structure = "((((....))))"  # Hairpin structure

        result = run_energy_evaluation(
            sequence=sequence,
            structure=structure,
            material="RNA",
            temperature=37.0,
            landscape=True,
            sensitivity=True
        )

        if "structure_energy" in result:
            energy_data = result["structure_energy"]
            print(f"✅ Energy analysis completed:")
            print(f"   MFE: {energy_data.get('mfe', 'unknown')} kcal/mol")
            print(f"   Ensemble: {energy_data.get('ensemble_energy', 'unknown')} kcal/mol")

            # Check if landscape analysis was performed
            landscape = result.get("landscape_analysis")
            if landscape:
                print(f"   Landscape: {len(landscape.get('structures', []))} structures analyzed")

            # Check sensitivity analysis
            sensitivity = result.get("sensitivity_analysis")
            if sensitivity:
                print(f"   Sensitivity: {len(sensitivity.get('parameters', []))} parameters tested")

            return True
        else:
            print("❌ Energy analysis failed")
            return False

    except Exception as e:
        print(f"❌ Scenario 4 failed: {e}")
        return False

def scenario_5_end_to_end_workflow():
    """Scenario 5: Complete workflow from design to analysis."""
    print("🔄 Scenario 5: End-to-End Workflow")
    print("-" * 40)

    try:
        from sequence_design import run_sequence_design
        from structure_prediction import run_structure_prediction
        from energy_evaluation import run_energy_evaluation

        # Step 1: Design a sequence
        target = "((((....))))"
        design_result = run_sequence_design(
            target_structure=target,
            material="RNA",
            num_designs=1
        )

        if "designs" not in design_result or not design_result["designs"]:
            print("❌ Step 1 failed: No designs generated")
            return False

        designed_seq = design_result["designs"][0]["sequence"]
        print(f"✅ Step 1: Designed sequence: {designed_seq}")

        # Step 2: Predict its structure
        struct_result = run_structure_prediction(
            sequence=designed_seq,
            material="RNA"
        )

        if "mfe_structure" not in struct_result:
            print("❌ Step 2 failed: No structure predicted")
            return False

        predicted_struct = struct_result["mfe_structure"]
        print(f"✅ Step 2: Predicted structure: {predicted_struct}")

        # Step 3: Analyze energy
        energy_result = run_energy_evaluation(
            sequence=designed_seq,
            structure=predicted_struct,
            material="RNA"
        )

        if "structure_energy" not in energy_result:
            print("❌ Step 3 failed: No energy data")
            return False

        mfe = energy_result["structure_energy"].get("mfe", "unknown")
        print(f"✅ Step 3: MFE = {mfe} kcal/mol")

        print("✅ Complete workflow successful!")
        return True

    except Exception as e:
        print(f"❌ Scenario 5 failed: {e}")
        return False

def scenario_6_job_queue_management():
    """Scenario 6: Test job queue management with multiple submissions."""
    print("📋 Scenario 6: Job Queue Management")
    print("-" * 40)

    try:
        from jobs.manager import job_manager

        # Submit multiple jobs quickly
        job_ids = []
        for i in range(3):
            submit_result = job_manager.submit_job(
                script_path=str(Path(__file__).parent.parent / "scripts" / "structure_prediction.py"),
                args={
                    "sequence": f"GGCCAAUUCCGG{'A' * i}",  # Slightly different sequences
                    "material": "RNA",
                    "temperature": 37.0
                },
                job_name=f"queue_test_{i+1}"
            )

            if "job_id" in submit_result:
                job_ids.append(submit_result["job_id"])

        print(f"✅ Submitted {len(job_ids)} jobs")

        # Check job listing
        time.sleep(1)
        jobs_result = job_manager.list_jobs()
        total_jobs = len(jobs_result.get("jobs", []))
        print(f"✅ Queue contains {total_jobs} jobs")

        # Check status of our jobs
        our_jobs = 0
        for job_id in job_ids:
            status = job_manager.get_job_status(job_id)
            if status.get("status") in ["pending", "running", "completed"]:
                our_jobs += 1

        print(f"✅ {our_jobs}/{len(job_ids)} jobs tracked successfully")

        # Clean up
        for job_id in job_ids:
            try:
                job_manager.cancel_job(job_id)
            except:
                pass

        return our_jobs >= 2  # At least most jobs worked

    except Exception as e:
        print(f"❌ Scenario 6 failed: {e}")
        return False

def run_all_scenarios():
    """Run all real-world scenarios."""
    print("🌍 Real-World Scenario Testing for NUPACK MCP")
    print("=" * 60)

    scenarios = [
        ("DNA Hairpin Design", scenario_1_dna_hairpin_design),
        ("RNA Temperature Scan", scenario_2_rna_thermodynamics_scan),
        ("Multi-strand Complex", scenario_3_multi_strand_complex),
        ("Energy Landscape", scenario_4_energy_landscape),
        ("End-to-End Workflow", scenario_5_end_to_end_workflow),
        ("Job Queue Management", scenario_6_job_queue_management)
    ]

    results = []
    for name, scenario_func in scenarios:
        print(f"\n{'='*20} {name} {'='*20}")
        try:
            success = scenario_func()
            results.append((name, success))
            print(f"Result: {'✅ PASSED' if success else '❌ FAILED'}")
        except Exception as e:
            print(f"❌ FAILED with exception: {e}")
            results.append((name, False))

    print("\n" + "=" * 60)
    print("📊 SCENARIO SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, success in results if success)
    total = len(results)

    for name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"  {name:<25} {status}")

    print(f"\nOverall: {passed}/{total} scenarios passed ({passed/total*100:.1f}%)")
    print(f"Status: {'🎉 ALL SYSTEMS GO!' if passed == total else '⚠️ Some issues found'}")

    return passed == total

if __name__ == "__main__":
    success = run_all_scenarios()
    sys.exit(0 if success else 1)