#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
ml=${ML:-../../../../src}
python3 fork.py
ocamlopt -I +unix unix.cmxa -I "$ml" "$ml"/{siphash,symbol,proj,history,engine,hash_trie}.cmx frontier.cmx fork.ml -o fork
mkdir -p runs
one_seed(){
 local s=$1 k
 for k in 1 2 4 8 16; do
  ./fork "$s" "$k" fork 64 3 > "runs/$s-fork-$k.tmp"
  mv "runs/$s-fork-$k.tmp" "runs/$s-fork-$k.csv"
 done
}
pids=()
for s in 12345 12346 12347; do one_seed "$s" & pids+=($!);done
for p in "${pids[@]}"; do wait "$p";done
