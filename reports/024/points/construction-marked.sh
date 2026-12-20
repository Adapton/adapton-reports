#!/bin/bash
set -eu
cd "$(dirname "$0")"
# Reuse the same client. Exercise every spatially marked ID separately.
source <(sed '/^compile$/,$d' construction.sh)
sed -i -e '/^ let keys,points,schedule=generate/c\ let keys,points,_=generate n k seed in\n let schedule=Array.of_list(L.filter_map(fun p->if p.mark then Some p.id else None)(Array.to_list points))in' \
 -e '/^ let last=if trace/c\ let last=2*Array.length schedule in' \
 -e '/^let ()=$/,$d' "$d/driver.ml"
cat >>"$d/driver.ml" <<'ML'
let ()=trial (int_of_string Sys.argv.(3)) 9 (int_of_string Sys.argv.(2)) 1 true
ML
compile
cp "$d/bench" "$d/plain"
cp "$d/base" "$d/engine.ml"
sed -n '/^ sed -i/,/engine.ml"$/p' run.sh >"$d/instrument"
source "$d/instrument"
compile
source <(sed -n '/^batch(){/,/^}/p' construction.sh)
batch count bench >construction-marked.csv
batch check plain >construction-marked-check.txt
