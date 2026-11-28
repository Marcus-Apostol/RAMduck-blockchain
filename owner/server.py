#!/usr/bin/env python3
"""
RAMduck Owner Server v0.7
- People ask questions to the AI (web page or API)
- Questions automatically become jobs
- Contributors online automatically run them and return answers
- You do not need to type a command for each question

Usage:
  python server.py
  Open http://127.0.0.1:8742/ in a browser to ask the AI
"""

import json
import time
import hashlib
import argparse
from datetime import datetime
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

VERSION = "0.7.0"
DATA_DIR = Path.home() / ".ramduck-owner"
DATA_DIR.mkdir(exist_ok=True)
STATE_FILE = DATA_DIR / "server_state.json"
RESULTS_DIR = DATA_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

state = {
    "pending": [],
    "assigned": {},
    "completed": [],
    "workers": {},
    "answers": {},
}


def load_state():
    global state
    if STATE_FILE.exists():
        try:
            state = json.loads(STATE_FILE.read_text())
            state.setdefault("answers", {})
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


ASK_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>RAMduck AI</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, sans-serif;
      background: #0f1117; color: #e2e8f0;
      max-width: 640px; margin: 40px auto; padding: 0 16px;
    }
    h1 { font-size: 1.5rem; margin-bottom: 4px; }
    .sub { color: #94a3b8; margin-bottom: 24px; font-size: 0.95rem; }
    textarea {
      width: 100%; height: 100px; background: #1a1d27; color: #e2e8f0;
      border: 1px solid #334155; border-radius: 8px; padding: 12px;
      font-size: 1rem; resize: vertical;
    }
    button {
      margin-top: 12px; background: #3b82f6; color: white; border: none;
      padding: 10px 20px; border-radius: 8px; font-size: 1rem; cursor: pointer;
      font-weight: 600;
    }
    button:disabled { opacity: 0.5; cursor: default; }
    button:hover:not(:disabled) { background: #2563eb; }
    #status { margin-top: 16px; color: #94a3b8; font-size: 0.9rem; }
    #answer {
      margin-top: 20px; background: #1a1d27; border-radius: 8px;
      padding: 16px; white-space: pre-wrap; display: none;
      border: 1px solid #334155;
    }
  </style>
</head>
<body>
  <h1>RAMduck AI</h1>
  <p class="sub">Ask a question. Online contributors automatically run the AI and return the answer.</p>
  <textarea id="q" placeholder="Ask the AI anything\u2026"></textarea>
  <br/>
  <button id="btn" onclick="ask()">Ask AI</button>
  <div id="status"></div>
  <div id="answer"></div>
  <script>
    async function ask() {
      const q = document.getElementById('q').value.trim();
      if (!q) return;
      const btn = document.getElementById('btn');
      const status = document.getElementById('status');
      const answer = document.getElementById('answer');
      btn.disabled = true;
      answer.style.display = 'none';
      status.textContent = 'Sending question to the network\u2026';
      try {
        const r = await fetch('/ask', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ question: q })
        });
        const data = await r.json();
        if (!data.job_id) throw new Error(data.error || 'Failed');
        status.textContent = 'Job ' + data.job_id + ' queued. Waiting for a contributor\u2026';
        const jobId = data.job_id;
        const start = Date.now();
        const poll = setInterval(async () => {
          try {
            const a = await fetch('/answer?job_id=' + encodeURIComponent(jobId));
            const ad = await a.json();
            if (ad.ready) {
              clearInterval(poll);
              status.textContent = 'Answer ready';
              answer.style.display = 'block';
              answer.textContent = ad.answer || JSON.stringify(ad.result, null, 2);
              btn.disabled = false;
            } else if (Date.now() - start > 120000) {
              clearInterval(poll);
              status.textContent = 'Still waiting\u2026 keep contributors online, or try again later.';
              btn.disabled = false;
            }
          } catch (e) {
            status.textContent = 'Waiting\u2026 (' + e.message + ')';
          }
        }, 2000);
      } catch (e) {
        status.textContent = 'Error: ' + e.message;
        btn.disabled = false;
      }
    }
  </script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {args[0]}")

    def _json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _html(self, code, html):
        body = html.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        qs = parse_qs(urlparse(self.path).query)

        if path in ("/", "/ask"):
            self._html(200, ASK_PAGE)
            return

        if path == "/status":
            online = len([
                w for w, info in state["workers"].items()
                if time.time() - info.get("last_seen", 0) < 90
            ])
            self._json(200, {
                "version": VERSION,
                "pending": len(state["pending"]),
                "assigned": len(state["assigned"]),
                "completed": len(state["completed"]),
                "workers_online": online,
            })
            return

        if path == "/answer":
            job_id = (qs.get("job_id") or [""])[0]
            if not job_id:
                self._json(400, {"error": "job_id required"})
                return
            if job_id in state["answers"]:
                ans = state["answers"][job_id]
                text = ans.get("generated_text") or ans.get("answer") or str(ans)
                self._json(200, {"ready": True, "answer": text, "result": ans})
            else:
                self._json(200, {"ready": False})
            return

        if path == "/job":
            worker_id = (qs.get("worker_id") or ["anonymous"])[0]
            machine = (qs.get("machine") or [""])[0]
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
            print(f"  \u2192 Assigned {job['id']} to {worker_id[:12]}\u2026")
            self._json(200, {"job": job})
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

        if path == "/ask":
            question = (data.get("question") or data.get("prompt") or "").strip()
            if not question:
                self._json(400, {"error": "question required"})
                return
            job = add_job(question, "inference")
            print(f"  + Question queued: {job['id']} | {question[:60]}\u2026")
            self._json(200, {"job_id": job["id"], "status": "queued"})
            return

        if path == "/result":
            job_id = data.get("job_id")
            result = data.get("result")
            worker_id = data.get("worker_id", "anonymous")
            if not job_id or result is None:
                self._json(400, {"error": "job_id and result required"})
                return
            state["assigned"].pop(job_id, None)
            entry = {
                "job_id": job_id,
                "result": result,
                "worker_id": worker_id,
                "completed_at": datetime.now().isoformat(),
            }
            state["completed"].append(entry)
            if isinstance(result, dict):
                state["answers"][job_id] = result
            else:
                state["answers"][job_id] = {"answer": str(result)}
            (RESULTS_DIR / f"{job_id}.json").write_text(json.dumps(entry, indent=2))
            save_state()
            print(f"  \u2713 Answer for {job_id} from {worker_id[:12]}\u2026")
            self._json(200, {"ok": True})
            return

        if path == "/add_job":
            prompt = (data.get("prompt") or "").strip()
            if not prompt:
                self._json(400, {"error": "prompt required"})
                return
            job = add_job(prompt)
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
    print(f"  http://{args.host}:{args.port}/")
    print("=" * 55)
    print("Open the URL in a browser to ask the AI.")
    print("Questions become jobs automatically.")
    print("Contributors online will answer them.")
    print("Press Ctrl+C to stop.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        save_state()


if __name__ == "__main__":
    main()
