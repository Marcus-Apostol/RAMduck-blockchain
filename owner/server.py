#!/usr/bin/env python3
"""
RAMduck Owner Job Server v0.6
Run this on YOUR computer. Contributors connect to it and automatically
receive jobs and send results back.

Usage:
  python server.py                 # starts on http://0.0.0.0:8742
  python server.py --port 9000
"""

import json
import time
import hashlib
import argparse
import threading
from datetime import datetime
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

VERSION = "0.6.0"
DATA_DIR = Path.home() / ".ramduck-owner"
DATA_DIR.mkdir(exist_ok=True)
STATE_FILE = DATA_DIR / "server_state.json"
RESULTS_DIR = DATA_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# In-memory state (also saved to disk)
state = {
    "pending": [],      # jobs waiting for a worker
    "assigned": {},     # job_id -> {job, assigned_to, assigned_at}
    "completed": [],
    "workers": {},      # worker_id -> last_seen, machine_info
}


def load_state():
    global state
    if STATE_FILE.exists():
        try:
            state = json.loads(STATE_FILE.read_text())
        except Exception:
            pass


def save_state():
    STATE_FILE.write_text(json.dumps(state, indent=2))


def new_job_id(prompt: str) -> str:
    return f"job_{int(time.time())}_{hashlib.sha256(prompt.encode()).hexdigest()[:8]}"


def add_job(prompt: str, job_type: str = "inference") -> dict:
    job = {
        "id": new_job_id(prompt),
        "type": job_type,
        "prompt": prompt,
        "status": "pending",
        "created_at": datetime.now().isoformat(),
    }
    state["pending"].append(job)
    save_state()
    return job


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {args[0]}")

    def _json(self, code: int, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/status":
            self._json(200, {
                "version": VERSION,
                "pending": len(state["pending"]),
                "assigned": len(state["assigned"]),
                "completed": len(state["completed"]),
                "workers_online": len([
                    w for w, info in state["workers"].items()
                    if time.time() - info.get("last_seen", 0) < 90
                ]),
            })
            return

        if path == "/job":
            # Contributor asks for a job
            qs = parse_qs(urlparse(self.path).query)
            worker_id = (qs.get("worker_id") or ["anonymous"])[0]
            machine = (qs.get("machine") or [""])[0]

            # Update worker heartbeat
            state["workers"][worker_id] = {
                "last_seen": time.time(),
                "machine": machine,
            }
            save_state()

            if not state["pending"]:
                self._json(200, {"job": None})
                return

            job = state["pending"].pop(0)
            job["status"] = "assigned"
            state["assigned"][job["id"]] = {
                "job": job,
                "worker_id": worker_id,
                "assigned_at": datetime.now().isoformat(),
            }
            save_state()
            print(f"  → Assigned {job['id']} to {worker_id[:12]}…")
            self._json(200, {"job": job})
            return

        if path == "/":
            self._json(200, {
                "name": "RAMduck Owner Server",
                "version": VERSION,
                "endpoints": ["/status", "/job", "/result (POST)", "/add_job (POST)"],
            })
            return

        self._json(404, {"error": "not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw.decode() or "{}")
        except Exception:
            self._json(400, {"error": "invalid json"})
            return

        if path == "/result":
            job_id = data.get("job_id")
            result = data.get("result")
            worker_id = data.get("worker_id", "anonymous")
            if not job_id or result is None:
                self._json(400, {"error": "job_id and result required"})
                return

            assigned = state["assigned"].pop(job_id, None)
            entry = {
                "job_id": job_id,
                "result": result,
                "worker_id": worker_id,
                "completed_at": datetime.now().isoformat(),
                "original_job": assigned["job"] if assigned else None,
            }
            state["completed"].append(entry)
            # persist result
            (RESULTS_DIR / f"{job_id}.json").write_text(json.dumps(entry, indent=2))
            save_state()
            print(f"  \u2713 Result for {job_id} from {worker_id[:12]}…")
            self._json(200, {"ok": True})
            return

        if path == "/add_job":
            prompt = data.get("prompt", "").strip()
            if not prompt:
                self._json(400, {"error": "prompt required"})
                return
            job = add_job(prompt, data.get("type", "inference"))
            print(f"  + Job created: {job['id']} | {prompt[:50]}…")
            self._json(200, {"job": job})
            return

        self._json(404, {"error": "not found"})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8742)
    args = parser.parse_args()

    load_state()
    server = HTTPServer((args.host, args.port), Handler)
    print("=" * 55)
    print(f"  RAMduck Owner Server v{VERSION}")
    print(f"  Listening on http://{args.host}:{args.port}")
    print("=" * 55)
    print("Contributors will poll /job and post results to /result")
    print("Add jobs with the coordinator or POST /add_job")
    print("Press Ctrl+C to stop.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        save_state()


if __name__ == "__main__":
    main()
