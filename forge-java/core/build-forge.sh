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
