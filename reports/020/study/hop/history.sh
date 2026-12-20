#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine}.ml "$d"
sed '/^let run label/,$d' hop.ml >"$d/example.ml"
cat >>"$d/example.ml" <<'OCAML'
let ()=
 let i=Option.get(List.find_index(fun b->b.seed=12345 && b.start=101 && b.hazel=102)boards)in
 let b=List.nth boards i in
 let j=replay i b in
 set_mode History;
 let edit,ask,_=within_space j.space(fun()->make "test" (layout 5) (Array.copy j.init) j.src)in
 let demand n=assert(within_space j.space(fun()->ask j.start0)=j.expected.(n))in
 demand 0;List.iteri(fun k(c,_,_)->edit c;demand(k+1))j.steps;
 print_endline(History.to_json(history()))
OCAML
(cd "$d";ocamlopt -o example siphash.ml symbol.ml proj.ml history.ml engine.ml example.ml)
"$d/example" >"$d/current.json"
if [ "${1:-}" = capture ];then cat "$d/current.json";else cmp example.json "$d/current.json";fi
