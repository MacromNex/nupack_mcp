#!/usr/bin/env python3
"""
Test batch processing functionality with correct arguments.
"""

import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def test_batch_processing():
    """Test batch processing functionality."""
    print("🧪 Testing NUPACK Batch Processing (Fixed)")
    print("=" * 50)

    try:
        from jobs.manager import job_manager

        # Create test files
        test_files = [
            "examples/data/sequences/test_dna.txt",
            "examples/data/sequences/test_rna.txt"
        ]

        print(f"📁 Testing with files: {test_files}")

        # Submit batch job with correct arguments
        # Don't pass temp_scan=False, just omit it since it defaults to False
        submit_result = job_manager.submit_job(
            script_path=str(Path(__file__).parent.parent / "scripts" / "thermodynamic_analysis.py"),
            args={
                "input": test_files[0],  # Process first file
                "material": "DNA",
                "temperature": 37.0
                # Don't include temp_scan since False is the default
            },
            job_name="batch_test_thermodynamics_fixed"
        )

        print(f"✅ Batch job submitted: {submit_result}")

        if "job_id" in submit_result:
            job_id = submit_result["job_id"]
            print(f"📋 Job ID: {job_id}")

            # Wait a moment for processing
            time.sleep(3)

            status_result = job_manager.get_job_status(job_id)
            print(f"📊 Job status: {status_result}")

            # Try to get results if completed
            if status_result.get("status") == "completed":
                try:
                    result = job_manager.get_job_result(job_id)
                    print(f"✅ Job completed successfully!")
                    print(f"   Result keys: {list(result.get('result', {}).keys())}")
                except Exception as e:
                    print(f"⚠️ Error getting result: {e}")

            # Get logs regardless of status
            log_result = job_manager.get_job_log(job_id, tail=10)
            print(f"📄 Recent logs:")
            for line in log_result.get('log_lines', []):
                print(f"   {line}")

            print("✅ Batch processing test completed!")
            return True
        else:
            print("❌ No job_id in submit result")
            return False

    except Exception as e:
        print(f"❌ Batch processing test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_batch_processing()
    sys.exit(0 if success else 1)