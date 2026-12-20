#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$d"
cp index.ml driver.ml ../../023/observe.ml "$d"
if [ "${1:-}" = count ];then
 sed -i -e '/^let set_signaled/i let signals=ref 0 and readers=ref 0 and checks=ref 0' \
 -e '/x.signaled <- b;/i\    if b then incr signals;' \
 -e '/^let signal (target/,/^let [^s]/s/if not edge.signaled then begin/incr readers; if not edge.signaled then begin/' \
 -e '/^and repair (s/,/let holds =/s/let holds =/let ()=incr checks in let holds =/' "$d/engine.ml"
else
 echo 'let signals=ref 0 and readers=ref 0 and checks=ref 0' >>"$d/engine.ml"
fi
(cd "$d";ocamlopt -o bench $(ocamldep -sort *.ml))
case "${1:-all}" in
 all) bash run.sh time;bash run.sh count;bash run.sh check;bash run.sh trace;;
 trace) (cd "$d"; ./bench trace >history.json);cp "$d"/{values.txt,history.json,layout.txt} .; (cd "$d"; : >values.txt; : >layout.txt; ./bench trace 13 >history.json); for f in values.txt history.json layout.txt;do cp "$d/$f" "split-$f";done;;
 check|smoke) "$d/bench" "$1";;
 time|count) "$d/bench" "$1" > "$1.csv";;
esac
