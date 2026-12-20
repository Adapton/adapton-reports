#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$d"
python3 peek_build.py "$d"
python3 height_build.py "$d"
python3 cloud_build.py "$d" time
sed '/^let ()=if Sys.argv/,$d' "$d/cloudbench.ml" >"$d/bench.ml"
cat local.ml >>"$d/bench.ml"
sed '/^let ()=/,$d' cloud_run.ml >>"$d/bench.ml"
cat local_run.ml >>"$d/bench.ml"
if [ "${WORK:-}" = 1 ];then python3 local_work.py "$d/bench.ml";fi
(cd "$d";ocamlopt -o bench siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml bench.ml)
for s in ${SEEDS:-12345 12346 12347}; do
 for w in ${CASES:-gaussian disk circle};do
  for k in ${LEVELS:-5 7 9 11}; do
   for mode in ${MODE:-time static}; do
    "$d/bench" "$s" "${N:-10000}" "$w" 7 "$mode" "${EDITS:-128}" "$k"
   done
  done
 done
done
