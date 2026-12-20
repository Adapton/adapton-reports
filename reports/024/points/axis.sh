#!/bin/bash
set -eu
cd "$(dirname "$0")"
source <(sed '/^run_mode time/,$d' sweep.sh)
cp "$d/driver.ml" "$d/original"
{
 sed '/^let rec emit /,$d' "$d/original"
 cat axis.ml
 sed -n '/^let apply /,$p' "$d/original" | sed \
 -e 's/let slot=cell(Symbol.text "edits")initial in/let current=ref(build_axes initial)in let slot=cell(Symbol.text "edits") !current in/' \
 -e 's/if check then advance world !state action;/if check then (advance world !state action;state:=apply !state action);/' \
 -e 's/state:=apply !state action;put slot !state/current:=update !current action;put slot !current/' \
 -e '/let c=force root in/a\  if mode="local" then (let lengths=Axis.lengths !current.xs @ Axis.lengths !current.ys in Printf.printf "%s,%d,%d,%d,%d,%d,%d,%d\\n" tag i !encoded !branches !probes (L.length lengths) (L.fold_left (+) 0 lengths) (L.fold_left max 0 lengths));'
} >"$d/driver.ml"
sed -i '/^module Axis/i let encoded=ref 0 and branches=ref 0 and probes=ref 0' "$d/driver.ml"
run(){
 for p in "${peaks[@]}";do
  echo "$1 $p" >&2
  "$d/bench" "$1" "$p"
 done >"axis-$1.csv"
}
compile
if [ "${1:-}" = smoke ];then "$d/bench" smoke 1025;exit;fi
run time
cp "$d/bench" "$d/verify"
sed -n '/^cp "\$d\/base"/,/^compile$/p' rolling.sh >"$d/counters"
source "$d/counters"
run count
sed -i '/^ let rec prefix /,/^ let rec lengths/{
 s/|Fork f->if/|Fork f->incr branches;if/
 s/let i=upper a x/let i=probe a x/
}' "$d/driver.ml"
sed -n '/^ let upper /,/^  in go 0 /p' axis.ml | sed 's/let upper/let probe/;s/in if a.(m)/in incr probes;if a.(m)/' >"$d/probe"
sed -i -e "/^module Axis = struct/r /dev/null" -e "/^ type t=E/r $d/probe" \
 -e '/let encode p ex ey=/a\    incr encoded;' \
 -e '/if counts then(reset_stats/i\  encoded:=0;branches:=0;probes:=0;' "$d/driver.ml"
compile
run local
for p in "${peaks[@]}";do "$d/verify" check "$p" >"$d/$p.csv" & done
wait
for p in "${peaks[@]}";do test "$(wc -l <"$d/$p.csv")" -eq 12;cat "$d/$p.csv";done >axis-check.csv
