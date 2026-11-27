# RAMduck Blockchain v0.1

**People give their computer power. They earn credits. Credits run AI.**

This is the first usable version (v0.1).

---

## What works in v0.1

- Smart contracts for **Credits** and **Jobs + Contributor registration**
- Anyone can register their computer on the contract
- Owner (you) can create jobs, assign them, and mark them complete
- Simple **Python worker** that people run on their computers to offer power
- Clear documentation of the full system

This is still a **centralized-coordinator MVP**. You (the owner of the contracts) control job assignment and credit minting. Later versions will decentralize matching and verification.

---

## How people give you their computer power

1. They install Python and the worker.
2. They run the worker to see their machine info.
3. They call `registerContributor` on the Jobs contract (using MetaMask or similar) with that machine info.
4. When you have a job, you assign their address.
5. They run the worker with `--demo` (or a real job later).
6. They send you the result hash.
7. You mark the job complete and mint credits to them with the Credits contract.

---

## Project structure

```
RAMduck/
├── README.md
├── contracts/
│   ├── RAMduckCredits.sol    ← credit balances & minting
│   └── RAMduckJobs.sol       ← jobs + contributor registry
├── worker/
│   └── worker.py             ← software people run on their PCs
├── docs/
│   ├── 01-vision.md
│   ├── 02-credit-system.md
│   ├── 03-architecture.md
│   ├── 04-roadmap.md
│   └── 05-getting-started.md
└── scripts/                  ← deployment helpers (coming)
```

---

## Quick start for contributors

```bash
# 1. Get the code
git clone https://github.com/Marcus-Apostol/RAMduck-blockchain.git
cd RAMduck-blockchain/worker

# 2. Install basic dependency
pip install psutil

# 3. See your machine info (for registration)
python worker.py --register-only

# 4. Contribute a demo job
python worker.py --demo --job-id 1 --description "Test AI task"
```

Then register the machine on the blockchain using the printed string.

---

## For the owner (you)

1. Deploy the two contracts to a testnet (Base Sepolia, Arbitrum Sepolia, etc.).
2. Keep the owner key safe – only you can mint credits and assign/complete jobs.
3. When people register, you see them in the contributor list.
4. Create jobs, assign machines, verify results, mint credits.

---

## Status

**v0.1 – Foundation + first working pieces**  
Ready for local testing and first testnet deployment.

Next: real model execution in the worker, simple web UI, and automated reward flow.
