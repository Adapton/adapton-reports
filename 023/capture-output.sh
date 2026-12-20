#!/bin/bash
# Run after fixture.sh with the same absolute build directory.
set -eu
cd "$(dirname "$0")"
d=$1
sed -e '/^type task =/i let reserved = ref []' \
    -e '/let pack next=let chunk=Dynarray.to_array buf in/s/in Some/in reserved:=(-1,fst chunk.(0),-1):: !reserved;Some/' \
    -e '/let mid=Cons/a\     reserved:=(a,p,b):: !reserved;' \
    -e 's/let run()=ignore(ask())in/let run()=reserved:=[];let t=ask()in snapshot t !reserved in/' \
    "$d/fixture.ml" > "$d/traced.ml"
python3 - "$d" <<'PY'
import sys,pathlib
p=pathlib.Path(sys.argv[1])/'traced.ml'
s=p.read_text();i=s.rindex('let ()=')
p.write_text(s[:i]+pathlib.Path('output.ml').read_text()+s[i:])
PY
(cd "$d"; ocamlopt -o traced siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx traced.ml; ./traced 12345 24 circle 2 trace 2 2 > traced.json 2>output.txt)
cmp "$d/traced.json" history.json
cp "$d/output.txt" output.txt
