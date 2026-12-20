#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine}.ml hop.ml "$d"
(cd "$d"; ocamlopt -o hop siphash.ml symbol.ml proj.ml history.ml engine.ml hop.ml)
"$d/hop" "$@"
