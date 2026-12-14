#!/bin/sh
set -eu
dir=$(mktemp -d)
zig c++ -target wasm32-freestanding -std=c++17 -O3 -nostdlib -fno-exceptions -fno-rtti -c -Itools/web -Ifirmware/include tools/web/core.cpp -o "$dir/core.o"
zig wasm-ld --no-entry --allow-undefined --export=__wasm_call_ctors --export-memory "$dir/core.o" -o "$dir/roam.wasm"
python3 - "$dir/roam.wasm" <<'PY'
from pathlib import Path
from base64 import b64encode
import sys
html=Path('tools/web/page.html').read_text()
Path('docs/index.html').write_text(html.replace('WASM_DATA',b64encode(Path(sys.argv[1]).read_bytes()).decode()))
PY
