#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$1
cp merge.ml "$d/merge.ml"
(cd "$d"; ocamlopt -o merge siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx merge.ml; ./merge 2>merge.txt) >merge.json
cp "$d/merge.txt" .
