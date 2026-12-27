#!/bin/bash
# Step 3. lossless master -> web files. The zones give the last frames extra bits so the jump back to frame 0 is not visible.
# Bitrate chosen to stay under 5 MB for 8 s.
set -e; cd "$(dirname "$0")"; mkdir -p out
TAG="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
X="-an -vf format=yuv420p -c:v libx264 -preset veryslow -profile:v high -level 4.0 -b:v 4720k -maxrate 12000k -bufsize 16000k -aq-mode 3 -g 240 -keyint_min 240 -sc_threshold 0 -x264-params ipratio=1.05:pbratio=1.15:zones=205,219,b=1.2/220,231,b=1.55/232,239,b=2.2 $TAG"
ffmpeg -v error -y -i build/master.mkv $X -pass 1 -passlogfile build/x264 -f null /dev/null
ffmpeg -v error -y -i build/master.mkv $X -pass 2 -passlogfile build/x264 -movflags +faststart build/tmp.mp4
mv build/tmp.mp4 out/particle-head-1440x1080.mp4
ffmpeg -v error -y -i build/master.mkv -an -c:v libsvtav1 -preset 4 -crf ${AV1_CRF:-25} -g 240 -pix_fmt yuv420p10le -svtav1-params tune=0:enable-overlays=0 $TAG build/tmp.webm 2>/dev/null
mv build/tmp.webm out/particle-head-1440x1080.webm
ls -l out
