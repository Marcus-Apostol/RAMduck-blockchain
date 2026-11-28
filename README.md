# RAMduck Blockchain v0.7

**Contributors give power to answer questions. Anyone (including them) can ask the AI. Jobs are fully automatic — you do not type a command for each question.**

---

## How it works

1. **You** run the server once:
   ```bash
   cd owner
   python server.py
   ```
2. Open **http://127.0.0.1:8742/** in a browser → type a question → Ask AI.  
   Or contributors use **Ask the AI** inside their app.
3. The question **automatically** becomes a job.
4. Every computer that clicked **Start Offering Power** pulls jobs, runs the AI, and sends answers back.
5. The answer appears on the web page / in the app.

You do **not** need to run `run <prompt>` for normal questions.

---

## Contributor app (what people install)

```bash
cd worker
pip install torch transformers
python app.py
```

In the app they can:
- **Start Offering Power** → their computer answers questions for the shared AI
- **Ask the AI** → they use the same AI (network runs the job)
- Set your server URL if they are not on your machine

---

## Owner

```bash
cd owner
python server.py
```

Then open the browser at the printed URL and ask questions, or share that URL.

Optional CLI still exists (`coordinator.py`) if you want it.

---

## Status

| Feature                              | Status   |
|--------------------------------------|----------|
| Automatic jobs from questions        | Working  |
| Web page to ask the AI               | Working  |
| Contributors give power              | Working  |
| Contributors can also ask the AI     | Working  |
| Real lightweight AI on nodes         | Working  |
| Full distributed training            | Later    |

Repo: https://github.com/Marcus-Apostol/RAMduck-blockchain
