#!/bin/sh
# Run at the root. Generated data is organized by PCB, never combine the orders.
set -eu
for name in deck fret; do
    pcb="hardware/pcb/$name.kicad_pcb"
    dir="hardware/fab/$name"
    mkdir -p "$dir"
    kicad-cli pcb drc --exit-code-violations --all-track-errors -o "hardware/fab/$name.drc" "$pcb"
    kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts -o "$dir/" "$pcb"
    kicad-cli pcb export drill --excellon-separate-th -o "$dir/" "$pcb"
    python3 - "$dir" <<'PY'
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys
root=Path(sys.argv[1])
parts=sorted(f for f in root.iterdir() if f.suffix.lower() in {'.gtl','.gbl','.gts','.gbs','.gto','.gbo','.gm1','.drl'})
assert len(parts)==9,parts
with ZipFile(root.with_suffix('.zip'),'w',ZIP_DEFLATED) as z:
    for f in parts:z.write(f,f.name)
PY
done
