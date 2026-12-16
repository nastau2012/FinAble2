#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

echo "==> FinAble APK build"
echo "Working dir: $(pwd)"

if ! command -v buildozer >/dev/null 2>&1; then
  echo "ERROR: buildozer not found. Install:"
  echo "  pip3 install --user buildozer cython"
  echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
  exit 1
fi

if ! command -v java >/dev/null 2>&1; then
  echo "ERROR: java not found. Install: sudo apt install openjdk-17-jdk"
  exit 1
fi

if [ ! -f main.py ]; then
  echo "ERROR: main.py not found in $(pwd)"
  exit 1
fi

if [ ! -f buildozer.spec ]; then
  echo "ERROR: buildozer.spec not found"
  exit 1
fi

echo "==> Starting buildozer android debug (first run is LONG)"
buildozer android debug

echo ""
echo "==> Done. APK files:"
ls -la bin/*.apk 2>/dev/null || echo "No apk in bin/ — check log above"
