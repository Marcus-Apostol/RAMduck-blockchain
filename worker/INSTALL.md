# Install RAMduck Node – Desktop App (v0.3)

People install this software on their computer to **offer processing power** and earn credits.  
v0.3 gives them a real graphical app instead of the terminal.

## Requirements
- Python 3.8 or newer (comes with tkinter on Windows & macOS)
- On Linux you may need: `sudo apt install python3-tk`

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

Or add to PATH and run `ramduck-gui`.

## Manual install (Windows & any OS)

1. Install Python from https://www.python.org/downloads/  
   (make sure \u201cAdd Python to PATH\u201d is checked on Windows)

2. Download or clone the repo, then:

```bash
cd RAMduck-blockchain/worker
pip install -r requirements.txt
python app.py
```

That opens the desktop application.

## What the app does

- Shows your computer\u2019s hardware info
- **Register Machine** \u2192 gives you the exact text to paste into the blockchain contract
- **Start Offering Power** \u2192 puts your computer online so the network can use it
- **Run Test Job** \u2192 does a contribution and shows you the result hash to send for credits
- Live activity log and status (ONLINE / OFFLINE)

All data is stored in `~/.ramduck` (or `C:\Users\<you>\.ramduck` on Windows).

## Uninstall
Delete the folder `~/.ramduck` (or the Windows equivalent).
