#!/usr/bin/env python3
"""
RAMduck Node – Desktop App (v0.4)
Real AI execution: the app can run a lightweight language model
on the contributor's computer and return actual generated text.
"""

import json
import time
import hashlib
import platform
import threading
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

# ── Paths ──────────────────────────────────────────────────────────
DATA_DIR = Path.home() / ".ramduck"
CONFIG_FILE = DATA_DIR / "config.json"
STATUS_FILE = DATA_DIR / "status.json"
RESULTS_DIR = DATA_DIR / "results"
VERSION = "0.4.0"

DATA_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)

# Will be loaded on first AI job
_ai_pipeline = None
_ai_available = None  # None = not checked yet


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


def save_status(state: str, extra: dict = None):
    data = {"state": state, "updated_at": datetime.now().isoformat()}
    if extra:
        data.update(extra)
    STATUS_FILE.write_text(json.dumps(data, indent=2))


def check_ai_available() -> tuple:
    """Return (ok, message). Tries to import transformers."""
    global _ai_available
    try:
        import transformers  # noqa: F401
        import torch  # noqa: F401
        _ai_available = True
        return True, "AI libraries ready"
    except ImportError:
        _ai_available = False
        return False, (
            "AI libraries not installed.\n\n"
            "To enable real AI jobs run:\n"
            "  pip install torch transformers\n\n"
            "(This downloads ~200–500 MB once.)"
        )


def load_ai_model(progress_callback=None):
    """Load a tiny GPT-2 style model for text generation."""
    global _ai_pipeline
    if _ai_pipeline is not None:
        return _ai_pipeline

    from transformers import pipeline

    if progress_callback:
        progress_callback("Downloading / loading tiny language model (first time only)…")

    # Very small model that works on CPU and normal machines
    _ai_pipeline = pipeline(
        "text-generation",
        model="sshleifer/tiny-gpt2",
        framework="pt",
    )
    if progress_callback:
        progress_callback("Model ready.")
    return _ai_pipeline


def run_ai_job(prompt: str, progress_callback=None) -> dict:
    """
    Run a real (lightweight) text-generation job on this machine.
    Returns a dict with generated text and a result hash.
    """
    ok, msg = check_ai_available()
    if not ok:
        raise RuntimeError(msg)

    pipe = load_ai_model(progress_callback)

    if progress_callback:
        progress_callback(f"Running AI on prompt: {prompt[:60]}…")

    # Keep generation short so it finishes quickly on CPU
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
    result_hash = hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()[:24]
    result["result_hash"] = result_hash
    return result


class RAMduckApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"RAMduck Node  v{VERSION}")
        self.geometry("680x580")
        self.minsize(600, 500)
        self.configure(bg="#0f1117")

        self.is_running = False
        self.stop_event = threading.Event()
        self.job_count = len(list(RESULTS_DIR.glob("result_*.json")))
        self.ai_busy = False

        self._build_ui()
        self._refresh_status()
        self._check_ai_on_start()

    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        bg = "#0f1117"
        card = "#1a1d27"
        accent = "#3b82f6"
        text = "#e2e8f0"
        muted = "#94a3b8"
        red = "#ef4444"

        style.configure(".", background=bg, foreground=text, font=("Segoe UI", 10))
        style.configure("Card.TFrame", background=card)
        style.configure("Title.TLabel", background=bg, foreground=text, font=("Segoe UI", 16, "bold"))
        style.configure("Muted.TLabel", background=card, foreground=muted, font=("Segoe UI", 9))
        style.configure("Value.TLabel", background=card, foreground=text, font=("Segoe UI", 10))

        # Header
        header = ttk.Frame(self, style="Card.TFrame")
        header.pack(fill="x", padx=16, pady=(16, 8))

        ttk.Label(header, text="RAMduck Node", style="Title.TLabel",
                  background=card).pack(side="left", padx=12, pady=10)
        self.status_dot = tk.Label(header, text="\u25cf OFFLINE", fg=red, bg=card,
                                   font=("Segoe UI", 10, "bold"))
        self.status_dot.pack(side="right", padx=12)

        # Machine info
        info_card = ttk.Frame(self, style="Card.TFrame")
        info_card.pack(fill="x", padx=16, pady=8)

        ttk.Label(info_card, text="YOUR COMPUTER", style="Muted.TLabel").pack(
            anchor="w", padx=12, pady=(10, 2))
        self.machine_label = ttk.Label(info_card, text=get_machine_info(),
                                       style="Value.TLabel", wraplength=620)
        self.machine_label.pack(anchor="w", padx=12, pady=(0, 4))

        self.ai_status_label = ttk.Label(info_card, text="AI: checking\u2026",
                                         style="Muted.TLabel")
        self.ai_status_label.pack(anchor="w", padx=12, pady=(0, 10))

        # Actions
        action_card = ttk.Frame(self, style="Card.TFrame")
        action_card.pack(fill="x", padx=16, pady=8)

        btn_frame = ttk.Frame(action_card, style="Card.TFrame")
        btn_frame.pack(fill="x", padx=12, pady=12)

        self.btn_start = tk.Button(
            btn_frame, text="\u25b6  Start Offering Power",
            command=self.toggle_run,
            bg=accent, fg="white", activebackground="#2563eb",
            font=("Segoe UI", 11, "bold"), relief="flat", padx=14, pady=8,
            cursor="hand2"
        )
        self.btn_start.pack(side="left", padx=(0, 6))

        self.btn_ai = tk.Button(
            btn_frame, text="\u25b6 Run AI Job",
            command=self.run_ai_job_ui,
            bg="#059669", fg="white", activebackground="#047857",
            font=("Segoe UI", 10, "bold"), relief="flat", padx=12, pady=8,
            cursor="hand2"
        )
        self.btn_ai.pack(side="left", padx=4)

        self.btn_register = tk.Button(
            btn_frame, text="Register Machine",
            command=self.show_register,
            bg="#334155", fg="white", activebackground="#475569",
            font=("Segoe UI", 10), relief="flat", padx=12, pady=8,
            cursor="hand2"
        )
        self.btn_register.pack(side="left", padx=4)

        # Prompt input for AI jobs
        prompt_frame = ttk.Frame(action_card, style="Card.TFrame")
        prompt_frame.pack(fill="x", padx=12, pady=(0, 12))

        ttk.Label(prompt_frame, text="AI prompt (for Run AI Job):", style="Muted.TLabel").pack(anchor="w")
        self.prompt_entry = tk.Entry(
            prompt_frame, bg="#0f1117", fg="#e2e8f0", insertbackground="white",
            font=("Segoe UI", 10), relief="flat"
        )
        self.prompt_entry.pack(fill="x", pady=(4, 0))
        self.prompt_entry.insert(0, "The future of decentralized AI is")

        # Stats
        stats = ttk.Frame(self, style="Card.TFrame")
        stats.pack(fill="x", padx=16, pady=8)

        self.jobs_label = ttk.Label(stats, text=f"Jobs completed: {self.job_count}",
                                    style="Value.TLabel")
        self.jobs_label.pack(side="left", padx=12, pady=10)

        self.wallet_label = ttk.Label(stats, text="Wallet: not set", style="Muted.TLabel")
        self.wallet_label.pack(side="right", padx=12, pady=10)

        # Log
        log_card = ttk.Frame(self, style="Card.TFrame")
        log_card.pack(fill="both", expand=True, padx=16, pady=(8, 16))

        ttk.Label(log_card, text="ACTIVITY LOG", style="Muted.TLabel").pack(
            anchor="w", padx=12, pady=(8, 2))

        self.log = scrolledtext.ScrolledText(
            log_card, height=11, bg="#111827", fg="#e2e8f0",
            insertbackground="white", font=("Consolas", 9),
            relief="flat", borderwidth=0
        )
        self.log.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.log.configure(state="disabled")

        self._log("RAMduck Node v0.4 ready. Real AI jobs are now supported.")

        footer = ttk.Label(self, text=f"v{VERSION}  \u2022  Data: {DATA_DIR}",
                           style="Muted.TLabel", background="#0f1117")
        footer.pack(pady=(0, 8))

        cfg = load_config()
        if cfg.get("wallet"):
            self.wallet_label.configure(
                text=f"Wallet: {cfg['wallet'][:10]}\u2026{cfg['wallet'][-6:]}"
            )

    def _log(self, msg: str):
        self.log.configure(state="normal")
        ts = datetime.now().strftime("%H:%M:%S")
        self.log.insert("end", f"[{ts}]  {msg}\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _refresh_status(self):
        if self.is_running:
            self.status_dot.configure(text="\u25cf ONLINE", fg="#22c55e")
            self.btn_start.configure(text="\u25a0  Stop Offering Power", bg="#ef4444",
                                     activebackground="#dc2626")
        else:
            self.status_dot.configure(text="\u25cf OFFLINE", fg="#ef4444")
            self.btn_start.configure(text="\u25b6  Start Offering Power", bg="#3b82f6",
                                     activebackground="#2563eb")

    def _check_ai_on_start(self):
        def check():
            ok, msg = check_ai_available()
            def update():
                if ok:
                    self.ai_status_label.configure(text="AI: ready (tiny language model)")
                    self._log("AI libraries found. You can run real AI jobs.")
                else:
                    self.ai_status_label.configure(text="AI: not installed (see log)")
                    self._log("AI libraries missing. Install with:  pip install torch transformers")
            self.after(0, update)
        threading.Thread(target=check, daemon=True).start()

    def toggle_run(self):
        if self.is_running:
            self.stop_event.set()
            self.is_running = False
            save_status("offline")
            self._log("Node stopped. You are no longer offering power.")
            self._refresh_status()
        else:
            self.stop_event.clear()
            self.is_running = True
            save_status("online", {"started_at": datetime.now().isoformat()})
            self._log("Node started. Your computer is available for AI jobs.")
            self._refresh_status()
            threading.Thread(target=self._heartbeat_loop, daemon=True).start()

    def _heartbeat_loop(self):
        while not self.stop_event.is_set():
            save_status("online", {"heartbeat": datetime.now().isoformat()})
            time.sleep(20)

    def run_ai_job_ui(self):
        if self.ai_busy:
            return
        prompt = self.prompt_entry.get().strip()
        if not prompt:
            messagebox.showwarning("No prompt", "Please enter a prompt for the AI job.")
            return

        self.ai_busy = True
        self.btn_ai.configure(state="disabled", text="Running AI\u2026")
        self._log(f"Starting real AI job with prompt: {prompt[:50]}\u2026")

        def work():
            try:
                def progress(msg):
                    self.after(0, lambda m=msg: self._log(m))

                result = run_ai_job(prompt, progress_callback=progress)

                path = RESULTS_DIR / f"result_ai_{int(time.time())}.json"
                path.write_text(json.dumps(result, indent=2))
                self.job_count += 1

                def done():
                    self._log(f"AI job finished. Hash: {result['result_hash']}")
                    self._log(f"Generated: {result['generated_text'][:120]}\u2026")
                    self.jobs_label.configure(text=f"Jobs completed: {self.job_count}")
                    self.btn_ai.configure(state="normal", text="\u25b6 Run AI Job")
                    self.ai_busy = False
                    messagebox.showinfo(
                        "AI Job Complete",
                        f"Result hash:\n{result['result_hash']}\n\n"
                        f"Generated text:\n{result['generated_text'][:300]}\n\n"
                        "Send the hash to the network owner to receive credits."
                    )
                self.after(0, done)

            except Exception as e:
                def fail():
                    self._log(f"AI job failed: {e}")
                    self.btn_ai.configure(state="normal", text="\u25b6 Run AI Job")
                    self.ai_busy = False
                    messagebox.showerror("AI Job Failed", str(e))
                self.after(0, fail)

        threading.Thread(target=work, daemon=True).start()

    def show_register(self):
        info = get_machine_info()
        win = tk.Toplevel(self)
        win.title("Register Your Machine")
        win.geometry("520x280")
        win.configure(bg="#1a1d27")
        win.transient(self)
        win.grab_set()

        tk.Label(win, text="Register this computer on the blockchain",
                 bg="#1a1d27", fg="#e2e8f0",
                 font=("Segoe UI", 12, "bold")).pack(pady=(16, 8))

        tk.Label(win, text="1. Open the RAMduckJobs contract on the explorer\n"
                           "2. Connect the wallet that should receive credits\n"
                           "3. Call  registerContributor  and paste the text below",
                 bg="#1a1d27", fg="#94a3b8", justify="left",
                 font=("Segoe UI", 9)).pack(padx=16, anchor="w")

        text = tk.Text(win, height=3, bg="#0f1117", fg="#e2e8f0",
                       font=("Consolas", 9), relief="flat", wrap="word")
        text.pack(fill="x", padx=16, pady=12)
        text.insert("1.0", info)
        text.configure(state="disabled")

        def copy():
            self.clipboard_clear()
            self.clipboard_append(info)
            messagebox.showinfo("Copied", "Machine info copied to clipboard.")

        tk.Button(win, text="Copy to Clipboard", command=copy,
                  bg="#3b82f6", fg="white", relief="flat",
                  font=("Segoe UI", 10, "bold"), padx=12, pady=6,
                  cursor="hand2").pack(pady=8)

        self._log("Registration window opened.")


def main():
    app = RAMduckApp()
    app.mainloop()


if __name__ == "__main__":
    main()
