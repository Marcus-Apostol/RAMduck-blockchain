# RAMduck Credit System

Credits are the only currency inside the network.  
They are earned by providing compute and spent to run AI jobs.

## Roles

| Role            | What they do                              | What they receive          |
|-----------------|-------------------------------------------|----------------------------|
| Contributor     | Offer CPU/GPU time via a node             | Credits                    |
| User            | Submit AI jobs and pay with credits       | AI results                 |
| Network         | Match jobs, verify work, issue credits    | Small fee (optional later) |

A single person can be both Contributor and User.

---

## Earning credits

1. Contributor registers a machine (or multiple).
2. Machine advertises available resources (CPU cores, GPU type, RAM, bandwidth).
3. Network assigns suitable AI jobs.
4. Machine completes the job and returns the result.
5. Result is verified (see verification section below).
6. Credits are minted to the Contributor’s wallet.

**Credit amount** depends on:
- How much compute was used (time × power)
- Difficulty / priority of the job
- Current supply and demand (simple formula at start)

---

## Spending credits

1. User deposits or already holds credits.
2. User submits a job (prompt + model type + parameters).
3. Credits are locked / burned from the User’s balance.
4. Job is matched to one or more Contributors.
5. When the job succeeds, the result is delivered to the User.
6. Locked credits are released as rewards to the Contributors who did the work.

---

## Verification (anti-cheating)

Early version (MVP):
- Multiple independent nodes run the same job (redundant execution).
- Results are compared. Majority wins.
- Nodes that return wrong results lose reputation / future jobs.

Later improvements:
- Zero-knowledge proofs for certain models
- Cryptographic commitments
- Random challenges and sampling

---

## Credit rules (MVP)

- Credits are non-transferable at the beginning (or limited transfer) so the system stays focused on compute ↔ AI usage.
- Credits cannot be bought with real money in the first version (keeps the loop pure).
- A small percentage of every job can be burned to control inflation (optional).
- New accounts may receive a small starter amount of credits so they can test the system.

---

## Simple formula example (starting point)

```
Credits earned = (compute units used) × (base rate) × (job multiplier)
```

- Compute unit = 1 GPU-minute or equivalent CPU time
- Base rate and multipliers are set by the network and can be adjusted later by governance
