#!/bin/bash
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
for kind in base guard;do
 dir="$work/$kind";mkdir "$dir"
 cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$dir"
 cp index.ml driver.ml ../../023/observe.ml "$dir"
 if [ "$kind" = guard ];then
  sed -i '/let p=path\^string_of_int j in$/i\   match l.(j),r.(j) with Bucket(_, [||]),t|t,Bucket(_, [||])->t|_->' "$dir/index.ml"
 fi
 sed -i '/^let ()=if trace/,$d' "$dir/driver.ml"
 sed -i 's/let last=if trace/let last=if mode="cold" then 0 else if trace/;s/timed=mode="time"/timed=(mode="time"||mode="cold")/' "$dir/driver.ml"
 cat >>"$dir/driver.ml" <<'ML'
let ()=if trace then trial 24 2 12345 1 true else
 let rep=int_of_string Sys.argv.(2)in
 let ks=if mode="cold" || counts || mode="check" then [5;6;7;8;9;10] else [7;8;9;10]in
 L.iter(fun k->L.iter(fun seed->trial 10000 k seed rep true)[12345;12346;12347])ks
ML
 cp "$dir/engine.ml" "$dir/plain"
 echo 'let signals=ref 0 and readers=ref 0 and checks=ref 0' >>"$dir/engine.ml"
 (cd "$dir";ocamlopt -o bench $(ocamldep -sort *.ml))
done
for rep in {1..12};do
 order="base guard";if ((rep%2==0));then order="guard base";fi
 for kind in $order;do "$work/$kind/bench" cold "$rep"|sed "s/^/$kind,/";done
done >guard-cold.csv
for rep in {1..6};do
 order="base guard";if ((rep%2==0));then order="guard base";fi
 for kind in $order;do "$work/$kind/bench" time "$rep"|sed "s/^/$kind,/";done
done >guard-time.csv
: >guard-count.csv
for kind in base guard;do
 d="$work/$kind"
 "$d/bench" check 1
 for id in 13 23 1;do
  (cd "$d";: >layout.txt;: >values.txt;./bench trace "$id" >history.json)
  if [ "$kind" = base ];then cp "$d/layout.txt" "$work/$id";continue;fi
  cmp "$d/layout.txt" "$work/$id"
  for f in history.json values.txt;do cp "$d/$f" "guard-$id-$f";done
  if [ "$id" = 1 ];then cp "$d/layout.txt" guard-1-layout.txt
  elif [ "$id" = 13 ];then cmp "$d/layout.txt" split-layout.txt
  else cmp "$d/layout.txt" layout.txt;fi
 done
 cp "$d/plain" "$d/engine.ml"
 sed -n '/^ sed -i/,/engine.ml"$/p' run.sh >"$d/instrument"
 source "$d/instrument"
 (cd "$d";ocamlopt -o bench $(ocamldep -sort *.ml))
 "$d/bench" count 1|sed "s/^/$kind,/" >>guard-count.csv
done
