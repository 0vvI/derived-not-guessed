#!/bin/bash
# Renders the six clip panels (960x720, EEVEE, 32 samples) into clips/frames/<machine>__<arm>/
B=/Applications/Blender.app/Contents/MacOS/Blender
cd "$(dirname "$0")"
for job in "rover_truck derived" "rover_truck gpt__rover_truck__tabletop__withheld__s3" \
           "stealth_fighter derived" "stealth_fighter gem__stealth_fighter__tabletop__withheld__s1" \
           "robot_dog derived" "robot_dog gpt__robot_dog__tabletop__withheld__s3"; do
  set -- $job
  out=$PWD/frames/$1__$2
  if [ -f "$out/done" ]; then echo "skip $1 $2"; continue; fi
  start=$(date +%s)
  $B -b -P blend_render.py -- $1 $PWD/$1/traj_$2.npz $out --samples 32 > $out.log 2>&1
  n=$(ls $out/f_*.png 2>/dev/null | wc -l)
  echo "$1 $2 frames=$n secs=$(( $(date +%s) - start ))"
  grep -q RENDERED $out.log && touch $out/done
done
