#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$d"
cp ../../023/observe.ml "$d"
sed -e '/let p=path\^string_of_int j in$/i\   match l.(j),r.(j) with Bucket(_, [||]),t|t,Bucket(_, [||])->t|_->' \
    -e '/^let build tree=/r fuse.ml' index.ml >"$d/index.ml"
sed '/^let ()=if trace/,$d' driver.ml >"$d/driver.ml"
cat >>"$d/driver.ml" <<'ML'
let ()=
 let seed=int_of_string Sys.argv.(2) and n=int_of_string Sys.argv.(3)in
 let lo=if n=10000 then 5 else 7 in
 let ks=Array.init (13-lo) (fun i->i+lo) in
 let rng=R.make[|seed;n;418|]in
 for rep=1 to (if timed then 4 else 1)do
  for i=Array.length ks-1 downto 1 do
   let j=R.int rng (i+1) in let k=ks.(i)in ks.(i)<-ks.(j);ks.(j)<-k
  done;
  Array.iter(fun k->
   if timed then(let inc=(rep+seed+k)mod 2=0 in trial n k seed rep inc;trial n k seed rep (not inc))
   else trial n k seed rep true)ks
 done
ML
cp "$d/engine.ml" "$d/base"
echo 'let signals=ref 0 and readers=ref 0 and checks=ref 0' >>"$d/engine.ml"
compile(){ (cd "$d";ocamlopt -o bench $(ocamldep -sort *.ml)); }
compile
cp "$d/bench" "$d/plain"
"$d/plain" smoke 12345 10000
batch(){
 local mode=$1 bin=$2
 for n in 10000 50000 100000;do
  echo "$mode $n $(date +%T)" >&2
  jobs=()
  for seed in 12345 12346 12347;do
   "$d/$bin" "$mode" "$seed" "$n" >"$d/$seed.out" 2>"$d/$seed.err" &
   jobs+=($!)
  done
  for pid in "${jobs[@]}";do wait "$pid" || { tail "$d"/*.err >&2;exit 1; };done
  if [ "$mode" = check ];then cat "$d"/*.err;else cat "$d"/*.out;fi
 done
}
batch time plain >construction-time.csv
cp "$d/base" "$d/engine.ml"
sed -n '/^ sed -i/,/engine.ml"$/p' run.sh >"$d/instrument"
source "$d/instrument"
compile
batch count bench >construction-count.csv
batch check plain >construction-check.txt
