# RAMduck Blockchain v0.6

**Contributors give power. Jobs are automatic. You use the pooled power to run (and later train) one shared AI.**

---

## How it works now

1. **You** start the owner server on your computer:
   ```bash
   cd owner
   python server.py
   ```
2. **You** create jobs with the coordinator:
   ```bash
   python coordinator.py
   owner> run The future of decentralized AI is
   ```
3. **Contributors** open the desktop app, set your server URL (if not local), and click **Start Offering Power**.
4. Their apps automatically pull jobs, run the AI, and send results back to you.

No manual copy-paste of jobs. The pool works automatically.

---

## Quick start

### On your computer (owner)
```bash
cd owner
python server.py          # terminal 1 – keep running
python coordinator.py     # terminal 2
owner> run Your prompt here
owner> status
```

### On contributor computers
```bash
cd worker
pip install torch transformers   # once
python app.py
```
- Paste your server URL if they are not on the same machine (e.g. `http://YOUR_IP:8742`)
- Click **Start Offering Power**

---

## Status

| Feature                         | Status        |
|---------------------------------|---------------|
| Contributor desktop app         | Working       |
| Real lightweight AI on nodes    | Working       |
| Automatic job pull & result push| Working       |
| Owner server + coordinator      | Working       |
| Shared “one AI” design          | Defined       |
| Full distributed training       | Next phase    |

Repo: https://github.com/Marcus-Apostol/RAMduck-blockchain
