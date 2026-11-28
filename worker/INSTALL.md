# Install RAMduck Node – Desktop App (v0.4)

People install this software to **offer computer power for real AI jobs** and earn credits.

## Requirements
- Python 3.8 or newer
- On Linux: `sudo apt install python3-tk` (if needed)
- For real AI: ~1–2 GB free disk space (model + libraries)

## Easy install (Linux / macOS)

```bash
git clone https://github.com/Marcus-Apostol/RAMduck-blockchain.git
cd RAMduck-blockchain/worker
chmod +x install.sh
./install.sh
```

Then open the app:

```bash
python3 ~/.ramduck/bin/ramduck-app
```

## Enable real AI (recommended)

```bash
pip install torch transformers
```

The first time you click **Run AI Job** the app will download a tiny language model (~50–100 MB). After that it runs fully offline on your CPU.

## Manual install (Windows)

1. Install Python from python.org (check \u201cAdd to PATH\u201d)
2. Open a terminal in the `worker` folder:

```bash
pip install -r requirements.txt
python app.py
```

## What the app does in v0.4

- Shows your computer info
- **Start Offering Power** \u2192 stays online for the network
- **Run AI Job** \u2192 actually runs a small language model on your machine and returns generated text + a result hash
- **Register Machine** \u2192 gives the text to put on the blockchain
- Activity log and job counter

Results are saved in `~/.ramduck/results/`.

## Uninstall
Delete the folder `~/.ramduck`.
