# RAMduck Blockchain v0.8

**Contributors give power and can ask the AI. Jobs are automatic. Credits are automatic.**

## Credit rates (automatic)

| Action | Credits |
|--------|---------|
| Answer a question | **+0.01** |
| Ask a question | **+0.01** |
| Each continuous hour mining | **+0.001** |

## How to run

### Owner (you)
```bash
cd owner
python server.py
```
Open http://127.0.0.1:8742/ to ask the AI. Questions become jobs automatically.

### Contributors
```bash
cd worker
pip install torch transformers
python app.py
```
- **Start Offering Power** → answer jobs + earn hourly mining credits  
- **Ask the AI** → use the network AI + earn ask credits  
- Set server URL if not on the same machine  

## Status

Automatic jobs, ask UI, contributor app, and automatic credits are working.  
On-chain minting of the same balances is optional next.

Repo: https://github.com/Marcus-Apostol/RAMduck-blockchain
