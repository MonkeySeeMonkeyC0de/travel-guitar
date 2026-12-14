#!/bin/sh
set -eu
dir=$(mktemp -d)
c++ -std=c++17 -Wall -Wextra -Werror -Ifirmware/include tests/engine.cpp -o "$dir/test"
"$dir/test"
python3 tests/hardware.py
node tests/demo.js
