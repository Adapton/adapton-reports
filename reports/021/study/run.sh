#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ML:?Set ML to the absolute path of the adapton-ml checkout}"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$build/"
(cd "$build"; ocamlopt -c siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml)
ocamlopt -I "$build" "$build"/{siphash,symbol,proj,history,engine,list,counters,level_tree}.cmx quick.ml -o "$build/quick"
for scenario in small jump extreme; do
 for n in 1024 4096; do
  for k in 5 7 3; do
   for seed in 12345 12346 12347; do
    "$build/quick" "$seed" "$n" "$scenario" "$k"
   done
  done
 done
done >runs.csv 2>times.csv
python3 summary.py
