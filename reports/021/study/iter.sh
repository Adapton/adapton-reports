#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ML:?Set ML to the absolute path of the adapton-ml checkout}"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$build/"
(cd "$build"; ocamlopt -c siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml)
sed -e '/^let run rep alg/,$d' -e 's/let initial=Array.init n(fun _->sample())/let initial=Array.init n(fun i->if scenario="arc" then -256*i*i else sample())/' -e 's/|"small"->/|"arc"|"small"->/' quick.ml > "$build/bench.ml"
cat iterator.ml >> "$build/bench.ml"
ocamlopt -I "$build" "$build"/{siphash,symbol,proj,history,engine,list,counters,level_tree}.cmx "$build/bench.ml" -o "$build/bench"
for w in small arc jump; do
 n=4096; if [ "$w" = arc ];then n=256;fi
 for s in 12345 12346 12347; do "$build/bench" "$s" "$n" "$w" 7;done
done >iterator.csv
