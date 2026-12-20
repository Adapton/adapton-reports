#!/bin/bash
set -eu
cd "$1"
sed -e '/^let leaf /,$d' -e '/^let local /i let choices=ref []' -e '/let p= !p in/a\       choices:=((u,v),(p,r-l)):: !choices;' timing.ml >pivot.ml
cat >>pivot.ml <<'ML'
let ()=
 Array.iteri(fun j i->
   let lo=ref i and hi=ref(i+1)in
   while !lo>0 && not(boundary !lo)do decr lo done;
   while !hi<n && not(boundary !hi)do incr hi done;
   let get skip=choices:=[];let u,l=local(!lo,!hi)skip in
    (if Array.length u=0 then (-1,-1)else (u.(0),u.(Array.length u-1))), !choices in
   let ends,a=get(-1)and ends2,b=get i in
   let replacement=ref(-1)and candidates=ref 0 and vanished=ref 0 in
   L.iter(fun(seg,(p,len))->
    if not(L.mem_assoc seg b)then incr vanished;
    if p=i then(candidates:=len;match L.assoc_opt seg b with
      |Some(q,_)->replacement:=q|None->()))a;
   let reason=if ends<>ends2 then "endpoint"else if !replacement>=0 then "replacement"
    else if !candidates>0 then "empty"else "interior"in
   Printf.printf "%d,%s,%d,%d,%d,%s,%d,%d,%d,%d\n" n scenario seed (2*j+1) i reason !candidates !replacement !vanished (!hi- !lo))changes
ML
ocamlopt -o pivot siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx pivot.ml
for n in 10000 50000 100000 1000000;do for w in gaussian disk circle;do for s in 12345 12346 12347;do ./pivot "$s" "$n" "$w" 7 pivot 128 7;done;done;done
