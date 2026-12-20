#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$1
cat "$d/base.ml" > "$d/validate.ml"
sed '/let update,ask/,$d' verify.ml >> "$d/validate.ml"
cat >> "$d/validate.ml" <<'ML'
 let update,ask,_,_,_=build()in
 let check skip=
  let up,low=if skip>=0&&boundary.(skip)&&scenario<>"circle"then chain true skip,chain false skip else u,l in
  let i=ref 0 and j=ref(Array.length low-2)in
  let consume x=
   if !i<Array.length up && up.(!i)=skip then incr i;
   if !i<Array.length up then(assert(up.(!i)=x);incr i)
   else(if !j>=0 && low.(!j)=skip then decr j;assert(!j>=0&&low.(!j)=x);decr j)in
  let rec walk node=match get node with
  |Empty->assert false
  |Element(_,chunk)->Array.iter(fun(x,_)->consume x)chunk
  |Binary{left;right;_}->walk left;walk right in
  walk(Option.get(ask()));assert(!i=Array.length up && !j= -1) in
 check (-1);Array.iter(fun i->update i false;check i;update i true;check (-1))changes;
 Printf.printf "%d,%s,%d,%d,129\n" n scenario seed hull
ML
cp orientation.c "$d/"
cd "$d"
ocamlopt -o validate siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx orientation.c validate.ml
for n in 10000 50000 100000 1000000;do for w in gaussian disk circle;do for s in 12345 12346 12347;do
 ./validate "$s" "$n" "$w" 7 verify 128 7
done;done;done
