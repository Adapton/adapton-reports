#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$d"
sed -e 's/let incremental n src/let prepare n src/' -e '/^ let root=thunk/d' -e 's/edit,(fun()->force root),tree/edit,tree/' index.ml >"$d/index.ml"
sed '/^let fresh /,$d' driver.ml >"$d/driver.ml"
cat cuts.ml >>"$d/driver.ml"
cp "$d/engine.ml" "$d/base"
echo 'let signals=ref 0 and readers=ref 0 and checks=ref 0' >>"$d/engine.ml"
compile(){ (cd "$d";ocamlopt -o bench $(ocamldep -sort *.ml)); }
compile
"$d/bench" time >cut-time.csv
cp "$d/base" "$d/engine.ml"
sed -n '/^ sed -i/,/engine.ml"$/p' run.sh >"$d/instrument"
source "$d/instrument"
compile
"$d/bench" count >cut-count.csv
"$d/bench" check >cut-schedule.csv
