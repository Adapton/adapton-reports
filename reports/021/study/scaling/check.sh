#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$1
head -n -1 <(sed '/^ let m=Sys.argv/,$d' "$d/timing.ml") >"$d/check.ml"
cat verify.ml >>"$d/check.ml"
cp orientation.c "$d/"
cd "$d"
ocamlopt -o check siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx orientation.c check.ml
for n in 10000 50000 100000 1000000; do
 for w in gaussian disk circle; do
  for s in 12345 12346 12347; do
   ./check "$s" "$n" "$w" 7 verify 128 7
  done
 done
done
