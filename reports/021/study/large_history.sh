#!/bin/bash
set -eu
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$build/"
python3 peek_build.py "$build"
sed -e '/^let expected=/,+1d' -e '/^let answers=/d' -e '/^let methods=/,$d' "$build/timed.ml" >"$build/example.ml"
sed '/^let peak/,$d' large.ml >>"$build/example.ml"
cat >>"$build/example.ml" <<'OCAML'
let ()=
 set_mode History;method_id:="leaf";threshold:=6;
 let y=Array.copy initial in
 let ask,export=make "tree" 2 y in
 let demand()=ask();verify y (export()) in
 demand();
 for j=0 to 1 do let i,v=changes.(j) in y.(i)<-v;put !cells.(i) v;demand() done;
 print_endline(History.to_json(history()))
OCAML
(cd "$build";ocamlopt -o example siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml example.ml)
"$build/example" 12345 32 jump 7 >"$build/current.json"
if [ "${1:-}" = capture ];then cat "$build/current.json";else cmp large-example.json "$build/current.json";fi
