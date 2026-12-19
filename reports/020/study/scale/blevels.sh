#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
ml=${ML:-../../../../src}
ocamlopt -I +unix unix.cmxa -I "$ml" "$ml"/{siphash,symbol,proj,history,engine,hash_trie}.cmx frontier.cmx blevel.ml -o blevel
mkdir -p blevels
one_seed(){
 local s=$1 c p
 for c in 6 4 8 5 7 3 9 10 11;do
  for p in 5 3 7 4 6;do
   ./blevel "$s" 8 fork 64 3 "$c" "$p" > "blevels/$s-$c-$p.tmp" 2>>"blevels/$s.meta"
   mv "blevels/$s-$c-$p.tmp" "blevels/$s-$c-$p.csv"
  done
 done
}
pids=()
for s in 12345 12346 12347;do : > "blevels/$s.meta";one_seed "$s" & pids+=($!);done
for p in "${pids[@]}";do wait "$p";done
