#!/data/data/com.termux/files/usr/bin/bash
set -e

cd "$(dirname "$0")"

echo "=== Forge Java Core DEX conversion ==="
if ! command -v d8 >/dev/null 2>&1; then
  echo "ERROR: d8 is not available in PATH."
  exit 1
fi

rm -rf build/dex
mkdir -p build/dex

find build/classes -name "*.class" -type f > classfiles.txt
if [ ! -s classfiles.txt ]; then
  echo "ERROR: no compiled .class files found. Run ./run-tests.sh first."
  exit 1
fi

echo "[1/2] Converting $(wc -l < classfiles.txt) class files..."
d8 --min-api 21 --output build/dex @classfiles.txt

echo "[2/2] DEX output:"
ls -lh build/dex
echo
echo "DEX conversion finished. This does NOT mean the DEX is integrated into the APK."
