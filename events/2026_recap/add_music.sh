#!/bin/bash
# Puts the soundtrack on the finished recap without touching the pictures.   ./add_music.sh <silent.mp4> <Resolutions.mp3> <out.mp4>
# Music: 'Resolutions' by Scott Buckley, CC-BY 4.0, www.scottbuckley.com.au (credit needed in the post caption).
# The track is 100 BPM like the edit. From 177.83 s its beat falls on the cuts, and its high point ends at the pause (96.9 s).
set -e
START=177.83; LEN=104.4
F="atrim=$START:$(echo "$START+$LEN" | bc),asetpts=PTS-STARTPTS,volume='pow(10,(6*max(0,1-t/27.5)+3*min(1,max(0,t-97)/2))/20)':eval=frame,afade=t=in:d=0.12,afade=t=out:st=101.6:d=2.8"
M=$(ffmpeg -hide_banner -i "$2" -af "$F,loudnorm=I=-14.5:TP=-1.5:LRA=20:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
v(){ echo "$M" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
ffmpeg -y -v error -i "$1" -i "$2" -filter_complex "[1:a]$F,loudnorm=I=-14.5:TP=-1.5:LRA=20:linear=true:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh),aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k -t $LEN -movflags +faststart "$3"
