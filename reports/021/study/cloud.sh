#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$d"
python3 peek_build.py "$d"
python3 height_build.py "$d"
(cd "$d"
ocamlopt -c siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml
)
python3 cloud_build.py "$d" "${MODE:-time}"
(cd "$d";ocamlopt -o cloud siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx cloudbench.ml)
for n in "$@";do
 for s in ${SEEDS:-12345 12346 12347};do
 for w in ${CASES:-gaussian disk circle};do
 for mode in ${MODE:-time fresh};do
 "$d/cloud" "$s" "$n" "$w" 7 "$mode" "${EDITS:-128}" 5
 done;done;done
done
