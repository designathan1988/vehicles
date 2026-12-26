#!/bin/bash
# Fetches the car recordings (Adobe Mixamo) and makes car.pkl from them. They are kept out of this repository:
# Mixamo's movements may be used inside a game, but the raw files must not be passed on.
set -e
cd "$(dirname "$0")"
mkdir -p double-agent
for n in Entering_Car Exiting_Car Driving Climbing_Ladder; do
  [ -s double-agent/$n.fbx ] || curl -fsSL -o double-agent/$n.fbx "https://raw.githubusercontent.com/Kmberry1989/double-agent/main/assets/animations/$n.fbx"
done
python3 ../../generator/fbx_read.py "$PWD/car.pkl" "$PWD"/double-agent/{Entering_Car,Exiting_Car,Driving}.fbx > /dev/null
ls -la car.pkl
