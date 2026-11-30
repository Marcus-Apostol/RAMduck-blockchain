# RAMduck — Beta v0.9.9

**Decentralized AI compute network:** contribute computer power, earn credits, run AI jobs.

> **Current release: Beta v0.9.9** for testers.

## Downloads (users)

| Platform | Pack |
|----------|------|
| Windows | [Release v0.9.9](https://github.com/Marcus-Apostol/RAMduck-blockchain/releases/tag/v0.9.9) |
| Mac | same release page |
| Linux | same release page |
| All OS | RAMduck-v0.9.9-Users-AllOS.zip |

Attach the zip files to the **v0.9.9** GitHub Release (Assets).

## Apps

| App | Who | Purpose |
|-----|-----|---------|
| **Worker** | Testers / miners | Mine power, earn credits, run FLAN-T5 jobs |
| **ChatDuck** | Everyone | Chat UI — workers answer |
| **Owner Admin** | Network owner only | Private server |
| **RAMduck Train** | Owner only | Dataset + training rounds |

## Credits (automatic)

| Action | Credits |
|--------|---------|
| Complete a job | **+0.01** |
| Continuous mining hours | **+0.001 × hours** added to each job reward |

## Quick install (Windows users)

1. Install [Python 3](https://www.python.org/downloads/) (tick **Add to PATH**)
2. Extract the Users Windows zip
3. Run `INSTALL.bat` → choose **Y** for AI
4. **Worker** → Start Mining
5. **ChatDuck** → ask a question
6. Save your **24-word security phrase**

### Mac / Linux

```bash
chmod +x install.sh && ./install.sh
./worker/start_worker.sh
./chatduck/start_chatduck.sh
```

Linux also needs: `sudo apt install python3-tk`

## Security phrase

Same 24 words on another PC → same Worker ID and credits.

## Network

Workers auto-read `network.json` (`server_url`).
Default local: `http://127.0.0.1:8742`

## Repo layout

```
owner/     # server, admin, train (owner)
worker/    # miner + AI engine
chatduck/  # public chat app
contracts/ # Solidity sketches
docs/      # design notes
network.json
```

## License / status

Beta software. Expect bugs. Report issues on this repo.
