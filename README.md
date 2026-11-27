# RAMduck Blockchain v0.3

**People install a real desktop app → give computer power → earn credits → use AI.**

---

## What’s new in v0.3

A proper **graphical desktop application** for contributors.

- Dark modern interface (no terminal needed)
- One-click “Start Offering Power”
- “Register Machine” button that shows the exact text for the blockchain
- “Run Test Job” with result hash ready to copy
- Live status (ONLINE / OFFLINE) and activity log
- Still works on Windows, macOS and Linux

The smart contracts remain the same. The big upgrade is the **user experience**.

---

## How people give you their computer power

### 1. Install
```bash
git clone https://github.com/Marcus-Apostol/RAMduck-blockchain.git
cd RAMduck-blockchain/worker
chmod +x install.sh
./install.sh
```

### 2. Open the app
```bash
python3 ~/.ramduck/bin/ramduck-app
```
(or `python app.py` if running from the folder)

### 3. Use the interface
1. Click **Register Machine** → copy the text → call `registerContributor` on the contract
2. Click **Start Offering Power** → computer stays online
3. Click **Run Test Job** → get a result hash → send it to you for credits

Full guide: `worker/INSTALL.md`

---

## Project structure

```
RAMduck/
├── README.md
├── contracts/
│   ├── RAMduckCredits.sol
│   └── RAMduckJobs.sol
├── worker/                     ← software people install
│   ├── app.py                  ← DESKTOP APP (main interface)
│   ├── worker.py               ← command-line version (still available)
│   ├── install.sh
│   ├── INSTALL.md
│   └── requirements.txt
└── docs/
```

---

## For the owner (you)

1. Deploy the contracts to a testnet.
2. Share the GitHub link.
3. People install the app and register.
4. You assign jobs, receive result hashes, mint credits.

---

## Status

**v0.3 – Real desktop app for contributors**

People no longer need the terminal. They get a clean graphical interface to offer their computer power.

Next:
- Automatic job receiving inside the app
- Real AI model execution
- Simple owner dashboard
