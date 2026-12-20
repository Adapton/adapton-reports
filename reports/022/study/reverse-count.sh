#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$d"
# Add three direct counters to this older port only in the temporary build.
sed -i -e '/^let set_signaled/i let signals=ref 0 and readers=ref 0 and checks=ref 0' \
 -e '/x.signaled <- b;/i\    if b then incr signals;' \
 -e '/^let signal (target/,/^let [^s]/s/if not edge.signaled then begin/incr readers; if not edge.signaled then begin/' \
 -e '/^and repair (s/,/let holds =/s/let holds =/let ()=incr checks in let holds =/' "$d/engine.ml"
sed -e 's/set_mode Timing/set_mode Performance/' \
 -e '/^ let edit,ask,inspect=/a\ let positions=if mode="heads" then Array.map(fun(_,(_,a))->fst(fst a.(0)))chunks else positions in' \
 -e 's/Array.make 129/Array.make (n*2+1)/;s/for e=0 to 128/for e=0 to 2*Array.length positions/' \
 -e '/^  let p=if e=0/i\  reset_stats();signals:=0;readers:=0;checks:=0;' \
 -e '/^  ask();times/a\  if e>0 then (let st=stats()in let j,_=owner.(p)in Printf.printf "%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\\n" n k seed e p (Array.length(snd(snd chunks.(j)))) !signals !readers !checks st.reevaluations st.misses st.puts st.forces);' \
 -e 's/trial mode n k seed rep first;trial mode n k seed rep (not first)/ignore first;trial mode n k seed rep true/' \
 -e 's/\[12345;12346;12347\]/(if mode="heads" then [12345] else [12345;12346;12347])/' \
 -e 's/\[5;7;9\]/[8;9;10]/' reverse.ml >"$d/reverse.ml"
(cd "$d";ocamlopt -o reverse $(ocamldep -sort *.ml))
"$d/reverse" counts > reverse-count.csv
"$d/reverse" heads > reverse-heads.csv
