#!/bin/bash
# Prepares a Linux computer for the generator and checks the package. Python 3.13 is needed for bpy 5.3.1.
#   ./setup.sh           Python packages and checks
#   ./setup.sh godot     also downloads Godot 4.7.2 into tools/
set -e
cd "$(dirname "$0")"
python3 -c 'import sys; assert sys.version_info[:2] == (3, 13), "Python 3.13 is needed"'
command -v gcc > /dev/null || { echo "gcc is needed"; exit 1; }
python3 -m pip install -q numpy scipy pillow shapely mapbox-earcut meshoptimizer==0.2.30a0 bpy==5.3.1
if [ "$1" = godot ]; then
  mkdir -p tools
  curl -L -o tools/godot.zip https://github.com/godotengine/godot/releases/download/4.7.2-stable/Godot_v4.7.2-stable_linux.x86_64.zip
  python3 -m zipfile -e tools/godot.zip tools && chmod +x tools/Godot_v4.7.2-stable_linux.x86_64
fi
(cd studio/generator && python3 -c "import fast, quick")   # compiles the two C helpers
python3 studio/check_vehicles.py vehicles | tail -1
python3 studio/check_transport.py vehicles | tail -1
echo "ready: read CONTINUE.md"
