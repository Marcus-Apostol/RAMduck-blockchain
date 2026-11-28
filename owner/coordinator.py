#!/usr/bin/env python3
"""
RAMduck Owner Coordinator v0.6
Talks to the job server so work is automatically given to contributors.

Typical usage:
  1. Start the server:   python server.py
  2. In another terminal: python coordinator.py
  3. Type: run The future of AI is
"""

import json
import urllib.request
import argparse
from pathlib import Path

DEFAULT_URL = "http://127.0.0.1:8742"
VERSION = "0.6.0"


def api(method: str, path: str, data=None, base=DEFAULT_URL):
    url = base.rstrip("/") + path
    body = None
    headers = {}
    if data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())


def interactive(base: str):
    print("=" * 55)
    print(f"  RAMduck Owner Coordinator v{VERSION}")
    print(f"  Server: {base}")
    print("=" * 55)
    print("Commands:")
    print("  status             – server + job status")
    print("  run <prompt>       – create job (auto-sent to contributors)")
    print("  results            – list completed result files")
    print("  quit")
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
            try:
                s = api("GET", "/status", base=base)
                print(f"  Pending   : {s['pending']}")
                print(f"  Assigned  : {s['assigned']}")
                print(f"  Completed : {s['completed']}")
                print(f"  Workers   : {s['workers_online']} online")
            except Exception as e:
                print(f"  Cannot reach server: {e}")
                print("  Start it with:  python server.py")
            continue
        if cmd == "results":
            results_dir = Path.home() / ".ramduck-owner" / "results"
            if not results_dir.exists():
                print("  No results yet.")
                continue
            for f in sorted(results_dir.glob("*.json")):
                print(f"  {f.name}")
            continue
        if cmd.startswith("run "):
            prompt = cmd[4:].strip()
            if not prompt:
                print("Usage: run <prompt>")
                continue
            try:
                r = api("POST", "/add_job", {"prompt": prompt}, base=base)
                print(f"  Job created: {r['job']['id']}")
                print("  It will be picked up automatically by online contributors.")
            except Exception as e:
                print(f"  Failed: {e}")
            continue
        print("Unknown command. Type help.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--server", default=DEFAULT_URL, help="Owner server URL")
    args = parser.parse_args()
    interactive(args.server)


if __name__ == "__main__":
    main()
