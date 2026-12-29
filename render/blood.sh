#!/bin/zsh
# blood.sh ENGINE OUT SIZE SAMPLES f0,f62 [VAR=value ...]   stills from one Bloodshot build, with its own timing log in OUT/log.txt
# JOB=folder plays another scene folder. OIDN_LIB points at libOpenImageDenoise.dylib
W=${0:a:h:h}
engine=$1 out=${2:a} size=$3 spp=$4 at=$5
job=${JOB:-$W/job}
job=${job:a}
shift 5
mkdir -p $out
cd $W/engines/$engine
env BENCH_JOB=$job BLOODSHOT_DENOISE=oidn BLOODSHOT_GPU_INFO=1 BLOODSHOT_SPP=$spp \
  BLOODSHOT_OIDN_LIB=${OIDN_LIB:-$HOME/.local/opt/oidn/lib/libOpenImageDenoise.dylib} "$@" \
  ./target/bench --stills $out --at $at --size $size --scale 1 --no-verify > $out/log.txt 2>&1
code=$?
echo "$engine ${out:t} exit $code $(grep -oE 'trace_ms=[0-9.]+' $out/log.txt | tr '\n' ' ')"
exit $code
