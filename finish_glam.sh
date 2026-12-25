#!/bin/bash
# glamour version: starts once the first video is done
cd "$(dirname "$0")"
until [ -f btc-update-2026-12-25.mp4 ] && ! pgrep -f 'btc-avatar/finish[.]sh' >/dev/null; do sleep 5; done
cd real; export BF=1 HO=$PWD/glamhost
v/bin/python talk_glam.py 0 547 1 2 > glam/r1.log 2>&1 & v/bin/python talk_glam.py 547 1094 1 2 > glam/r2.log 2>&1 & wait; cd ..
n=$(ls real/glamhost/host/f*.jpg | wc -l); [ "$n" -eq 1094 ] || { echo "FOUT: $n beeldjes"; exit 1; }
node render_glam.cjs video 4 | grep -v Canvas2D; cd build && printf "file gpart%d.mp4\n" 0 1 2 3 > gl.txt &&
ffmpeg -v error -y -f concat -safe 0 -i gl.txt -i master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -t 43.76 ../btc-update-glamour-2026-12-25.mp4 && ls -la .. && echo KLAAR
