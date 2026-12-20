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
for m in scalar paged;do ocamlopt -o "$m" siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx "$m.ml";done)
for n in "$@";do
 for w in ${CASES:-small jump}; do
  for k in ${LEVELS:--1 3 5 7};do
   m=paged; if [ "$k" = -1 ];then m=scalar;fi
   "$d/$m" 12345 "$n" "$w" 7 "${MODE:-time}" "${EDITS:-128}" "$k"
  done
 done
done
