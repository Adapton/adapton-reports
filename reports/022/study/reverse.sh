#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$d"
cp reverse.ml "$d"
(cd "$d";ocamlopt -o reverse $(ocamldep -sort *.ml))
if [ "${1:-}" = neighbors ]; then
 "$d/reverse" time neighbors > reverse-neighbors.csv
 "$d/reverse" check neighbors
else
 "$d/reverse" time > reverse.csv
 "$d/reverse" check
fi
