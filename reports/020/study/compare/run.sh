#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ML:?Set ML to an absolute path to the adapton-ml checkout}"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$work/"
(cd "$work"; ocamlopt -c siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml)
ocamlopt -I "$work" "$work"/{siphash,symbol,proj,history,engine}.cmx weighted.ml -o "$work/weighted"
ocamlopt -I "$work" "$work"/{siphash,symbol,proj,history,engine,list,counters,level_tree}.cmx hull.ml -o "$work/hull"
for k in 4 8; do
 for l in 3 5 7; do
  for a in tile arc; do
   for s in 12345 12346 12347; do "$work/weighted" "$s" "$k" "$a" "$l"; done
  done
 done
done >weighted.csv
for a in small jump extreme; do
 for n in 1024 4096; do
  for k in 5 3 7; do
   for s in 12345 12346 12347; do "$work/hull" "$s" "$n" "$a" "$k"; done
  done
 done
done >hull.csv
python3 summarize.py
sed '/^let run rep alg=/,$d' weighted.ml > "$work/verify.ml"
cat check_paths.ml >> "$work/verify.ml"
ocamlopt -I "$work" "$work"/{siphash,symbol,proj,history,engine}.cmx "$work/verify.ml" -o "$work/verify"
for k in 4 8; do for a in tile arc; do for s in 12345 12346 12347; do
  "$work/verify" "$s" "$k" "$a" 5
done; done; done
