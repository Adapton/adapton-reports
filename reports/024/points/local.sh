#!/bin/bash
set -eu
cd "$(dirname "$0")"
# A separate, untimed run. Count the actual tests inside bucket encoding.
source <(sed '/^run_mode time/,$d' sweep.sh)
sed -i -e '/^let displacement /i let tests=ref 0 and encoded=ref 0' \
 -e '/^let rec emit /i let bucket_displacement gs x y =\n incr encoded; L.fold_left(fun (i,j) g->incr tests;if axis g x y<g.pos then i,j\n else if g.vertical then i+g.width,j else i,j+g.width)(0,0)gs' \
 -e 's/displacement gs p.x p.y/bucket_displacement gs p.x p.y/' \
 -e '/if counts then(reset_stats/i\  tests:=0;encoded:=0;' \
 -e '/times.(i)<-/a\  if mode="local" then Printf.printf "%s,%d,%d,%d\\n" tag i !encoded !tests;' "$d/driver.ml"
compile
run_mode local
