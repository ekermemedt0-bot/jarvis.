#!/bin/bash
# [COMP=comp2.py] [RATE=11M] finish.sh FRAMES_DIR MIX.wav WORK_DIR  -> composite in 4 parallel segments, join, add sound
set -e; F=$1; A=$2; W=$3; mkdir -p $W; rm -f $W/s?.mp4
i=0; for r in "0 360" "360 720" "720 1080" "1080 1440"; do python ${COMP:-comp.py} $F $W/s$i.mp4 --range $r --threads 1 & P[$i]=$!; i=$((i+1)); done
for p in "${P[@]}"; do wait $p; done
printf "file '%s'\n" $W/s0.mp4 $W/s1.mp4 $W/s2.mp4 $W/s3.mp4 > $W/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i $W/list.txt -i $A -c:v libx264 -preset medium -crf 19 -maxrate ${RATE:-14M} -bufsize 22M -pix_fmt yuv420p -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart $W/film_1080.mp4
