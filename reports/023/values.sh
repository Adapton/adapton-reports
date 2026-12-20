#!/bin/bash
# After expanded.sh and merge.sh, use the same absolute build directory.
set -eu
cd "$(dirname "$0")"
d=$1
cp observe.ml "$d/"
for run in expanded merge;do
 sed -e 's/snapshot (force root) \[\]in/snapshot (force root) []; Observe.capture() in/' \
     -e 's/inspect h tree result;/inspect h tree result; Observe.capture();/' "$d/$run.ml" >"$d/observed.ml"
 (cd "$d"; : >values.txt
 ocamlopt -o observed siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx observe.ml observed.ml
 ./observed 12345 24 circle 2 trace 2 2 >observed.json 2>observed.txt)
 cmp "$d/observed.json" "$run.json"
 cp "$d/values.txt" "$run-values.txt"
done
