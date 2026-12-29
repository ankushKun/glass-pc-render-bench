#!/bin/zsh
# more.sh [leak] [ram]   builds the two simulated scenes. The water takes about 13 minutes and 1.1 GB, the wool a minute and 0.5 GB
set -e
cd ${0:a:h:h}
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
[[ $# -eq 0 ]] && set -- leak ram
for s in "$@"; do
  mkdir -p job-$s
  uv run -q --no-project --with pillow,numpy python scene/paint_more.py job-$s
  if [[ $s == leak ]]; then a=(128); else a=(5200 14); fi
  $BLENDER -b --factory-startup -P scene/$s.py -- job-$s $a | grep -E "SCENE|SIM|WATER|Error"
  for e in stable dev; do uv run -q --no-project --with numpy python render/mkblood.py $e job-$s; done
done
