#!/bin/bash
set -eu
cd "$(dirname "$0")/../../021/study"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$d"
python3 peek_build.py "$d"
python3 height_build.py "$d"
python3 cloud_build.py "$d" time
sed -i '/^ let phase i j=/i\ let samples=Array.make edits 0. and pos=ref 0 in
s/times.(j)<-times.(j)+.(Sys.time()-.t);/samples.(!pos)<-Sys.time()-.t;incr pos;/
 /Array.iter(fun i->phase i 0;phase i 1)changes;/q' "$d/cloudbench.ml"
cat >>"$d/cloudbench.ml" <<'ML'
 Printf.printf "%s,%d,%d,%s,0,0,0,%.0f" scenario seed height_level mode (init*.1e6);
 Array.iter(fun x->Printf.printf ",%.0f"(x*.1e6))samples;print_newline()
ML
(cd "$d";ocamlopt -w -26 -o cloud siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml cloudbench.ml)
for r in 1 2 3;do
 for s in 12345 12346 12347;do for w in gaussian disk circle;do
 for mode in time fresh;do "$d/cloud" "$s" 10000 "$w" 7 "$mode" 128 5;done
 done;done
 LEVELS=7 bash local.sh
done
