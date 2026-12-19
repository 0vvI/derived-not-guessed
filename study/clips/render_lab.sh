#!/bin/bash
# Full-size factory-lab clip panels (960x720, EEVEE, 32 samples, motion blur) into clips/frames_lab/<machine>__<arm>/
# usage: render_lab.sh JOB...   where JOB is MACHINE:TRAJ_LABEL (traj_<TRAJ_LABEL>.npz)
B=/Applications/Blender.app/Contents/MacOS/Blender
cd "$(dirname "$0")"
for job in "$@"; do
  m=${job%%:*}; a=${job#*:}
  out=$PWD/frames_lab/${m}__$a
  if [ -f "$out/done" ]; then echo "skip $m $a"; continue; fi
  mkdir -p "$out"; start=$(date +%s)
  $B -b -P blend_render.py -- $m $PWD/$m/traj_$a.npz $out --samples 32 --set lab > $out.log 2>&1
  n=$(ls $out/f_*.png 2>/dev/null | wc -l)
  echo "$m $a frames=$n secs=$(( $(date +%s) - start ))"
  grep -q RENDERED $out.log && touch $out/done
done
