#!/usr/bin/env python3
"""
RAMduck Node – Desktop App (v0.6)
Automatic jobs: when you Start Offering Power the app polls the
owner server, runs AI work, and sends results back.
"""

import json
import time
import hashlib
import platform
import threading
import urllib.request
import urllib.parse
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
from pathlib import Path

try:
    import psutil
except ImportError:
    import subprocess, sys
    subprocess.check_call([sys.executable, "-m", "pip", "install", "psutil"])
    import psutil

DATA_DIR = Path.home() / ".ramduck"
CONFIG_FILE = DATA_DIR / "config.json"
STATUS_FILE = DATA_DIR / "status.json"
RESULTS_DIR = DATA_DIR / "results"
VERSION = "0.6.0"

DATA_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

DEFAULT_SERVER = "http://127.0.0.1:8742"
_ai_pipeline = None


def get_machine_info() -> str:
    cpu = platform.processor() or platform.machine()
    ram_gb = round(psutil.virtual_memory().total / (1024 ** 3), 1)
    cores = psutil.cpu_count(logical=False) or psutil.cpu_count()
    return f"CPU: {cpu}  |  Cores: {cores}  |  RAM: {ram_gb} GB  |  OS: {platform.system()}"


def load_config() -> dict:
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {}


def save_config(cfg: dict):
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2))


def save_status(state: str, extra=None):
    data = {"state": state, "updated_at": datetime.now().isoformat()}
    if extra:
        data.update(extra)
    STATUS_FILE.write_text(json.dumps(data, indent=2))


def get_worker_id() -> str:
    cfg = load_config()
    if "worker_id" not in cfg:
        cfg["worker_id"] = hashlib.sha256(
            (get_machine_info() + str(time.time())).encode()
        ).hexdigest()[:16]
        save_config(cfg)
    return cfg["worker_id"]


def check_ai_available():
    try:
        import transformers  # noqa
        import torch  # noqa
        return True, "AI ready"
    except ImportError:
        return False, "Install: pip install torch transformers"


def load_ai_model(progress=None):
    global _ai_pipeline
    if _ai_pipeline is not None:
        return _ai_pipeline
    from transformers import pipeline
    if progress:
        progress("Loading tiny language model\u2026")
    _ai_pipeline = pipeline(
        "text-generation",
        model="sshleifer/tiny-gpt2",
        framework="pt",
    )
    if progress:
        progress("Model ready.")
    return _ai_pipeline


def run_ai_job(prompt: str, progress=None) -> dict:
    ok, msg = check_ai_available()
    if not ok:
        raise RuntimeError(msg)
    pipe = load_ai_model(progress)
    if progress:
        progress(f"Running AI: {prompt[:50]}\u2026")
    outputs = pipe(
        prompt,
        max_new_tokens=40,
        do_sample=True,
        temperature=0.8,
        pad_token_id=50256,
    )
    generated = outputs[0]["generated_text"]
    result = {
        "prompt": prompt,
        "generated_text": generated,
        "model": "sshleifer/tiny-gpt2",
        "timestamp": datetime.now().isoformat(),
        "version": VERSION,
        "machine": get_machine_info(),
    }
    result["result_hash"] = hashlib.sha256(
        json.dumps(result, sort_keys=True).encode()
    ).hexdigest()[:24]
    return result


def fetch_job(server: str, worker_id: str):
    q = urllib.parse.urlencode({
        "worker_id": worker_id,
        "machine": get_machine_info()[:120],
    })
    url = f"{server.rstrip('/')}/job?{q}"
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=8) as resp:
        data = json.loads(resp.read().decode())
    return data.get("job")


def post_result(server: str, job_id: str, worker_id: str, result: dict):
    url = f"{server.rstrip('/')}/result"
    body = json.dumps({
        "job_id": job_id,
        "worker_id": worker_id,
        "result": result,
    }).encode()
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())


class RAMduckApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"RAMduck Node  v{VERSION}")
        self.geometry("700x620")
        self.minsize(600, 520)
        self.configure(bg="#0f1117")

        self.is_running = False
        self.stop_event = threading.Event()
        self.job_count = len(list(RESULTS_DIR.glob("result_*.json")))
        self.ai_busy = False
        self.worker_id = get_worker_id()

        cfg = load_config()
        self.server_url = cfg.get("server_url", DEFAULT_SERVER)

        self._build_ui()
        self._refresh_status()
        self._check_ai_on_start()

    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        bg, card, accent, text, muted, red = (
            "#0f1117", "#1a1d27", "#3b82f6", "#e2e8f0", "#94a3b8", "#ef4444"
        )
        style.configure(".", background=bg, foreground=text, font=("Segoe UI", 10))
        style.configure("Card.TFrame", background=card)
        style.configure("Title.TLabel", background=bg, foreground=text, font=("Segoe UI", 16, "bold"))
        style.configure("Muted.TLabel", background=card, foreground=muted, font=("Segoe UI", 9))
        style.configure("Value.TLabel", background=card, foreground=text, font=("Segoe UI", 10))

        header = ttk.Frame(self, style="Card.TFrame")
        header.pack(fill="x", padx=16, pady=(16, 8))
        ttk.Label(header, text="RAMduck Node", style="Title.TLabel",
                  background=card).pack(side="left", padx=12, pady=10)
        self.status_dot = tk.Label(header, text="\u25cf OFFLINE", fg=red, bg=card,
                                   font=("Segoe UI", 10, "bold"))
        self.status_dot.pack(side="right", padx=12)

        info = ttk.Frame(self, style="Card.TFrame")
        info.pack(fill="x", padx=16, pady=8)
        ttk.Label(info, text="YOUR COMPUTER", style="Muted.TLabel").pack(
            anchor="w", padx=12, pady=(10, 2))
        ttk.Label(info, text=get_machine_info(), style="Value.TLabel",
                  wraplength=640).pack(anchor="w", padx=12, pady=(0, 4))
        self.ai_status_label = ttk.Label(info, text="AI: checking\u2026", style="Muted.TLabel")
        self.ai_status_label.pack(anchor="w", padx=12, pady=(0, 4))
        self.server_label = ttk.Label(
            info, text=f"Server: {self.server_url}", style="Muted.TLabel"
        )
        self.server_label.pack(anchor="w", padx=12, pady=(0, 10))

        action = ttk.Frame(self, style="Card.TFrame")
        action.pack(fill="x", padx=16, pady=8)
        btn_frame = ttk.Frame(action, style="Card.TFrame")
        btn_frame.pack(fill="x", padx=12, pady=12)

        self.btn_start = tk.Button(
            btn_frame, text="\u25b6  Start Offering Power",
            command=self.toggle_run, bg=accent, fg="white",
            activebackground="#2563eb", font=("Segoe UI", 11, "bold"),
            relief="flat", padx=14, pady=8, cursor="hand2"
        )
        self.btn_start.pack(side="left", padx=(0, 6))

        self.btn_ai = tk.Button(
            btn_frame, text="\u25b6 Run AI Job (manual)",
            command=self.run_manual_ai, bg="#059669", fg="white",
            activebackground="#047857", font=("Segoe UI", 10),
            relief="flat", padx=12, pady=8, cursor="hand2"
        )
        self.btn_ai.pack(side="left", padx=4)

        self.btn_register = tk.Button(
            btn_frame, text="Register Machine",
            command=self.show_register, bg="#334155", fg="white",
            activebackground="#475569", font=("Segoe UI", 10),
            relief="flat", padx=12, pady=8, cursor="hand2"
        )
        self.btn_register.pack(side="left", padx=4)

        # Server URL setting
        srv = ttk.Frame(action, style="Card.TFrame")
        srv.pack(fill="x", padx=12, pady=(0, 8))
        ttk.Label(srv, text="Owner server URL:", style="Muted.TLabel").pack(anchor="w")
        row = ttk.Frame(srv, style="Card.TFrame")
        row.pack(fill="x", pady=4)
        self.server_entry = tk.Entry(
            row, bg="#0f1117", fg="#e2e8f0", insertbackground="white",
            font=("Segoe UI", 10), relief="flat"
        )
        self.server_entry.pack(side="left", fill="x", expand=True)
        self.server_entry.insert(0, self.server_url)
        tk.Button(
            row, text="Save", command=self.save_server,
            bg="#334155", fg="white", relief="flat", padx=10, cursor="hand2"
        ).pack(side="left", padx=(6, 0))

        # Prompt for manual runs
        pf = ttk.Frame(action, style="Card.TFrame")
        pf.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Label(pf, text="Manual AI prompt:", style="Muted.TLabel").pack(anchor="w")
        self.prompt_entry = tk.Entry(
            pf, bg="#0f1117", fg="#e2e8f0", insertbackground="white",
            font=("Segoe UI", 10), relief="flat"
        )
        self.prompt_entry.pack(fill="x", pady=(4, 0))
        self.prompt_entry.insert(0, "The future of decentralized AI is")

        stats = ttk.Frame(self, style="Card.TFrame")
        stats.pack(fill="x", padx=16, pady=8)
        self.jobs_label = ttk.Label(
            stats, text=f"Jobs completed: {self.job_count}", style="Value.TLabel"
        )
        self.jobs_label.pack(side="left", padx=12, pady=10)

        log_card = ttk.Frame(self, style="Card.TFrame")
        log_card.pack(fill="both", expand=True, padx=16, pady=(8, 16))
        ttk.Label(log_card, text="ACTIVITY LOG", style="Muted.TLabel").pack(
            anchor="w", padx=12, pady=(8, 2))
        self.log = scrolledtext.ScrolledText(
            log_card, height=12, bg="#111827", fg="#e2e8f0",
            insertbackground="white", font=("Consolas", 9), relief="flat"
        )
        self.log.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.log.configure(state="disabled")
        self._log("v0.6 ready. Start Offering Power to receive jobs automatically.")

        ttk.Label(
            self, text=f"v{VERSION}  \u2022  Worker {self.worker_id}",
            style="Muted.TLabel", background="#0f1117"
        ).pack(pady=(0, 8))

    def _log(self, msg: str):
        self.log.configure(state="normal")
        self.log.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}]  {msg}\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _refresh_status(self):
        if self.is_running:
            self.status_dot.configure(text="\u25cf ONLINE", fg="#22c55e")
            self.btn_start.configure(
                text="\u25a0  Stop Offering Power", bg="#ef4444", activebackground="#dc2626"
            )
        else:
            self.status_dot.configure(text="\u25cf OFFLINE", fg="#ef4444")
            self.btn_start.configure(
                text="\u25b6  Start Offering Power", bg="#3b82f6", activebackground="#2563eb"
            )

    def _check_ai_on_start(self):
        def check():
            ok, _ = check_ai_available()
            def u():
                if ok:
                    self.ai_status_label.configure(text="AI: ready (tiny language model)")
                else:
                    self.ai_status_label.configure(text="AI: install torch + transformers")
            self.after(0, u)
        threading.Thread(target=check, daemon=True).start()

    def save_server(self):
        url = self.server_entry.get().strip().rstrip("/")
        if not url.startswith("http"):
            messagebox.showwarning("Invalid", "URL must start with http:// or https://")
            return
        self.server_url = url
        cfg = load_config()
        cfg["server_url"] = url
        save_config(cfg)
        self.server_label.configure(text=f"Server: {url}")
        self._log(f"Server URL saved: {url}")

    def toggle_run(self):
        if self.is_running:
            self.stop_event.set()
            self.is_running = False
            save_status("offline")
            self._log("Stopped. No longer accepting automatic jobs.")
            self._refresh_status()
        else:
            self.stop_event.clear()
            self.is_running = True
            save_status("online")
            self._log(f"Online. Polling {self.server_url} for jobs\u2026")
            self._refresh_status()
            threading.Thread(target=self._worker_loop, daemon=True).start()

    def _worker_loop(self):
        """Poll owner server for jobs and run them automatically."""
        while not self.stop_event.is_set():
            try:
                job = fetch_job(self.server_url, self.worker_id)
                if job:
                    self.after(0, lambda j=job: self._log(
                        f"Received job {j['id']}: {j.get('prompt', '')[:50]}\u2026"
                    ))
                    def progress(msg):
                        self.after(0, lambda m=msg: self._log(m))
                    result = run_ai_job(job.get("prompt", "Hello"), progress)
                    path = RESULTS_DIR / f"result_{job['id']}.json"
                    path.write_text(json.dumps(result, indent=2))
                    self.job_count += 1
                    post_result(self.server_url, job["id"], self.worker_id, result)
                    self.after(0, lambda: self._log(
                        f"Job {job['id']} done. Hash: {result['result_hash']}"
                    ))
                    self.after(0, lambda: self.jobs_label.configure(
                        text=f"Jobs completed: {self.job_count}"
                    ))
                else:
                    pass
            except Exception as e:
                self.after(0, lambda err=e: self._log(f"Poll error: {err}"))
            for _ in range(15):
                if self.stop_event.is_set():
                    break
                time.sleep(1)

    def run_manual_ai(self):
        if self.ai_busy:
            return
        prompt = self.prompt_entry.get().strip()
        if not prompt:
            messagebox.showwarning("No prompt", "Enter a prompt first.")
            return
        self.ai_busy = True
        self.btn_ai.configure(state="disabled", text="Running\u2026")
        self._log(f"Manual AI job: {prompt[:50]}\u2026")

        def work():
            try:
                def progress(msg):
                    self.after(0, lambda m=msg: self._log(m))
                result = run_ai_job(prompt, progress)
                path = RESULTS_DIR / f"result_manual_{int(time.time())}.json"
                path.write_text(json.dumps(result, indent=2))
                self.job_count += 1
                def done():
                    self._log(f"Done. Hash: {result['result_hash']}")
                    self.jobs_label.configure(text=f"Jobs completed: {self.job_count}")
                    self.btn_ai.configure(state="normal", text="\u25b6 Run AI Job (manual)")
                    self.ai_busy = False
                    messagebox.showinfo(
                        "AI Job Complete",
                        f"Hash: {result['result_hash']}\n\n{result['generated_text'][:250]}"
                    )
                self.after(0, done)
            except Exception as e:
                def fail():
                    self._log(f"Failed: {e}")
                    self.btn_ai.configure(state="normal", text="\u25b6 Run AI Job (manual)")
                    self.ai_busy = False
                    messagebox.showerror("Failed", str(e))
                self.after(0, fail)
        threading.Thread(target=work, daemon=True).start()

    def show_register(self):
        info = get_machine_info()
        win = tk.Toplevel(self)
        win.title("Register Machine")
        win.geometry("520x260")
        win.configure(bg="#1a1d27")
        win.transient(self)
        tk.Label(win, text="Register on the blockchain", bg="#1a1d27", fg="#e2e8f0",
                 font=("Segoe UI", 12, "bold")).pack(pady=(16, 8))
        tk.Label(win, text="Call registerContributor with this text:",
                 bg="#1a1d27", fg="#94a3b8").pack(anchor="w", padx=16)
        text = tk.Text(win, height=3, bg="#0f1117", fg="#e2e8f0",
                       font=("Consolas", 9), relief="flat")
        text.pack(fill="x", padx=16, pady=10)
        text.insert("1.0", info)
        text.configure(state="disabled")
        def copy():
            self.clipboard_clear()
            self.clipboard_append(info)
            messagebox.showinfo("Copied", "Copied to clipboard.")
        tk.Button(win, text="Copy", command=copy, bg="#3b82f6", fg="white",
                  relief="flat", padx=12, pady=6, cursor="hand2").pack(pady=8)


def main():
    RAMduckApp().mainloop()


if __name__ == "__main__":
    main()
