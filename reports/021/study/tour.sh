#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ML:?Set ML to the absolute path of the adapton-ml checkout}"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$build/"
(cd "$build"; ocamlopt -c siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml)
python3 tour_build.py "$build"
for mode in count timed;do
 ocamlopt -I "$build" "$build"/{siphash,symbol,proj,history,engine,list,counters,level_tree}.cmx "$build/$mode.ml" -o "$build/$mode"
done
if [ "$#" -gt 0 ];then "$build/$1" "$2" "$3" "$4" 7 "$1";exit;fi
for mode in count timed;do
 for w in arc small jump; do
  n=4096; if [ "$w" = arc ];then n=256;fi
  for s in 12345 12346 12347;do "$build/$mode" "$s" "$n" "$w" 7 "$mode";done
 done >"tour-$mode.csv" 2>"tour-$mode.log"
done
python3 tour_summary.py
