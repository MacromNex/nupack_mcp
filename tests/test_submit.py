#!/usr/bin/env python3
"""
Test submit API functionality
"""

import sys
from pathlib import Path
_REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO / "src"))
sys.path.insert(0, str(_REPO / "scripts"))
import time
from jobs.manager import job_manager

def test_submit_api():
    """Test submit API workflow"""

    print("Testing submit API...")

    # Submit a job
    result = job_manager.submit_job(
        script_path="scripts/thermodynamic_analysis.py",
        args={
            "sequences": ["ATCGATCGATCG", "GGCCAATTCCGG"],
            "material": "DNA",
            "temperature": "37.0"
        },
        job_name="test_thermodynamics"
    )

    print(f"✅ Job submitted: {result['job_id']}")
    job_id = result['job_id']

    # Monitor job status
    for i in range(10):  # Wait up to 10 seconds
        status = job_manager.get_job_status(job_id)
        print(f"   Status {i+1}: {status['status']}")

        if status['status'] in ['completed', 'failed']:
            break
        time.sleep(1)

    # Get final result
    if status['status'] == 'completed':
        result = job_manager.get_job_result(job_id)
        print(f"✅ Job completed successfully")
        print(f"   Result keys: {list(result.get('result', {}).keys())}")
    else:
        print(f"❌ Job status: {status['status']}")
        if 'error' in status:
            print(f"   Error: {status['error']}")
        raise RuntimeError(f"job did not complete: {status}")

    # Get job log
    log = job_manager.get_job_log(job_id, tail=5)
    if log['status'] == 'success':
        print(f"✅ Log retrieved: {len(log['log_lines'])} lines")

    # List all jobs
    jobs_list = job_manager.list_jobs()
    print(f"✅ Total jobs: {jobs_list['total']}")

    print("\n🎉 Submit API test completed!")

if __name__ == "__main__":
    try:
        test_submit_api()
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)