#!/bin/sh
set -eu
dir=$(mktemp -d)
c++ -std=c++17 -O2 -Ifirmware/include tools/listen.cpp -o "$dir/listen"
"$dir/listen" > "$dir/demo.raw"
ffmpeg -loglevel error -y -f s16le -ar 44100 -ac 1 -i "$dir/demo.raw" -af 'volume=12dB' media/demo.wav
