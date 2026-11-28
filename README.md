# RAMduck Blockchain v0.5

**Contributors give computer power. You use that combined power to train and run one shared AI.**

---

## The model

- People install a desktop app and leave it running.
- Their machines only **supply power**.
- On **your** computer you use everyone’s power together to:
  - **Run** the AI
  - **Train** the AI (foundation ready, full distributed training comes next)

All contributors work on the **same** AI. More people online = more power for you.

---

## Two pieces of software

### 1. Contributor App (what other people install)
```bash
cd worker
pip install torch transformers   # for real AI tasks
python app.py
```
They click **Start Offering Power** and can run AI jobs you send.

### 2. Owner Coordinator (only you run this)
```bash
cd owner
python coordinator.py
```
Commands:
- `run <prompt>` – create a job for the shared AI
- `status` – see pending / completed work
- `results` – list results

---

## Current status (v0.5)

| Feature                        | Status          |
|--------------------------------|-----------------|
| Contributor desktop app        | Working         |
| Real lightweight AI on nodes   | Working         |
| Owner coordinator              | Working (basic) |
| Shared “one AI” design         | Defined         |
| Automatic job distribution     | Next            |
| Full distributed training      | Later           |
| Credit minting from results    | Manual for now  |

---

## Project structure

```
RAMduck/
├── README.md
├── contracts/          ← Credits + Jobs contracts
├── worker/             ← App that contributors install
│   ├── app.py
│   ├── install.sh
│   └── …
├── owner/              ← Tools only you run
│   └── coordinator.py
└── docs/
    ├── 01-vision.md
    ├── 02-credit-system.md
    ├── 03-architecture.md
    └── 04-roadmap.md
```

---

## Next steps

1. Deploy the contracts to a testnet.
2. Connect the coordinator so it can automatically push jobs to online contributor apps.
3. Add proper distributed training steps (micro-batches → you aggregate).

Repo: https://github.com/Marcus-Apostol/RAMduck-blockchain
