#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
ml=${ML:-../../../../src}
sed '/^let run (q,source)/,$d' ../fifo/fifo.ml > frontier.ml
sed '/^let baseline=/,$d' ../search.ml > board.ml
ocamlopt -I +unix unix.cmxa -I "$ml" "$ml"/{siphash,symbol,proj,history,engine,hash_trie}.cmx frontier.ml board.ml integrated.ml -o pilot
cd ..
BFS=1 ./bfs/pilot "$@"
