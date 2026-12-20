#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$d"
cp handles.ml "$d"
compile(){ (cd "$d";ocamlopt -o bench $(ocamldep -sort *.ml)); }
cp "$d/engine.ml" "$d/base"
echo 'let signals=ref 0 and readers=ref 0 and checks=ref 0' >> "$d/engine.ml"
cp "$d/counters.ml" "$d/orig"
echo >> "$d/counters.ml"
echo 'let add _ _ = () let inc _ = ()' >> "$d/counters.ml"
compile
cp "$d/bench" "$d/plain"
cp "$d/base" "$d/engine.ml"
cp "$d/orig" "$d/counters.ml"
sed -n '/^sed -i/,/engine.ml"$/p' reverse-count.sh > "$d/instrument"
source "$d/instrument"
compile
for mode in time count check;do
 bin=plain
 if [ "$mode" = count ];then bin=bench;fi
 for n in 10000 50000 100000;do
  echo "$mode $n" >&2
  jobs=()
  for seed in 12345 12346 12347;do
   "$d/$bin" "$mode" "$n" "$seed" > "$d/$seed.csv" &
   jobs+=($!)
  done
  for pid in "${jobs[@]}";do wait "$pid";done
  cat "$d"/1234?.csv
 done > handles-$mode.csv
done
