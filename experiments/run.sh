#!/bin/zsh
# run.sh commits|samples|tree|lamps|faint|held|wool|flat|coat   the experiments behind the Bloodshot issue. Pictures and logs go to out/x
W=${0:a:h:h}
cd $W
BLENDER=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
X=$W/out/x
b=$W/render/blood.sh
blender() { $BLENDER -b --factory-startup -P render/blend.py -- "$@" 2>&1 | grep -E "FRAME|rror:"; }
[[ -d job-nocoat && ( ! -d job-ram || -d job-ram-still ) ]] || python3 experiments/variants.py

case $1 in
  commits) # 1: trace time of five commits between 0.1.1 and dev, there and back again
    C=(${=COMMITS:-5ce2a3b e2838ca ebc2511 cbe59d2 ae373b9}) # COMMITS="abc1234 def5678" times others
    for c in $C; do
      d=engines/c-$c
      if [[ ! -d $d ]]; then
        git init -q $d
        sha=$(curl -s https://api.github.com/repos/anomalyco/bloodshot/commits/$c | python3 -c "import json,sys; print(json.load(sys.stdin)['sha'])")
        git -C $d fetch -q --depth 1 https://github.com/anomalyco/bloodshot $sha
        git -C $d checkout -q FETCH_HEAD
      fi
      if [[ ! -x $d/target/bench ]]; then
        (cd $d && ./scripts/bloodshot setup)
        uv run -q --no-project --with numpy python render/mkblood.py c-$c job
        (cd $d && ./scripts/bloodshot build bench)
      fi
    done
    for v in stable c-$^C dev; do $b $v $X/commits-1-$v 960x540 32 f0,f62,f92; done
    for v in dev c-${(Oa)^C} stable; do $b $v $X/commits-2-$v 960x540 32 f0,f62,f92; done
    $b dev $X/commits-dev-tree-off 960x540 32 f0,f62,f92 BLOODSHOT_LIGHT_TREE=0
    ;;
  samples) # 2: cost of one sample as their number grows
    for n in 32 128 384 768; do
      $b dev $X/samples-dev-$n 960x540 $n f0
      $b stable $X/samples-stable-$n 960x540 $n f0
    done
    ;;
  tree) # 3: the light tree on and off
    for k in 0 1; do $b dev $X/tree-$k 960x540 32 f0,f62,f92 BLOODSHOT_LIGHT_TREE=$k; done
    ;;
  lamps) # 4: the two lamps beside the tank, with them and without
    JOB=job-tank $b dev $X/tank-dev 960x540 96 f62
    blender job-tank $X/tank-blender size=960x540 spp=96 at=62
    node render/three.mjs path job-tank $X/tank-path 960x540 96 62 k=8
    ;;
  faint) # 5: emission 0.0005 on white paint
    JOB=job-faint $b dev $X/faint-dev 960x540 64 f0
    blender job-faint $X/faint-blender size=960x540 spp=96 at=0
    ;;
  held) # flicker with a held camera, at the matched sample counts
    blender job-held $X/held-blender size=960x540 spp=44 at=10,11,12 animseed=1
    for v in stable dev; do JOB=job-held $b $v $X/held-$v 960x540 32 f10,f11,f12 BLOODSHOT_DENOISE_AUX=prefilter; done
    node render/three.mjs path job-held $X/held-path 960x540 64 10,11,12 k=8
    node render/three.mjs fast job-held $X/held-fast 960x540 64 10,11,12
    ;;
  wool) # hair shading and moving hair, and what a sample of wool costs as their number grows. Needs scene/more.sh ram
    export BENCH_AT=,34,
    for v in stable dev; do
      for j in job-ram job-ram-still; do
        JOB=$j $b $v $X/wool-$v-$j-hair 960x540 16 f34
        JOB=$j $b $v $X/wool-$v-$j-plain 960x540 16 f34 BENCH_PLAIN_HAIR=1
      done
    done
    for n in 8 16 32 64; do JOB=job-ram $b dev $X/wool-dev-$n 960x540 $n f34; done
    ;;
  flat) # the same without the flat sample loop. Needs scene/more.sh ram
    for n in 32 64; do JOB=job-ram BENCH_AT=,34, $b dev $X/flat-off-$n 960x540 $n f34 BLOODSHOT_ADAPTIVE_ERROR=0.0001; done
    $b dev $X/flat-off-pc 960x540 32 f0,f62,f92 BLOODSHOT_ADAPTIVE_ERROR=0.0001
    ;;
  coat) # white panels with and without a clear coat
    for j in job job-nocoat; do
      JOB=$j $b dev $X/coat-dev-$j 960x540 96 f0
      blender $j $X/coat-blender-$j size=960x540 spp=96 at=0
    done
    ;;
  *) sed -n 2p $0; exit 1 ;;
esac
