#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ML:?Set ML to the absolute path of the adapton-ml checkout}"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$build/"
(cd "$build"; ocamlopt -c siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml)
sed -e '/^let run rep alg/,$d' -e 's/let initial=Array.init n(fun _->sample())/let initial=Array.init n(fun i->if scenario="arc" then -256*i*i else sample())/' -e 's/|"small"->/|"arc"|"small"->/' quick.ml > "$build/bench.ml"
sed '/^let run rep/,$d' iterator.ml >> "$build/bench.ml"
cat repair.ml >> "$build/bench.ml"
ocamlopt -I "$build" "$build"/{siphash,symbol,proj,history,engine,list,counters,level_tree}.cmx "$build/bench.ml" -o "$build/bench"
b="$build/bench"
if [ "$#" -gt 0 ];then "$b" "$@";exit;fi
for l in 0 2 4 6; do "$b" 12345 256 arc 7 history "$l" 3 >"arc-$l.csv";done
for mode in counts time; do
 for w in arc small jump; do
   n=4096; if [ "$w" = arc ];then n=256;fi
   for k in 2 0 4 6;do
     for s in 12345 12346 12347;do "$b" "$s" "$n" "$w" 7 "$mode" "$k";done
   done
 done >"repair-$mode.csv"
done
python3 probes.py "$build"
(cd "$build"; ocamlopt -c engine.ml list.ml counters.ml level_tree.ml; ocamlopt {siphash,symbol,proj,history,engine,list,counters,level_tree}.cmx bench.ml -o bench)
for w in arc small jump; do
 n=4096; if [ "$w" = arc ];then n=256;fi
 for k in 2 0 4 6;do
  for s in 12345 12346 12347;do "$b" "$s" "$n" "$w" 7 counts "$k";done
 done
done >"$build/verify.csv" 2>probes.csv
cmp repair-counts.csv "$build/verify.csv"
python3 repair_summary.py
