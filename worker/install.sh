#!/usr/bin/env bash
# RAMduck Node Installer v0.2
# Makes the worker easy to install and run on any computer.

set -e

echo "=========================================="
echo "  RAMduck Node Installer v0.2"
echo "  Offer computer power → earn credits"
echo "=========================================="
echo

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not found."
    echo "Please install Python 3 first: https://www.python.org/downloads/"
    exit 1
fi

PYTHON=$(command -v python3)
echo "Using: $PYTHON"
$PYTHON --version
echo

# Create install directory
INSTALL_DIR="$HOME/.ramduck/bin"
mkdir -p "$INSTALL_DIR"

# Copy worker
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp "$SCRIPT_DIR/worker.py" "$INSTALL_DIR/ramduck"
chmod +x "$INSTALL_DIR/ramduck"

# Install dependency
echo "Installing dependency (psutil)..."
$PYTHON -m pip install --user -q psutil || $PYTHON -m pip install -q psutil

# Add to PATH hint
echo
echo "Installation complete!"
echo
echo "To use the software from anywhere, add this to your shell:"
echo "  export PATH=\"\$HOME/.ramduck/bin:\$PATH\""
echo
echo "Or run it directly with:"
echo "  python3 $INSTALL_DIR/ramduck"
echo
echo "------------------------------------------"
echo "Next steps:"
echo "  1. Register your machine:"
echo "       ramduck register"
echo "  2. Start offering power:"
echo "       ramduck start"
echo "  3. Check status:"
echo "       ramduck status"
echo "------------------------------------------"
echo
echo "Data folder: $HOME/.ramduck"
echo
