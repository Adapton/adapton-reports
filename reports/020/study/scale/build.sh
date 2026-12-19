#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
ml=${ML:-../../../../src}
sed '/^let run (q,source)/,$d' ../fifo/fifo.ml > frontier.ml
sed -n '/^let flip =/,/^ {old with name/p' ../bfs/integrated.ml | sed 's/(old:int H.t)/(old:\x27a H.t)/' > helpers.inc
sed '/^INSERT$/r helpers.inc
/^INSERT$/d' scale.in > scale.ml
ocamlopt -I +unix unix.cmxa -I "$ml" "$ml"/{siphash,symbol,proj,history,engine,hash_trie}.cmx frontier.ml scale.ml -o scale
