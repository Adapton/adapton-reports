#!/bin/bash
set -eu
cd "$1"
python3 - <<'PY'
from pathlib import Path
s=Path('validate.ml').read_text()
p=Path('probe.ml').read_text()
i=s.index('external orient')
s=s[:i]+p[p.index('let ()=\n let p=ref 1'):p.index('let ()=\n let mode=')]+s[i:]
Path('probecheck.ml').write_text(s.replace('check (-1))changes','check (-1))(Array.sub changes 0 1)').replace(',129\\n',',3\\n'))
PY
ocamlopt -o probecheck siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx orientation.o probecheck.ml
for w in gaussian disk circle;do ./probecheck 12345 1000000 "$w" 7 verify 128 7;done
