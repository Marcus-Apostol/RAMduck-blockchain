# RAMduck Architecture (MVP)

We start with a **practical MVP**, not a full custom blockchain from day one.  
Building a brand-new Layer-1 is extremely hard and slow.  
Most successful compute networks begin as smart contracts + off-chain workers.

## Chosen approach

**Smart contracts on an existing chain (Ethereum L2 or similar) + off-chain compute nodes.**

| Layer                  | Technology                          | Responsibility                              |
|------------------------|-------------------------------------|---------------------------------------------|
| Settlement & Credits   | Smart contracts (Solidity)          | Credit balances, job escrow, rewards        |
| Job Marketplace        | Smart contracts                     | Job posting, matching, status               |
| Compute Nodes          | Lightweight software (Python/Go)    | Actually run the AI models                  |
| Verification           | Off-chain + on-chain checks         | Confirm results are correct                 |
| User Interface         | Simple web app (later)              | Submit jobs, view credits, manage node      |

### Why this path?
- Much faster to build and test
- Uses battle-tested security of existing chains
- Easy to attract early contributors
- Can later migrate to a custom chain or appchain if needed

---

## Core components

### 1. Credit Token / Accounting
- Tracks how many credits each address owns
- Locks credits when a job is submitted
- Releases credits as rewards when work is verified

### 2. Job Registry
- Users post jobs (description, model type, credit budget)
- Jobs have states: Open → Assigned → Running → Verified → Completed / Failed

### 3. Contributor Registry
- Nodes register themselves with public key + hardware specs
- Network keeps a simple reputation score

### 4. Matching Engine (initially centralized, later decentralized)
- Early version: a coordinator service that assigns jobs
- Later: fully on-chain or peer-to-peer matching

### 5. Worker Software
- Runs on the contributor’s computer
- Pulls assigned jobs, downloads model if needed, executes, uploads result
- Reports back to the contracts

---

## Data flow (happy path)

```
User submits job + locks credits
        ↓
Job appears in marketplace
        ↓
Matching engine assigns job to suitable Contributor(s)
        ↓
Contributor node downloads job + runs AI model
        ↓
Result returned + verified (redundancy or checks)
        ↓
Credits released to Contributor(s)
Result delivered to User
```

---

## Security notes for MVP

- Start with high redundancy (3 nodes run the same job)
- Reputation system: bad results → lower chance of future jobs
- Rate limiting and staking (later) to reduce spam
- Keep the first version small and auditable

---

## Future evolution options

1. Move to a custom appchain (Cosmos SDK / Substrate) for lower fees and custom logic
2. Add zero-knowledge verification for privacy and efficiency
3. Support more model types and larger models
4. Governance token for parameter changes
