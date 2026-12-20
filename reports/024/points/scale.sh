#!/bin/bash
set -eu
cd "$(dirname "$0")"
source <(sed '/^compile$/,$d' construction.sh)
sed -i -e '/^ let rng=R.make .*edits/a\ let groups=R.make[|seed;819|] in' \
-e '/^ let points=Array.mapi/a\  let x,y=if Sys.argv.(4)="uniform" then x,y else (let j=R.int groups 8 in 6731+15911*(j mod 4)+x/16,15403+31777*(j/4)+y/16) in' \
-e '/^let ()=$/,$d' "$d/driver.ml"
cat >> "$d/driver.ml" <<'ML'
let ()=
 let seed=int_of_string Sys.argv.(2) and n=int_of_string Sys.argv.(3) and k=int_of_string Sys.argv.(5) in
 for rep=1 to (if timed then 4 else 1) do
  if timed then(let inc=(rep+seed+k)mod 2=0 in trial n k seed rep inc;trial n k seed rep (not inc))
  else trial n k seed rep true
 done
ML
compile
cp "$d/bench" "$d/plain"
cp "$d/base" "$d/engine.ml"
sed -n '/^ sed -i/,/engine.ml"$/p' run.sh >"$d/instrument"
source "$d/instrument"
compile
cp "$d/bench" "$d/counted"
cp "$d/driver.ml" "$d/client"
sed -i -e '/^ let keys,points,schedule=generate/c\ let keys,points,_=generate n k seed in\n let schedule=Array.of_list(L.filter_map(fun p->if p.mark then Some p.id else None)(Array.to_list points))in' \
 -e '/^ let last=if trace/c\ let last=2*Array.length schedule in' "$d/driver.ml"
compile
cp "$d/bench" "$d/marked"
cp "$d/base" "$d/engine.ml"
echo 'let signals=ref 0 and readers=ref 0 and checks=ref 0' >>"$d/engine.ml"
sed -e '/^let trial/i\placeholder' \
 -e '/^ let keys,points,schedule=generate/a\ let schedule=if mode="stress" then Array.of_list(L.filter_map(fun p->if p.mark then Some p.id else None)(Array.to_list points))else schedule in\n let oracle=ref None and answer=ref None in' \
 -e '/^ let last=if trace/c\ let last=2*Array.length schedule in' \
 -e 's/result:=Some(g())/result:=Some(g());answer:= !result/' \
 -e 's/else (let f,g=fresh.*/else failwith "validation only" in/' \
 -e '/^  f,(fun()->result:=Some(g());answer:= !result),(fun()->Option.get/d' \
 -e '/^  else if not timed then (/c\  else if step>0 then verify 15 (if remove then Some points.(id)else None) (Option.get !oracle) !answer else (' \
 -e '/assert(got=classify/a\   oracle:=Some(reference got);' "$d/client" >"$d/check"
sed -e '/^placeholder/r scale-check.ml' -e '/^placeholder/d' "$d/check" > "$d/driver.ml"
compile
cp "$d/bench" "$d/verify"
sed '/^let trial/,$d' "$d/client" >"$d/driver.ml"
cat >>"$d/driver.ml" <<'ML'
let ()=
 let n=int_of_string Sys.argv.(3) and s=int_of_string Sys.argv.(2) in
 let _,ps,_=generate n 9 s in
 let hist=Array.make 17 0 in
 let rec count d=function
 | Bucket(_,xs)->hist.(d)<-hist.(d)+Array.length xs
 | Fork cs->Array.iter(count(d+1))cs in
 count 0 (classify 15 ps);
 Printf.printf "%d,%d" n s; Array.iter(Printf.printf ",%d") hist;print_newline()
ML
compile
cp "$d/bench" "$d/depth"
cp "$d/counted" "$d/bench"
cp "$d/verify" "$d/checked"
out=$PWD/scale-data
mkdir -p "$out/small"
pids=()
for dist in uniform clustered;do
 for seed in 12345 12346 12347;do
  (
   "$d/plain" time "$seed" 1000000 "$dist" 9 >"$out/$dist-$seed.time"
  ) &
  pids+=($!)
 done
done
for pid in "${pids[@]}"; do wait "$pid"; done
for n in 1000000 100000;do
 pids=()
 dir=$out
 if [ "$n" = 100000 ];then
 dir=$out/small;fi
 for dist in uniform clustered; do
  (
   for seed in 12345 12346 12347;do
    "$d/depth" depth "$seed" "$n" "$dist" 9
    if [ "$n" = 100000 ] && [ "$dist" = uniform ]; then continue;fi
    f="$dir/$dist-$seed"
    if [ "$n" = 100000 ];then "$d/plain" time "$seed" "$n" "$dist" 9 >"$f.time";fi
    "$d/bench" count "$seed" "$n" "$dist" 9 >"$f.count"
    "$d/marked" count "$seed" "$n" "$dist" 9 >"$f.marked"
    for mode in check stress; do
     "$d/verify" "$mode" "$seed" "$n" "$dist" 9 2>"$f.$mode"
    done
   done
  ) >"$out/$n-$dist.depth" &
  pids+=($!)
 done
 for pid in "${pids[@]}"; do wait "$pid"; done
done
for dist in uniform clustered; do cat "$out/"*-"$dist.depth" >"$out/$dist.depth";done
bash medium.sh "$out" "$d"
python3 scale.py "$out"
