#!/bin/bash
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{adapton,engine,symbol,siphash,history,proj,level_tree,list,list_tree,hash_trie,loop,random,counters}.ml "$d"
sed '/^let print_out/,$d' "$DRIVERS/listtree.ml" > "$d/ltbench.ml"
sed '/^let () =/,$d' "$DRIVERS/typecheck.ml" |sed 's/if perf then Performance/if perf then Timing/;s/Unix.gettimeofday/Sys.time/g' > "$d/tc.ml"
cp core.ml "$d"
cd "$d"
ocamlopt -I +unix -o core unix.cmxa $(ocamldep -sort *.ml)
./core
