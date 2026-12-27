#!/bin/bash
set -e; cd "$(dirname "$0")"; mkdir -p build out
gcc -O3 -march=native -ffast-math -shared -fPIC -o librender.so render.c -lm
python3 build_head.py model build/head_mesh.npz
python3 particle_head.py render
./encode.sh
python3 check.py out/*.mp4 out/*.webm
python3 seam.py out/*.mp4 out/*.webm
