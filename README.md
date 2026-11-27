# RAMduck Blockchain v0.2

**People install software on their computers → give processing power → earn credits → use AI.**

---

## What’s new in v0.2

People can now **install real software** to contribute:

- One-command installer (`install.sh`)
- Simple commands: `ramduck start`, `ramduck register`, `ramduck demo`, `ramduck status`
- Local data folder (`~/.ramduck`) that stores config, status and job results
- Clear install guide for Linux, macOS and Windows

The smart contracts stay the same. The big improvement is the **contributor software**.

---

## How people give you their computer power

### 1. Install the software
```bash
git clone https://github.com/Marcus-Apostol/RAMduck-blockchain.git
cd RAMduck-blockchain/worker
chmod +x install.sh
./install.sh
```

(Or see `worker/INSTALL.md` for Windows / manual install.)

### 2. Register the machine
```bash
ramduck register
```
Copy the printed string and call `registerContributor(...)` on the Jobs contract with MetaMask.

### 3. Start offering power
```bash
ramduck start
```
Leave it running. The computer is now available to the network.

### 4. Test contribution
```bash
ramduck demo
```
Send the result hash to you (the owner). You mark the job complete and mint credits.

---

## Project structure

```
RAMduck/
├── README.md
├── contracts/
│   ├── RAMduckCredits.sol
│   └── RAMduckJobs.sol
├── worker/                     ← the software people install
│   ├── worker.py               ← main program (ramduck)
│   ├── install.sh              ← one-command installer
│   ├── INSTALL.md              ← full install guide
│   └── requirements.txt
└── docs/
    ├── 01-vision.md
    ├── 02-credit-system.md
    ├── 03-architecture.md
    ├── 04-roadmap.md
    └── 05-getting-started.md
```

---

## For the owner (you)

1. Deploy the two contracts to a testnet.
2. Share the GitHub link so people can install the node software.
3. When someone registers, you see them in the contributor list.
4. Create jobs → assign machines → receive result hashes → mint credits.

You stay in control of job assignment and credit minting in this version.

---

## Status

**v0.2 – Installable contributor software**

People can install a real node, register their computer, keep it online, and complete test jobs.

Next major steps:
- Automatic job polling
- Real lightweight AI models inside the worker
- Simple web dashboard for you to manage contributors and jobs
