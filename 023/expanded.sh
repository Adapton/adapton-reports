#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$1
sed -e 's/changes=64/changes=1/' -e '/^let rec produce /,$d' "$d/base.ml" > "$d/expanded.ml"
cat output.ml expanded.ml >>"$d/expanded.ml"
(cd "$d";ocamlopt -o expanded siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx expanded.ml; ./expanded 12345 24 circle 2 trace 2 2) >expanded.json 2>"$d/expanded.txt"
diff -u <(grep -v "^reserve " output.txt) "$d/expanded.txt"
