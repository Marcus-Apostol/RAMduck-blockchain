# RAMduck Architecture (v0.5 – Pooled Power)

## Goal

Many contributor computers supply power.  
You, on your personal computer, use that combined power to train and run **one shared AI**.

## High-level design

```
Contributors (many machines)
        │
        │  offer power + run assigned tasks
        ▼
   Job / Task Queue  ◄──── Your Coordinator (on your PC)
        │
        │  results come back
        ▼
   Shared AI state (model + training progress)
        │
        └── You train & run the AI using everyone’s power
```

## Components

### 1. Contributor App (what people install)
- Registers the machine
- Stays online and reports availability
- Receives small tasks from you
- Runs the task (inference step or training micro-batch)
- Returns the result
- Earns credits when you accept the work

### 2. Your Coordinator (runs only on your computer)
- Sees which contributors are online
- Splits work (prompts or training steps) across them
- Collects results
- Updates the shared AI
- Tells the blockchain to mint credits

### 3. Smart contracts
- Credit balances
- Contributor registry
- Job / work records (optional on-chain)

### 4. Shared AI
- One model that everyone is helping
- Lives primarily under your control
- Gets faster / better as more power joins

## Current stage (v0.5)

- Contributor app can stay online and run AI tasks you send
- Owner coordinator can distribute simple inference work and collect results
- Training distribution is prepared but starts simple (you still drive the training loop)
- Full automatic gradient aggregation and large-model training come later

## Why this order

Distributed training is hard. We first make reliable distributed **running** of the same AI, then add proper distributed training on top of that foundation.
