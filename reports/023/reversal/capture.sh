#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$d"
cp ../observe.ml "$d/"
sed -e '/^  let rec check t=/i\  let log t left right = let show c=Symbol.to_string(cell_name c) in Printf.eprintf "%s %s %s\\n" (show t) (show left) (show right) in Printf.eprintf "@\\n";' -e 's/T.Binary{left;right;_}->/T.Binary{left;right;_}->log t left right;/' -e 's/ask();times/ask();Observe.capture();times/' -e '/^ let rng=/,/^  let p=ids/d' -e 's/set_mode Timing/set_mode History/' -e 's/for e=0 to 128/for e=0 to 2/' -e '/^ let edit,ask,inspect=/a\ let positions=[|int_of_string Sys.argv.(1)|] in' -e '/^let ()=/,$d' ../../022/study/reverse.ml >"$d/example.ml"
cat >>"$d/example.ml" <<'ML'
let ()=trial "check" 24 2 12345 1 true;print_endline(History.to_json(history()))
ML
(cd "$d";ocamlopt -o example $(ocamldep -sort *.ml))
for i in 6 16; do
 (cd "$d"; : >values.txt; ./example "$i") >"$i.json" 2>"$i-links.txt"
 cp "$d/values.txt" "$i-values.txt"
done
