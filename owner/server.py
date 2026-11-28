#!/usr/bin/env python3
"""
RAMduck Owner Server v0.8
Automatic credits:
  +0.01  each question answered (contributor)
  +0.01  each question asked
  +0.001 each full hour of continuous mining (offering power)

Questions auto-become jobs. Contributors answer them automatically.
"""

import json
import time
import hashlib
import argparse
from datetime import datetime
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

VERSION = "0.8.0"
CREDIT_ANSWER = 0.01
CREDIT_ASK = 0.01
CREDIT_HOUR = 0.001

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
    "credits": {},
    "credit_log": [],
}


def load_state():
    global state
    if STATE_FILE.exists():
        try:
            state = json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    for k, v in {
        "pending": [], "assigned": {}, "completed": [], "workers": {},
        "answers": {}, "credits": {}, "credit_log": [],
    }.items():
        state.setdefault(k, v)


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


def get_balance(uid: str) -> float:
    return float(state["credits"].get(uid, 0.0))


def add_credits(uid: str, amount: float, reason: str):
    if not uid:
        uid = "anonymous"
    bal = get_balance(uid) + amount
    state["credits"][uid] = round(bal, 6)
    state["credit_log"].append({
        "user": uid,
        "amount": amount,
        "reason": reason,
        "balance": state["credits"][uid],
        "at": datetime.now().isoformat(),
    })
    if len(state["credit_log"]) > 500:
        state["credit_log"] = state["credit_log"][-300:]
    print(f"  credit {uid[:12]} {amount:+.4f} ({reason}) bal={state['credits'][uid]:.4f}")


def touch_worker(worker_id: str, machine: str = ""):
    now = time.time()
    w = state["workers"].get(worker_id, {})
    last = w.get("last_seen", 0)
    if last and (now - last) > 180:
        w["session_start"] = now
        w["hours_credited"] = 0
    if "session_start" not in w:
        w["session_start"] = now
        w["hours_credited"] = 0
    w["last_seen"] = now
    if machine:
        w["machine"] = machine
    state["workers"][worker_id] = w
    session_hours = int((now - w["session_start"]) // 3600)
    already = int(w.get("hours_credited", 0))
    while already < session_hours:
        already += 1
        add_credits(worker_id, CREDIT_HOUR, f"continuous mining hour #{already}")
    w["hours_credited"] = already
    state["workers"][worker_id] = w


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
            self._html(200, "<html><body style='background:#0f1117;color:#e2e8f0;font-family:sans-serif;padding:2rem'><h1>RAMduck AI</h1><p>Use POST /ask or open the full UI from the repo server.py ASK_PAGE.</p><p>Credits: +0.01 answer, +0.01 ask, +0.001/hour mining</p></body></html>")
            return
        if path == "/status":
            online = len([w for w, info in state["workers"].items() if time.time() - info.get("last_seen", 0) < 90])
            self._json(200, {"version": VERSION, "pending": len(state["pending"]), "assigned": len(state["assigned"]), "completed": len(state["completed"]), "workers_online": online, "credit_rates": {"answer": CREDIT_ANSWER, "ask": CREDIT_ASK, "hour_mining": CREDIT_HOUR}})
            return
        if path == "/credits":
            uid = (qs.get("user_id") or qs.get("worker_id") or [""])[0]
            if not uid:
                self._json(200, {"credits": state["credits"]})
            else:
                self._json(200, {"user_id": uid, "balance": get_balance(uid)})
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
            touch_worker(worker_id, machine)
            save_state()
            if not state["pending"]:
                self._json(200, {"job": None, "credits": get_balance(worker_id)})
                return
            job = state["pending"].pop(0)
            job["status"] = "assigned"
            state["assigned"][job["id"]] = {"job": job, "worker_id": worker_id, "assigned_at": datetime.now().isoformat()}
            save_state()
            self._json(200, {"job": job, "credits": get_balance(worker_id)})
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
            user_id = (data.get("user_id") or data.get("worker_id") or "").strip()
            job = add_job(question, "inference")
            credits_ask = False
            if user_id:
                add_credits(user_id, CREDIT_ASK, "asked a question")
                credits_ask = True
                save_state()
            self._json(200, {"job_id": job["id"], "status": "queued", "credits_ask": credits_ask, "balance": get_balance(user_id) if user_id else None})
            return
        if path == "/result":
            job_id = data.get("job_id")
            result = data.get("result")
            worker_id = data.get("worker_id", "anonymous")
            if not job_id or result is None:
                self._json(400, {"error": "job_id and result required"})
                return
            state["assigned"].pop(job_id, None)
            entry = {"job_id": job_id, "result": result, "worker_id": worker_id, "completed_at": datetime.now().isoformat()}
            state["completed"].append(entry)
            state["answers"][job_id] = result if isinstance(result, dict) else {"answer": str(result)}
            add_credits(worker_id, CREDIT_ANSWER, f"answered {job_id}")
            (RESULTS_DIR / f"{job_id}.json").write_text(json.dumps(entry, indent=2))
            save_state()
            self._json(200, {"ok": True, "credits_earned": CREDIT_ANSWER, "balance": get_balance(worker_id)})
            return
        if path == "/add_job":
            prompt = (data.get("prompt") or "").strip()
            if not prompt:
                self._json(400, {"error": "prompt required"})
                return
            self._json(200, {"job": add_job(prompt)})
            return
        self._json(404, {"error": "not found"})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8742)
    args = parser.parse_args()
    load_state()
    server = HTTPServer((args.host, args.port), Handler)
    print(f"RAMduck Owner Server v{VERSION} on http://{args.host}:{args.port}/")
    print(f"Credits: +{CREDIT_ANSWER} answer, +{CREDIT_ASK} ask, +{CREDIT_HOUR}/hour mining")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        save_state()


if __name__ == "__main__":
    main()
