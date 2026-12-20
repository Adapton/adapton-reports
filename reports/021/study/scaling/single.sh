#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$1
sed '/^let combine /,$d' "$d/timing.ml" > "$d/base.ml"
grep '^let boundary ' "$d/timing.ml" >> "$d/base.ml"
cat single.ml >>"$d/base.ml"
cat "$d/base.ml" single-run.ml > "$d/one.ml"
sed -e 's/let n=Array.length xs in/let n=Array.length xs in scanned:= !scanned+n;/' -e 's/let z=turn a b i in/incr merged;let z=turn a b i in/' "$d/one.ml" > "$d/meas.ml"
cd "$d"
for m in one meas;do
 ocamlopt -o "$m" siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx "$m.ml"
done
sed 's/if b=1 \&\&/if j>=3 \&\& b=1 \&\&/' timing.ml >control.ml
ocamlopt -o control siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx control.ml
