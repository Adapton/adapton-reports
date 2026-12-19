#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
mkdir -p runs
one_seed(){
 local s=$1 k r e
 for r in remote start goal; do
   e=64
   if [ "$r" = remote ]; then e=512; fi
   for k in 1 2 4 8 16; do
    ./scale "$s" "$k" "$r" "$e" 3 > "runs/$s-$r-$k.tmp"
    mv "runs/$s-$r-$k.tmp" "runs/$s-$r-$k.csv"
   done
 done
}
pids=()
for s in 12345 12346 12347; do one_seed "$s" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
