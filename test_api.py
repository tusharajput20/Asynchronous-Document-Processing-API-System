import requests
import time
import os

BASE_URL = "http://localhost:8000"

def test_job_submission():
    """
    Test submitting a document file.
    """
    print("\n--- Testing Job Submission (File) ---")
    file_path = "sample.txt"
    with open(file_path, "rb") as f:
        response = requests.post(f"{BASE_URL}/jobs", files={"file": f})
    
    if response.status_code == 201:
        job_data = response.json()
        print(f"Job created: {job_data}")
        return job_data["job_id"]
    else:
        print(f"Failed to create job: {response.status_code} - {response.text}")
        return None

def test_job_status(job_id):
    """
    Poll job status until completion or failure.
    """
    print(f"\n--- Tracking Job Status for {job_id} ---")
    while True:
        response = requests.get(f"{BASE_URL}/jobs/{job_id}")
        if response.status_code == 200:
            job_status = response.json()
            print(f"Current Status: {job_status['status']}")
            
            if job_status["status"] in ["completed", "failed"]:
                print(f"Final Job Data: {job_status}")
                break
        else:
            print(f"Failed to get status: {response.status_code}")
            break
        
        time.sleep(5)

def test_list_jobs():
    """
    Test listing all jobs.
    """
    print("\n--- Testing List All Jobs ---")
    response = requests.get(f"{BASE_URL}/jobs")
    if response.status_code == 200:
        jobs = response.json()
        print(f"Total jobs: {len(jobs)}")
        for job in jobs[:5]:  # Show first 5
            print(f"Job ID: {job['job_id']}, Status: {job['status']}, Created: {job['created_at']}")
    else:
        print(f"Failed to list jobs: {response.status_code}")

if __name__ == "__main__":
    # Note: Make sure the API server and worker are running before executing this test script.
    # In a real scenario, we'd use a testing framework like pytest.
    print("API Testing Script Starting...")
    job_id = test_job_submission()
    if job_id:
        test_job_status(job_id)
        test_list_jobs()
