#!/bin/bash
# waits for host frames, composites, muxes
cd "$(dirname "$0")"
until [ "$(ls real/host/f*.jpg | wc -l)" -ge 1094 ]; do sleep 5; done; sleep 4
node render_human.cjs video 4 | grep -v Canvas2D && cd build && printf "file hpart%d.mp4\n" 0 1 2 3 > hl.txt &&
ffmpeg -v error -y -f concat -safe 0 -i hl.txt -i master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -t 43.76 ../btc-update-2026-12-25.mp4 && ls -la .. && echo KLAAR
