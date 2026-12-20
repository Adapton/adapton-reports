#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$d"
sed -e 's/let incremental n src/let prepare n src/' -e '/^ let root=thunk/d' -e 's/edit,(fun()->force root),tree/edit,tree/' index.ml >"$d/index.ml"
sed '/^let fresh /,$d' driver.ml >"$d/driver.ml"
cat rolling.ml >>"$d/driver.ml"
cp "$d/engine.ml" "$d/base"
echo 'let signals=ref 0 and readers=ref 0 and checks=ref 0' >>"$d/engine.ml"
compile(){ (cd "$d";ocamlopt -o bench $(ocamldep -sort *.ml)); }
compile
if [ "${1:-}" = smoke ];then "$d/bench" smoke;exit;fi
"$d/bench" time >rolling-time.csv
cp "$d/base" "$d/engine.ml"
sed -n '/^ sed -i/,/engine.ml"$/p' run.sh >"$d/instrument"
source "$d/instrument"
compile
"$d/bench" count >rolling-count.csv
: >rolling-actions.csv
"$d/bench" check >rolling-check.csv
