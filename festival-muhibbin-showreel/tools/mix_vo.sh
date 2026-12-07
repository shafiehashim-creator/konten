#!/usr/bin/env bash
# Mix 15 klip VO ElevenLabs (audio/vo/01.mp3 .. 15.mp3) ke dalam showreel.
# Guna: bash tools/mix_vo.sh   (dari folder festival-muhibbin-showreel)
set -euo pipefail
cd "$(dirname "$0")/.."
# start(s) tempo — dikira supaya setiap baris muat dalam babaknya
SCHED=(1.00:1.000 7.98:1.000 12.32:1.000 17.45:1.000 19.98:1.120 27.11:1.000 32.51:1.120
       39.11:1.000 44.51:1.033 50.65:1.000 56.15:1.000 59.40:1.000 65.40:1.000 69.40:1.077 75.65:1.000)
inputs=(); filt=""; labels=""
for i in "${!SCHED[@]}"; do
  n=$(printf %02d $((i+1))); s=${SCHED[$i]%%:*}; tp=${SCHED[$i]##*:}
  inputs+=(-i "audio/vo/$n.mp3")
  ms=$(python3 -c "print(int(round($s*1000)))")
  filt+="[$((i+1)):a]aresample=48000,aformat=channel_layouts=stereo,atempo=$tp,adelay=${ms}|${ms}[v$i];"
  labels+="[v$i]"
done
filt+="${labels}amix=inputs=${#SCHED[@]}:normalize=0,volume=1.6[vo];"
filt+="[0:a]volume=0.55[bt];[vo]apad=whole_dur=82,asplit[vo1][vo2];"
filt+="[bt][vo1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[duck];"
filt+="[duck][vo2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=11,atrim=0:82[mix]"
ffmpeg -y -v error -i audio/beat.wav "${inputs[@]}" -filter_complex "$filt" -map "[mix]" -ar 48000 audio/mix-vo.wav
ffmpeg -y -v error -i festival-muhibbin-showreel.mp4 -i audio/mix-vo.wav -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k -shortest festival-muhibbin-showreel-vo.mp4
echo "Siap: festival-muhibbin-showreel-vo.mp4"
