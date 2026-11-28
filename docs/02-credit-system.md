# RAMduck Credit System (v0.8)

Credits are granted **automatically** by the owner server.

## Rates

| Action | Credits |
|--------|---------|
| Answer a question (contribute compute) | **+0.01** |
| Ask a question | **+0.01** |
| Each full hour of continuous mining (offering power) | **+0.001** |

## How it works

1. Contributor leaves **Start Offering Power** on → heartbeats count toward continuous hours.
2. Every full hour in a row without a long offline gap → **+0.001**.
3. When they complete a job (answer) → **+0.01**.
4. When they ask the AI (with their user/worker id) → **+0.01**.

Balances are stored on the owner server (`/credits?user_id=...`).  
Later these can be mirrored on-chain via the Credits contract.

## Continuous mining

- Session starts when the worker comes online.
- If they go offline for more than ~3 minutes, the continuous hour streak resets.
- Only full hours count (1h, 2h, 3h, …).
