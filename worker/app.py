#!/usr/bin/env python3
"""
RAMduck Node – Desktop App (v0.3)
A real graphical interface so people can offer their computer power
without using the terminal.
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
VERSION = "0.3.0"

DATA_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)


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


class RAMduckApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"RAMduck Node  v{VERSION}")
        self.geometry("640x520")
        self.minsize(560, 460)
        self.configure(bg="#0f1117")

        self.is_running = False
        self.stop_event = threading.Event()
        self.job_count = len(list(RESULTS_DIR.glob("result_*.json")))

        self._build_ui()
        self._refresh_status()

    # ── UI Construction ────────────────────────────────────────────────
    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        # Dark theme colours
        bg = "#0f1117"
        card = "#1a1d27"
        accent = "#3b82f6"
        text = "#e2e8f0"
        muted = "#94a3b8"
        green = "#22c55e"
        red = "#ef4444"

        style.configure(".", background=bg, foreground=text, font=("Segoe UI", 10))
        style.configure("Card.TFrame", background=card)
        style.configure("Title.TLabel", background=bg, foreground=text, font=("Segoe UI", 16, "bold"))
        style.configure("Muted.TLabel", background=card, foreground=muted, font=("Segoe UI", 9))
        style.configure("Value.TLabel", background=card, foreground=text, font=("Segoe UI", 10))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton", background=[("active", "#2563eb")])

        # Header
        header = ttk.Frame(self, style="Card.TFrame")
        header.pack(fill="x", padx=16, pady=(16, 8))

        ttk.Label(header, text="RAMduck Node", style="Title.TLabel",
                  background=card).pack(side="left", padx=12, pady=10)
        self.status_dot = tk.Label(header, text="\u25cf OFFLINE", fg=red, bg=card,
                                   font=("Segoe UI", 10, "bold"))
        self.status_dot.pack(side="right", padx=12)

        # Machine info card
        info_card = ttk.Frame(self, style="Card.TFrame")
        info_card.pack(fill="x", padx=16, pady=8)

        ttk.Label(info_card, text="YOUR COMPUTER", style="Muted.TLabel").pack(
            anchor="w", padx=12, pady=(10, 2))
        self.machine_label = ttk.Label(info_card, text=get_machine_info(),
                                       style="Value.TLabel", wraplength=580)
        self.machine_label.pack(anchor="w", padx=12, pady=(0, 10))

        # Main actions
        action_card = ttk.Frame(self, style="Card.TFrame")
        action_card.pack(fill="x", padx=16, pady=8)

        btn_frame = ttk.Frame(action_card, style="Card.TFrame")
        btn_frame.pack(fill="x", padx=12, pady=12)

        self.btn_start = tk.Button(
            btn_frame, text="\u25b6  Start Offering Power",
            command=self.toggle_run,
            bg=accent, fg="white", activebackground="#2563eb",
            font=("Segoe UI", 11, "bold"), relief="flat", padx=16, pady=8,
            cursor="hand2"
        )
        self.btn_start.pack(side="left", padx=(0, 8))

        self.btn_demo = tk.Button(
            btn_frame, text="Run Test Job",
            command=self.run_demo,
            bg="#334155", fg="white", activebackground="#475569",
            font=("Segoe UI", 10), relief="flat", padx=12, pady=8,
            cursor="hand2"
        )
        self.btn_demo.pack(side="left", padx=4)

        self.btn_register = tk.Button(
            btn_frame, text="Register Machine",
            command=self.show_register,
            bg="#334155", fg="white", activebackground="#475569",
            font=("Segoe UI", 10), relief="flat", padx=12, pady=8,
            cursor="hand2"
        )
        self.btn_register.pack(side="left", padx=4)

        # Stats
        stats = ttk.Frame(self, style="Card.TFrame")
        stats.pack(fill="x", padx=16, pady=8)

        self.jobs_label = ttk.Label(stats, text=f"Jobs completed: {self.job_count}",
                                    style="Value.TLabel")
        self.jobs_label.pack(side="left", padx=12, pady=10)

        self.wallet_label = ttk.Label(stats, text="Wallet: not set", style="Muted.TLabel")
        self.wallet_label.pack(side="right", padx=12, pady=10)

        # Log area
        log_card = ttk.Frame(self, style="Card.TFrame")
        log_card.pack(fill="both", expand=True, padx=16, pady=(8, 16))

        ttk.Label(log_card, text="ACTIVITY LOG", style="Muted.TLabel").pack(
            anchor="w", padx=12, pady=(8, 2))

        self.log = scrolledtext.ScrolledText(
            log_card, height=10, bg="#111827", fg="#e2e8f0",
            insertbackground="white", font=("Consolas", 9),
            relief="flat", borderwidth=0
        )
        self.log.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.log.configure(state="disabled")

        self._log("RAMduck Node ready. Click \u201cStart Offering Power\u201d to begin.")

        # Footer
        footer = ttk.Label(self, text=f"v{VERSION}  \u2022  Data: {DATA_DIR}",
                           style="Muted.TLabel", background="#0f1117")
        footer.pack(pady=(0, 8))

        # Load saved wallet
        cfg = load_config()
        if cfg.get("wallet"):
            self.wallet_label.configure(text=f"Wallet: {cfg['wallet'][:10]}\u2026{cfg['wallet'][-6:]}")

    # ── Helpers ───────────────────────────────────────────────────────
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

    # ── Actions ───────────────────────────────────────────────────────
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
            self._log("Node started. Your computer is now available to the network.")
            self._refresh_status()
            threading.Thread(target=self._heartbeat_loop, daemon=True).start()

    def _heartbeat_loop(self):
        while not self.stop_event.is_set():
            save_status("online", {"heartbeat": datetime.now().isoformat()})
            time.sleep(20)

    def run_demo(self):
        self.btn_demo.configure(state="disabled")
        self._log("Starting test contribution job\u2026")

        def work():
            for i in range(1, 6):
                self.after(0, lambda i=i: self._log(f"  Computing\u2026 {i}/5"))
                time.sleep(0.7)
            result = f"RAMduck-v0.3 | {datetime.now().isoformat()}"
            result_hash = hashlib.sha256(result.encode()).hexdigest()[:20]
            proof = {
                "job_id": "demo",
                "result_hash": result_hash,
                "machine": get_machine_info(),
                "timestamp": datetime.now().isoformat(),
                "version": VERSION,
            }
            path = RESULTS_DIR / f"result_demo_{int(time.time())}.json"
            path.write_text(json.dumps(proof, indent=2))
            self.job_count += 1

            def done():
                self._log(f"Job finished. Result hash: {result_hash}")
                self._log("Send this hash to the network owner to receive credits.")
                self.jobs_label.configure(text=f"Jobs completed: {self.job_count}")
                self.btn_demo.configure(state="normal")
                messagebox.showinfo(
                    "Job Complete",
                    f"Result hash:\n\n{result_hash}\n\n"
                    "Copy this and send it to the network owner\n"
                    "so they can mint your credits."
                )
            self.after(0, done)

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

        self._log("Registration window opened. Copy the machine string and call registerContributor.")


def main():
    app = RAMduckApp()
    app.mainloop()


if __name__ == "__main__":
    main()
