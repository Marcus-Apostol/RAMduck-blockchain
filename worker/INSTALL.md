# Install RAMduck Node (v0.2)

This is the software people install on their computers to **give processing power** and earn credits.

## Requirements
- Python 3.8 or newer
- Internet connection (for later job fetching)

## Easy install (Linux / macOS)

```bash
# 1. Get the code
git clone https://github.com/Marcus-Apostol/RAMduck-blockchain.git
cd RAMduck-blockchain/worker

# 2. Run the installer
chmod +x install.sh
./install.sh
```

The installer puts the program in `~/.ramduck/bin/ramduck`.

Then add it to your PATH (optional but recommended):

```bash
echo 'export PATH="$HOME/.ramduck/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

## Manual install (any OS including Windows)

```bash
git clone https://github.com/Marcus-Apostol/RAMduck-blockchain.git
cd RAMduck-blockchain/worker
pip install -r requirements.txt
```

Run with:

```bash
python worker.py register
python worker.py start
python worker.py demo
python worker.py status
```

On Windows you can also double-click `worker.py` after installing Python, or create a shortcut.

## After installation – how to give power

1. **Register your machine**
   ```bash
   ramduck register
   ```
   (or `python worker.py register`)
   Copy the printed machine string and call `registerContributor` on the RAMduckJobs contract with MetaMask.

2. **Start offering power**
   ```bash
   ramduck start
   ```
   Leave this running. Your computer is now available to the network.

3. **Do a test job**
   ```bash
   ramduck demo
   ```
   Send the resulting hash to the network owner so they can reward you with credits.

4. **Check status anytime**
   ```bash
   ramduck status
   ```

## Data location
All config, status and job results are stored in:
- Linux/macOS: `~/.ramduck/`
- Windows: `C:\Users\<you>\.ramduck\`

## Uninstall
Just delete the `~/.ramduck` folder and remove the PATH line if you added it.
