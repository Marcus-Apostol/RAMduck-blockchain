#!/usr/bin/env bash
# RAMduck Node Installer v0.3
# Installs the desktop app so people can offer computer power with a real interface.

set -e

echo "=========================================="
echo "  RAMduck Node Installer v0.3"
echo "  Desktop App – Offer power → earn credits"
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

# Copy both the GUI app and the CLI worker
cp "$SCRIPT_DIR/app.py" "$INSTALL_DIR/ramduck-app"
cp "$SCRIPT_DIR/worker.py" "$INSTALL_DIR/ramduck"
chmod +x "$INSTALL_DIR/ramduck-app" "$INSTALL_DIR/ramduck"

echo "Installing dependency (psutil)..."
$PYTHON -m pip install --user -q psutil 2>/dev/null || $PYTHON -m pip install -q psutil

# Create a simple launcher script
cat > "$INSTALL_DIR/ramduck-gui" << 'EOF'
#!/usr/bin/env bash
python3 "$HOME/.ramduck/bin/ramduck-app" "$@"
EOF
chmod +x "$INSTALL_DIR/ramduck-gui"

echo
echo "Installation complete!"
echo
echo "To open the desktop app:"
echo "  python3 $INSTALL_DIR/ramduck-app"
echo
echo "Or add to your PATH:"
echo "  export PATH=\"\$HOME/.ramduck/bin:\$PATH\""
echo "  then run:  ramduck-gui"
echo
echo "------------------------------------------"
echo "Next steps after opening the app:"
echo "  1. Click \u201cRegister Machine\u201d and follow the steps"
echo "  2. Click \u201cStart Offering Power\u201d"
echo "  3. Optionally run a Test Job"
echo "------------------------------------------"
echo
echo "Data folder: $HOME/.ramduck"
echo
