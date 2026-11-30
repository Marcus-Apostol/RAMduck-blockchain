# RAMduck — Beta v0.9.9

**Decentralized AI compute network:** contribute computer power, earn credits, run AI jobs.

> **Current release: Beta v0.9.9** for testers.

## Downloads (users / beta testers)

| Platform | Pack |
|----------|------|
| Windows | [RAMduck-v0.9.9-Users-Windows.zip](https://github.com/Marcus-Apostol/RAMduck-blockchain/releases) |
| Mac | [RAMduck-v0.9.9-Users-Mac.zip](https://github.com/Marcus-Apostol/RAMduck-blockchain/releases) |
| Linux | [RAMduck-v0.9.9-Users-Linux.zip](https://github.com/Marcus-Apostol/RAMduck-blockchain/releases) |
| All OS | [RAMduck-v0.9.9-Users-AllOS.zip](https://github.com/Marcus-Apostol/RAMduck-blockchain/releases) |

Attach the zip files to a **v0.9.9** GitHub Release (Assets).

## Apps

| App | Who | Purpose |
|-----|-----|---------|
| **Worker** | Testers / miners | Mine power, earn credits, run FLAN-T5 jobs |
| **ChatDuck** | Everyone | Chat UI — workers answer |
| **Owner Admin** | Network owner only | Private server (toggle workers join) |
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
4. **Worker** → set power → **Start Mining**
5. **ChatDuck** → ask a question
6. Save your **24-word security phrase**

### Mac / Linux

```bash
chmod +x install.sh && ./install.sh
./worker/start_worker.sh
./chatduck/start_chatduck.sh
```

Linux also needs: `sudo apt install python3-tk`

## Security phrase (cross-device)

Same 24 words on another PC → same Worker ID and credits.

1. On PC A open Worker → copy the 24-word phrase
2. On PC B open Worker → Import phrase
3. Both share the same account/credits on the same network

## Network

Workers auto-read `network.json` (`server_url`).  
Default local: `http://127.0.0.1:8742`  
Fallback probes include localhost and the GitHub bootstrap URL.

## Features (v0.9.9)

- FLAN-T5 AI engine (small / base / large by power)
- Case-insensitive + punctuation-insensitive question matching
- 24-word recovery phrase (BIP39 wordlist)
- Bulk train import: `--Question -Answer` format
- Owner server private by default; toggle “workers join this server”
- Auto network join for workers

## Repo layout

```
owner/     # server, admin, train (owner only)
worker/    # miner + AI engine + mnemonic
chatduck/  # public chat app
contracts/ # Solidity sketches
docs/      # design notes
network.json
```

## Owner pack (do not publish to testers)

Keep `RAMduck-v0.9.9-Owner.zip` private. It includes Admin + Train + full source.

## License / status

Beta software. Expect bugs. Report issues on this repo.
