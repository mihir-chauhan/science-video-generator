#!/bin/sh
# 3D frames for the hybrid style. Skips frames that already exist, so it can be stopped and restarted.
# Two Blender workers fit in 16 GB; raise N if you have the memory.
cd "$(dirname "$0")" || exit 1
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
N=${N:-2}
mkdir -p out/3d
k=0
while [ $k -lt $N ]; do
  ( "$B" -b --python blender/c3d.py -- range 15.4 21.3 out/3d $k $N
    "$B" -b --python blender/c3d.py -- range 89.8 155.6 out/3d $k $N ) > out/3d_$k.log 2>&1 &
  k=$((k + 1))
done
wait
