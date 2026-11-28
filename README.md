# RAMduck Blockchain v0.4

**Install the app → offer computer power → run real AI → earn credits.**

---

## What’s new in v0.4

The desktop app can now **actually run AI** on the contributor’s computer.

- Click **Run AI Job**
- A tiny language model runs on the local CPU
- Real generated text is produced
- A result hash is created so you can reward the contributor with credits

The model used is deliberately small (`sshleifer/tiny-gpt2`) so it works on normal laptops without a powerful GPU.

---

## How people contribute power for AI

1. Install the app (see `worker/INSTALL.md`)
2. (Recommended) `pip install torch transformers`
3. Open the app → click **Start Offering Power**
4. Enter a prompt and click **Run AI Job**
5. Send the result hash to the network owner → receive credits

---

## Project structure

```
RAMduck/
├── README.md
├── contracts/
│   ├── RAMduckCredits.sol
│   └── RAMduckJobs.sol
├── worker/
│   ├── app.py              ← Desktop app with real AI
│   ├── worker.py           ← CLI version
│   ├── install.sh
│   ├── INSTALL.md
│   └── requirements.txt
└── docs/
```

---

## Status

**v0.4 – Real lightweight AI execution**

Contributors can install the app and run actual AI text-generation jobs on their own machines.  
Larger models, image generation and training jobs will come in later versions.

Next steps:
- Automatic job assignment from the network
- More model types
- Owner dashboard
