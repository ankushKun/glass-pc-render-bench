#!/bin/zsh
# setup.sh   gets the engines at the measured versions, builds the scene and compiles the Bloodshot films.
# Needs: Apple Silicon Mac with Xcode command line tools, Blender 5.3, Node 22+, uv, ffmpeg, git.
set -e
cd ${0:a:h}
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
DEV=95dba6529a6bc4bb63fb4235ddf598bb62b647b9

echo "== three.js"
npm ci --legacy-peer-deps --no-audit --no-fund
npx playwright-core install chromium-headless-shell

echo "== scene"
mkdir -p job
uv run -q --no-project --with pillow,numpy python scene/paint.py job
$BLENDER -b --factory-startup -P scene/build.py -- job | grep -E "SCENE|GLB|Error"

echo "== Bloodshot"
engine() { # folder, tag or commit
  if [[ ! -d engines/$1 ]]; then
    git init -q engines/$1
    git -C engines/$1 fetch -q --depth 1 https://github.com/anomalyco/bloodshot $2
    git -C engines/$1 checkout -q FETCH_HEAD
  fi
  (cd engines/$1 && ./scripts/bloodshot setup)
  uv run -q --no-project --with numpy python render/mkblood.py $1 job
  (cd engines/$1 && ./scripts/bloodshot build bench)
}
engine stable v0.1.1 & A=$!
engine dev $DEV & B=$!
wait $A
wait $B
echo "ready: python3 render/bench.py plans/1-quality.json"
