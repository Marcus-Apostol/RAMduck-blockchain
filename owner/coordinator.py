#!/usr/bin/env python3
"""
RAMduck Owner Coordinator v0.5
Run this on YOUR personal computer.

It lets you use the combined power of all contributors
to run (and later train) the shared AI.
"""

import json
import time
import hashlib
from datetime import datetime
from pathlib import Path

VERSION = "0.5.0"
DATA_DIR = Path.home() / ".ramduck-owner"
DATA_DIR.mkdir(exist_ok=True)
JOBS_FILE = DATA_DIR / "jobs.json"
RESULTS_DIR = DATA_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)


def load_jobs():
    if JOBS_FILE.exists():
        return json.loads(JOBS_FILE.read_text())
    return {"pending": [], "completed": []}


def save_jobs(data):
    JOBS_FILE.write_text(json.dumps(data, indent=2))


def create_inference_job(prompt: str, target_contributors: int = 1):
    """
    Create a job that will be run by contributors.
    In v0.5 the job is simple text generation; later it becomes
    pieces of a larger shared inference or training step.
    """
    job_id = f"job_{int(time.time())}_{hashlib.sha256(prompt.encode()).hexdigest()[:8]}"
    job = {
        "id": job_id,
        "type": "inference",
        "prompt": prompt,
        "target_contributors": target_contributors,
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "results": [],
    }
    data = load_jobs()
    data["pending"].append(job)
    save_jobs(data)
    return job


def list_pending():
    return load_jobs()["pending"]


def list_completed():
    return load_jobs()["completed"]


def mark_completed(job_id: str, result: dict):
    data = load_jobs()
    pending = data["pending"]
    for i, j in enumerate(pending):
        if j["id"] == job_id:
            j["status"] = "completed"
            j["results"].append(result)
            j["completed_at"] = datetime.now().isoformat()
            data["completed"].append(j)
            del pending[i]
            break
    save_jobs(data)
    # also save result file
    path = RESULTS_DIR / f"{job_id}.json"
    path.write_text(json.dumps(result, indent=2))


def print_status():
    data = load_jobs()
    print("\n=== RAMduck Owner Coordinator ===")
    print(f"Version     : {VERSION}")
    print(f"Data folder : {DATA_DIR}")
    print(f"Pending jobs: {len(data['pending'])}")
    print(f"Completed   : {len(data['completed'])}")
    print()
    if data["pending"]:
        print("Pending:")
        for j in data["pending"]:
            print(f"  \u2022 {j['id']}  |  {j['prompt'][:50]}\u2026")
    print()


def interactive():
    print("=" * 55)
    print("  RAMduck Owner Coordinator v0.5")
    print("  Use contributors’ power to run (and later train) your AI")
    print("=" * 55)
    print()
    print("Commands:")
    print("  status          – show pending / completed jobs")
    print("  run <prompt>    – create an inference job for the shared AI")
    print("  results         – list completed results")
    print("  help            – show this help")
    print("  quit            – exit")
    print()

    while True:
        try:
            cmd = input("owner> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break

        if not cmd:
            continue
        if cmd in ("quit", "exit", "q"):
            break
        if cmd in ("help", "?"):
            print("status | run <prompt> | results | quit")
            continue
        if cmd == "status":
            print_status()
            continue
        if cmd == "results":
            for f in sorted(RESULTS_DIR.glob("*.json")):
                print(f"  {f.name}")
            continue
        if cmd.startswith("run "):
            prompt = cmd[4:].strip()
            if not prompt:
                print("Usage: run <your prompt>")
                continue
            job = create_inference_job(prompt)
            print(f"Created job {job['id']}")
            print("In the full system this job is sent to online contributors.")
            print("For now you can also have a contributor run the same prompt")
            print("with the desktop app and then paste the result hash back here.")
            continue
        print("Unknown command. Type help.")


if __name__ == "__main__":
    interactive()
