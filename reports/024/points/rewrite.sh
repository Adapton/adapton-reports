#!/bin/bash
set -eu
cd "$(dirname "$0")"
source <(sed '/^batch time plain/,$d' tune.sh)
# Count output entries at each split and coalescence, not bytes or allocations.
sed -i -e '1i let split_slots=ref 0 and merged_slots=ref 0' \
 -e 's/|Leaf a->let n=total t in/|Leaf a->merged_slots:= !merged_slots+Array.length a+Array.length b;let n=total t in/' \
 -e 's/|Leaf a->let i=upper a x in let w=/|Leaf a->split_slots:= !split_slots+Array.length a;let i=upper a x in let w=/' \
 -e '/let start=Sys.time/i\ split_slots:=0;merged_slots:=0;' \
 -e '/let c=force root in/a\  Printf.printf "%s,%d,%d,%d\\n" tag i !split_slots !merged_slots;split_slots:=0;merged_slots:=0;' "$d/driver.ml"
compile
batch rewrite bench
