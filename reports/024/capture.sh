#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{engine,symbol,siphash,history,proj,hash_trie}.ml "$d"
cp ../023/observe.ml "$d"
cp ../020/study/snapshots.txt "$d"
sed -e '/^module F=/d' -e 's@../snapshots.txt@snapshots.txt@' -e 's/F.levels.(u)/Symbol.level(Symbol.nat u)/' \
 -e '/^let flip =/,/^let batch /{ /^let batch /!d; }' -e '/^let algorithms=/,$d' ../020/study/scale/level.ml >"$d/scene.ml"
cat >>"$d/scene.ml" <<'ML'
let ()=
 set_mode History;
 let data=Array.copy base in data.(a)<-false;
 assert(a/block=b/block);
 let page i=Array.sub data (i*block) (min block (n-i*block)) in
 map:=Array.mapi(fun i sym->cell sym (page i))slots;
 let task=thunk root search_a (H.empty ~name:init ~depth) in
 for e=0 to 2 do
  if e>0 then (data.(a)<-e=1;data.(b)<-e=2;put !map.(a/block)(page(a/block)));
  let ans=force task in
  assert(ans=snd expected.(e mod 2)); Observe.capture();
  Printf.eprintf "%d %d %s\n" (fst ans)(snd ans)(String.init n(fun i->if data.(i)then '.' else '#'))
 done;
 print_endline(History.to_json(history()))
ML
(cd "$d";ocamlopt -o scene $(ocamldep -sort *.ml); ./scene 12345 1 fork 2 0 2 4 >astar.json 2>boards.txt || { cat boards.txt;exit 1; })
cp "$d"/{astar.json,boards.txt,values.txt} .
