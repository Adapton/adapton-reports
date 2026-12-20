#!/bin/bash
set -eu
cd "$1"
sed '/^let inputs:/,$d' base.ml > coords.ml
cat >>coords.ml <<'ML'
let ()=Array.iteri(fun i(x,y)->Printf.printf "%d,%d,%d\n" i x y)cloud
ML
ocamlopt -o coords siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx coords.ml
./coords 12345 24 circle 2 trace 2 2
