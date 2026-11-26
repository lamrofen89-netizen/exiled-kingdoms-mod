#!/data/data/com.termux/files/usr/bin/bash

set -e

cd "$(dirname "$0")"

echo "=== Forge Java Core Tests ==="

mkdir -p build/classes build/test-classes

echo "[1/3] Compiling main sources..."
find src/main/java -name "*.java" > sources.txt
javac --release 8 -d build/classes @sources.txt

echo "[2/3] Compiling test sources..."
find src/test/java -name "*.java" > test-sources.txt
javac --release 8 -cp build/classes -d build/test-classes @test-sources.txt

echo "[3/3] Running tests..."
java -cp build/classes:build/test-classes net.fdgames.mod.forge.ForgeParameterCoreTest
java -cp build/classes:build/test-classes net.fdgames.mod.forge.ForgeUpgradeStateTest
java -cp build/classes:build/test-classes net.fdgames.mod.forge.ModuleRegistryTest

echo
echo "=== ALL TESTS PASSED ==="
