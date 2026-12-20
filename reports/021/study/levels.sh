#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ML:?Set ML to the absolute path of the adapton-ml checkout}"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$build/"
(cd "$build"; ocamlopt -c siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml)
python3 peek_build.py "$build"
python3 levels.py "$build"
for mode in count timed;do
 ocamlopt -I "$build" "$build"/{siphash,symbol,proj,history,engine,list,counters,level_tree}.cmx "$build/$mode.ml" -o "$build/$mode"
done
"$build/timed" 12345 256 arc 7 ties
for mode in count timed;do
 for w in arc small jump;do
  n=4096; if [ "$w" = arc ];then n=256;fi
  for s in 12345 12346 12347;do "$build/$mode" "$s" "$n" "$w" 7 "$mode";done
 done >"levels-$mode.csv" 2>"levels-$mode.log"
done
python3 levels_summary.py