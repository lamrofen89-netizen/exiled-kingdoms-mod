#!/data/data/com.termux/files/usr/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Forge Java Core: test + DEX build ==="
bash run-tests.sh
bash run-d8.sh

echo
echo "=== BUILD COMPLETE ==="
echo "DEX files are in: $SCRIPT_DIR/build/dex"
echo "This output is not yet integrated into the game's APK."

# Automatically copy DEX to Android Downloads when Termux storage access is configured.
DOWNLOADS="$HOME/storage/downloads"
DEST="$DOWNLOADS/Forge"

if [ -d "$DOWNLOADS" ]; then
    mkdir -p "$DEST"
    cp -f "$SCRIPT_DIR/build/dex/classes.dex" "$DEST/classes.dex"
    echo
    echo "=== AUTOMATIC COPY ==="
    echo "Copied classes.dex to: $DEST/classes.dex"
else
    echo
    echo "=== COPY SKIPPED ==="
    echo "Termux shared-storage access is not configured."
    echo "Run termux-setup-storage once, grant Android permission, then rebuild."
fi
