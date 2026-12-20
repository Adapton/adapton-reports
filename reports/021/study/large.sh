#!/bin/bash
set -eu
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$build/"
(cd "$build"; ocamlopt -c siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml)
python3 peek_build.py "$build"
sed -e '/^let expected=/,+1d' -e '/^let answers=/d' -e '/^let methods=/,$d' -e 's/let edits=128/let edits=int_of_string Sys.argv.(6)/' "$build/timed.ml" >"$build/big.ml"
cat large.ml >>"$build/big.ml"
ocamlopt -I "$build" "$build"/{siphash,symbol,proj,history,engine,list,counters,level_tree}.cmx "$build/big.ml" -o "$build/big"
for n in "$@"; do
 for mode in ${MODES:-time chain fresh};do
  "$build/big" 12345 "$n" "${CASE:-jump}" 7 "$mode" "${EDITS:-128}"
 done
done
