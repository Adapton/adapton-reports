#!/bin/bash
set -eu
cd "$(dirname "$0")"
source <(sed '/^if .*smoke/,$d' axis.sh)
sed -i -e '1i let axis_k=ref 4' \
 -e 's/level>=4\*Symbol.level_unit/level>= !axis_k*Symbol.level_unit/' \
 -e 's/let tag=string_of_int peak/let tag=string_of_int !axis_k^","^string_of_int peak/' \
 -e 's/if mode="local" then/if counts then/' \
 -e '/let lengths=Axis.lengths/s/Printf.printf/Printf.fprintf stderr/' \
 -e '/^ let coords=Dynarray.create/,/^ assert(not(Hashtbl.mem seen/c\ Array.iteri(fun id p->assert(present.(id)=Option.is_some p))world;Hashtbl.add seen step ()' \
 -e '/^let ()=L.iter(fun seed/,$d' "$d/driver.ml"
cat >>"$d/driver.ml" <<'ML'
let ()=
 let job=int_of_string Sys.argv.(3)in
 let seed=12345+job/2 and k=8+job mod 2 in
 let inputs=expanded seed in
 let order=Array.init 11 Fun.id in
 let rng=R.make[|seed;k;peak;379|]in
 for rep=1 to (if timed then 6 else 1)do
  for i=10 downto 1 do
   let j=R.int rng (i+1)in let x=order.(j)in order.(j)<-order.(i);order.(i)<-x
  done;
  Array.iter(fun a->
   axis_k:=a;
   L.iter(fun r->run k seed rep r inputs)
    (if (rep+seed+a)mod 2=0 then[Absolute;Relative]else[Relative;Absolute]))order
 done
ML
compile
cp "$d/bench" "$d/plain"
if [ "${1:-}" = smoke ];then "$d/plain" smoke 1025 0;exit;fi
batch(){
 local mode=$1 bin=$2
 for p in "${peaks[@]}";do
  echo "$mode $p $(date +%T)" >&2
  jobs=()
  for j in {0..5};do
   "$d/$bin" "$mode" "$p" "$j" >"$d/$j.out" 2>"$d/$j.err" &
   jobs+=($!)
  done
  for pid in "${jobs[@]}";do wait "$pid" || { tail "$d"/*.err >&2;exit 1; };done
  cat "$d"/*.out
  if [ "$mode" = count ];then cat "$d"/*.err >>tune-local.csv;fi
 done >"tune-$mode.csv"
}
batch time plain
sed -n '/^sed -n .*base.*counters/,/^source .*counters/p; /^sed -i .*prefix /,/^compile$/p' axis.sh >"$d/add"
source "$d/add"
: >tune-local.csv
batch count bench
batch check plain
