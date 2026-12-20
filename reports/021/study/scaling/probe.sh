#!/bin/bash
set -eu
cd "$1"
cp meas.ml probe.ml
python3 - <<'PY'
from pathlib import Path
p=Path('probe.ml')
s=p.read_text()
i=s.index('let ()=\n let mode=')
s=s[:i]+'''let ()=
 let p=ref 1 in
 for i=2 to n-2 do if turn 0 (n-1) i>turn 0 (n-1) !p then p:=i done;
 assert(turn 0 (n-1) !p>0.);changes.(0)<- !p
'''+s[i:]
p.write_text(s.replace('done)changes','done)(Array.sub changes 0 1)'))
PY
ocamlopt -o probe siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx probe.ml
for w in gaussian disk circle;do ./probe 12345 1000000 "$w" 7 counts 128 7;done
