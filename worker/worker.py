#!/usr/bin/env python3
"""
RAMduck Worker v0.1
Run this on any computer to offer its processing power to the network.

In this first version:
- It registers the machine (you paste the transaction or use a connected wallet later)
- It can run simple AI / compute tasks when given a job
- Results are saved and can be reported back

Requirements:
  pip install torch transformers  (optional, for real AI)
  or just run with --demo for a simulated contribution
"""

import argparse
import time
import json
import platform
import psutil
import hashlib
from datetime import datetime
from pathlib import Path

def get_machine_info() -> str:
    """Collect basic hardware info to advertise to the network."""
    cpu = platform.processor() or platform.machine()
    ram_gb = round(psutil.virtual_memory().total / (1024**3), 1)
    cores = psutil.cpu_count(logical=False) or psutil.cpu_count()
    return f"CPU: {cpu} | Cores: {cores} | RAM: {ram_gb} GB | OS: {platform.system()}"

def run_demo_job(job_id: str, description: str) -> str:
    """Simulate doing useful work and return a result hash."""
    print(f"[{datetime.now().isoformat()}] Starting demo job {job_id}")
    print(f"  Description: {description}")
    # Simulate compute time
    for i in range(5):
        print(f"  Working... {i+1}/5")
        time.sleep(1)
    result = f"Demo result for job {job_id} at {datetime.now().isoformat()}"
    result_hash = hashlib.sha256(result.encode()).hexdigest()[:16]
    print(f"  Done. Result hash: {result_hash}")
    return result_hash

def run_simple_text_job(prompt: str) -> str:
    """
    Very lightweight text processing (no heavy model required).
    In later versions this will call real models.
    """
    # Simple placeholder – replace with real model later
    result = f"Processed: {prompt[:100]}... (v0.1 stub)"
    return hashlib.sha256(result.encode()).hexdigest()[:16]

def main():
    parser = argparse.ArgumentParser(description="RAMduck Worker – offer your computer power")
    parser.add_argument("--demo", action="store_true", help="Run a simulated contribution job")
    parser.add_argument("--job-id", type=str, default="demo-1", help="Job ID to process")
    parser.add_argument("--description", type=str, default="Demo AI task", help="Job description")
    parser.add_argument("--register-only", action="store_true", help="Only show machine info for registration")
    args = parser.parse_args()

    print("=" * 50)
    print("  RAMduck Worker v0.1")
    print("  Offer your computer power → earn credits")
    print("=" * 50)

    machine_info = get_machine_info()
    print(f"\nYour machine: {machine_info}\n")

    if args.register_only:
        print("To register this machine on the blockchain:")
        print("1. Go to the RAMduckJobs contract on the explorer")
        print("2. Call registerContributor with this string:")
        print(f'   "{machine_info}"')
        print("3. Use the same wallet that will receive credits")
        return

    if args.demo:
        result_hash = run_demo_job(args.job_id, args.description)
        # Save local proof
        proof = {
            "job_id": args.job_id,
            "machine": machine_info,
            "result_hash": result_hash,
            "timestamp": datetime.now().isoformat()
        }
        Path("last_result.json").write_text(json.dumps(proof, indent=2))
        print("\nResult saved to last_result.json")
        print("Send this hash to the network owner so they can mark the job complete and mint your credits.")
    else:
        print("No job specified. Use --demo to contribute a test job,")
        print("or --register-only to get the string needed to register your machine.")

if __name__ == "__main__":
    main()
