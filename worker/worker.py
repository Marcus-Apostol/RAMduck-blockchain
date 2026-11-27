#!/usr/bin/env python3
"""
RAMduck Node v0.2
Install this software on any computer to offer its processing power
and earn credits that can be used to run AI.

Usage after install:
  ramduck start          # start contributing (runs in foreground)
  ramduck status         # show current status
  ramduck register       # show the string needed to register on-chain
  ramduck demo           # run one test contribution job
"""

import argparse
import json
import time
import hashlib
import platform
import sys
from datetime import datetime
from pathlib import Path

try:
    import psutil
except ImportError:
    print("Missing dependency. Run: pip install psutil")
    sys.exit(1)

# Data directory (created on first run)
DATA_DIR = Path.home() / ".ramduck"
CONFIG_FILE = DATA_DIR / "config.json"
STATUS_FILE = DATA_DIR / "status.json"
RESULTS_DIR = DATA_DIR / "results"

VERSION = "0.2.0"


def ensure_dirs():
    DATA_DIR.mkdir(exist_ok=True)
    RESULTS_DIR.mkdir(exist_ok=True)


def load_config() -> dict:
    ensure_dirs()
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {}


def save_config(cfg: dict):
    ensure_dirs()
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2))


def get_machine_info() -> str:
    cpu = platform.processor() or platform.machine()
    ram_gb = round(psutil.virtual_memory().total / (1024 ** 3), 1)
    cores = psutil.cpu_count(logical=False) or psutil.cpu_count()
    return f"CPU: {cpu} | Cores: {cores} | RAM: {ram_gb} GB | OS: {platform.system()}"


def save_status(status: dict):
    ensure_dirs()
    status["updated_at"] = datetime.now().isoformat()
    STATUS_FILE.write_text(json.dumps(status, indent=2))


def run_demo_job(job_id: str = "demo", description: str = "Test contribution") -> str:
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Starting job {job_id}")
    print(f"  Task: {description}")
    for i in range(1, 6):
        print(f"  Computing... {i}/5")
        time.sleep(0.8)
    result = f"RAMduck-v0.2 result | job={job_id} | time={datetime.now().isoformat()}"
    result_hash = hashlib.sha256(result.encode()).hexdigest()[:20]
    # Save proof
    proof = {
        "job_id": job_id,
        "description": description,
        "result_hash": result_hash,
        "machine": get_machine_info(),
        "timestamp": datetime.now().isoformat(),
        "version": VERSION,
    }
    proof_path = RESULTS_DIR / f"result_{job_id}_{int(time.time())}.json"
    proof_path.write_text(json.dumps(proof, indent=2))
    print(f"  Done. Result hash: {result_hash}")
    print(f"  Proof saved to: {proof_path}")
    return result_hash


def cmd_register():
    """Show the exact string needed to register this machine on the blockchain."""
    info = get_machine_info()
    cfg = load_config()
    print("\n=== Register this computer on RAMduck ===\n")
    print("1. Open the RAMduckJobs contract on the block explorer")
    print("2. Connect the wallet that should receive credits")
    print("3. Call the function:  registerContributor")
    print("4. Paste this exact string as the argument:\n")
    print(f'   "{info}"')
    print()
    if cfg.get("wallet"):
        print(f"Saved wallet: {cfg['wallet']}")
    else:
        print("Tip: after registering, you can save your wallet address with:")
        print("  ramduck config --wallet 0xYourAddress")
    print()


def cmd_status():
    cfg = load_config()
    print("\n=== RAMduck Node Status ===")
    print(f"Version     : {VERSION}")
    print(f"Machine     : {get_machine_info()}")
    print(f"Data folder : {DATA_DIR}")
    if cfg.get("wallet"):
        print(f"Wallet      : {cfg['wallet']}")
    else:
        print("Wallet      : (not set)")
    if STATUS_FILE.exists():
        st = json.loads(STATUS_FILE.read_text())
        print(f"Last status : {st.get('state', 'unknown')} at {st.get('updated_at', '?')}")
    else:
        print("Last status : never started")
    results = list(RESULTS_DIR.glob("result_*.json"))
    print(f"Jobs done   : {len(results)}")
    print()


def cmd_start():
    """Main contribution loop – keeps the computer available."""
    print("=" * 50)
    print(f"  RAMduck Node v{VERSION}")
    print("  Offering computer power → earning credits")
    print("=" * 50)
    print(f"Machine: {get_machine_info()}")
    print(f"Data:    {DATA_DIR}")
    print()
    print("Node is now online and ready for jobs.")
    print("In this version jobs are assigned by the network owner.")
    print("Press Ctrl+C to stop.\n")

    save_status({"state": "online", "started_at": datetime.now().isoformat()})

    try:
        while True:
            # In future versions this will poll a job queue or listen for work.
            # For v0.2 we stay online and wait for manual demo / assignment.
            time.sleep(30)
            save_status({"state": "online", "heartbeat": datetime.now().isoformat()})
    except KeyboardInterrupt:
        print("\nStopping node...")
        save_status({"state": "offline"})
        print("Node stopped. Credits already earned stay in your wallet.")


def cmd_demo():
    print("Running one contribution job (demo mode)...")
    h = run_demo_job("demo", "v0.2 test contribution")
    print("\nSend this result hash to the network owner so they can")
    print("mark the job complete and mint your credits.")
    print(f"Hash: {h}")


def cmd_config(wallet: str = None):
    cfg = load_config()
    if wallet:
        cfg["wallet"] = wallet
        save_config(cfg)
        print(f"Wallet saved: {wallet}")
    else:
        print(json.dumps(cfg, indent=2) if cfg else "No config yet.")


def main():
    parser = argparse.ArgumentParser(
        prog="ramduck",
        description="RAMduck Node – offer your computer power and earn credits"
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("start", help="Start the node and offer power")
    sub.add_parser("status", help="Show node status")
    sub.add_parser("register", help="Show how to register this machine on-chain")
    sub.add_parser("demo", help="Run one test contribution job")

    p_cfg = sub.add_parser("config", help="View or set local config")
    p_cfg.add_argument("--wallet", help="Save your wallet address")

    # Also support the old style flags for compatibility
    parser.add_argument("--demo", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--register-only", action="store_true", help=argparse.SUPPRESS)

    args = parser.parse_args()

    if args.command == "start":
        cmd_start()
    elif args.command == "status":
        cmd_status()
    elif args.command == "register" or args.register_only:
        cmd_register()
    elif args.command == "demo" or args.demo:
        cmd_demo()
    elif args.command == "config":
        cmd_config(getattr(args, "wallet", None))
    else:
        # Default help
        parser.print_help()
        print("\nQuick start:")
        print("  python worker.py register   # get registration string")
        print("  python worker.py start      # offer power")
        print("  python worker.py demo       # do one test job")
        print("  python worker.py status     # check status")


if __name__ == "__main__":
    main()
