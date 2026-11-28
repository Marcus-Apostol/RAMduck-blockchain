# Getting Started (v0.5)

## If you are a contributor
1. Install the app (see `worker/INSTALL.md`)
2. Run `python app.py`
3. Click **Start Offering Power**
4. (Optional) Run an AI job when asked
5. Earn credits when the owner accepts your work

## If you are the owner (you)
1. Keep the contributor app available so others can install it
2. On your own computer run:
   ```bash
   cd owner
   python coordinator.py
   ```
3. Create jobs with `run <your prompt>`
4. Later versions will automatically send those jobs to everyone who is online and bring the results back to you so you can train and run the shared AI with their combined power.
