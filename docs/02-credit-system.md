# RAMduck Credit System

Credits are earned by giving computer power to the shared AI and can later be used inside the network.

## How credits are earned

1. Contributor installs the app and registers their machine.
2. They click “Start Offering Power” and leave it running.
3. Your coordinator sends work (inference steps or training tasks) to online machines.
4. When a machine finishes its piece of work and the result is accepted, credits are minted to that contributor.

## What credits are for (current direction)

- Reward for contributing power to the shared AI.
- Later: limited ability for contributors to also use the shared AI (optional).

## Rules for v0.5

- You (owner) control when credits are minted.
- Credits start non-transferable or limited so the focus stays on power → AI.
- Amount earned depends on how much useful work the machine completed (time × power × success).

## Simple formula (starting point)

```
Credits = compute units used × base rate × job multiplier
```

You set the rates.
