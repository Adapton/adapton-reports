#!/bin/bash
set -eu
out=$1
bin=$2
for n in 200000 300000 500000;do
 mkdir -p "$out/$n"
 pids=()
 for dist in uniform clustered;do
  for seed in 12345 12346 12347;do
   "$bin/plain" time "$seed" "$n" "$dist" 9 >"$out/$n/$dist-$seed.time" &
   pids+=($!)
  done
 done
 for pid in "${pids[@]}";do wait "$pid";done
 echo "$n timings complete"
done
for n in 200000 300000 500000; do
 mkdir -p "$out/$n"
 pids=()
 for dist in uniform clustered;do
  (
   for s in 12345 12346 12347;do
    f="$out/$n/$dist-$s"
    "$bin/depth" depth "$s" "$n" "$dist" 9
    "$bin/bench" count "$s" "$n" "$dist" 9 >"$f.count"
    "$bin/marked" count "$s" "$n" "$dist" 9 >"$f.marked"
    for mode in check stress;do
     "$bin/checked" "$mode" "$s" "$n" "$dist" 9 2>"$f.$mode"
    done
   done
  ) >"$out/$n/$dist.depth" &
  pids+=($!)
 done
 for pid in "${pids[@]}";do wait "$pid";done
 echo "$n checked"
done
