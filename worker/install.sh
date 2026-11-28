#!/usr/bin/env bash
# RAMduck Node Installer v0.4
# Desktop app that can run real lightweight AI jobs.

set -e

echo "=========================================="
echo "  RAMduck Node Installer v0.4"
echo "  Offer computer power for real AI jobs"
echo "=========================================="
echo

if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required."
    echo "Install it from: https://www.python.org/downloads/"
    exit 1
fi

PYTHON=$(command -v python3)
echo "Using: $PYTHON"
$PYTHON --version
echo

INSTALL_DIR="$HOME/.ramduck/bin"
mkdir -p "$INSTALL_DIR"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cp "$SCRIPT_DIR/app.py" "$INSTALL_DIR/ramduck-app"
cp "$SCRIPT_DIR/worker.py" "$INSTALL_DIR/ramduck" 2>/dev/null || true
chmod +x "$INSTALL_DIR/ramduck-app"

echo "Installing base dependency (psutil)..."
$PYTHON -m pip install --user -q psutil 2>/dev/null || $PYTHON -m pip install -q psutil

cat > "$INSTALL_DIR/ramduck-gui" << 'LAUNCHER'
#!/usr/bin/env bash
python3 "$HOME/.ramduck/bin/ramduck-app" "$@"
LAUNCHER
chmod +x "$INSTALL_DIR/ramduck-gui"

echo
echo "Installation complete!"
echo
echo "Open the app with:"
echo "  python3 $INSTALL_DIR/ramduck-app"
echo
echo "To enable REAL AI jobs (recommended):"
echo "  pip install torch transformers"
echo
echo "Then click \u201cRun AI Job\u201d inside the app."
echo "The first run downloads a small model; after that it works offline."
echo
echo "Data folder: $HOME/.ramduck"
echo
