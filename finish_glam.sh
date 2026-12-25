#!/bin/bash
# glamour version: narration -> head motion -> lip sync -> studio -> mp4   (usage: ./finish_glam.sh [output.mp4])
set -e; cd "$(dirname "$0")"; ROOT=$PWD; OUT=${1:-btc-update-glamour-2026-12-25.mp4}; PY=$ROOT/real/v/bin/python
[ -n "$SKIP_VOICE" ] || python3 narrate.py
python3 mix.py
ffmpeg -v error -y -i build/voice.wav -ar 16000 -ac 1 build/voice16.wav
M=$(ffmpeg -hide_banner -i build/mix.wav -af loudnorm=I=-15:TP=-1.5:LRA=8:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
j(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i build/mix.wav -af "loudnorm=I=-15:TP=-1.5:LRA=8:linear=true:measured_I=$(j input_i):measured_TP=$(j input_tp):measured_LRA=$(j input_lra):measured_thresh=$(j input_thresh):offset=$(j target_offset)" -ar 48000 build/master.wav
N=$(python3 -c "import json;print(json.load(open('build/timeline.json'))['frames'])"); H=$((N/2)); echo "beeldjes: $N"
rm -rf real/run; mkdir -p real/run; cd real
WAV=$ROOT/build/voice16.wav CO=$ROOT/real/run/co NPZ=$ROOT/real/run/coeffs.npz $PY coeffs_glam.py > run/coeffs.log 2>&1
$PY base.py run/coeffs.npz glam/alpha.png run/base 0 $H 2 > run/b0.log 2>&1 & a=$!; $PY base.py run/coeffs.npz glam/alpha.png run/base $H $N 2 > run/b1.log 2>&1 & b=$!; wait $a; wait $b; echo "hoofdbeweging klaar"
export HOST=$ROOT/real/glam/host.png; P=()
for k in 0 1 2 3; do $PY lips.py run/base ../build/voice16.wav run/host $((N*k/4)) $((N*(k+1)/4)) 1 > run/l$k.log 2>&1 & P+=($!); done; for p in ${P[@]}; do wait $p; done
[ "$(ls run/host/f*.jpg | wc -l)" -eq "$N" ] || { echo "FOUT: beeldjes ontbreken"; exit 1; }; echo "lippen klaar"
cd ..; npx esbuild scene_glam.js --bundle --format=iife --outfile=build/scene_glam.js --log-level=error; node render_glam.cjs video 4 | grep -v Canvas2D; cd build; printf "file gpart%d.mp4\n" 0 1 2 3 > gl.txt
ffmpeg -v error -y -f concat -safe 0 -i gl.txt -i master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest "../$OUT"; echo KLAAR
