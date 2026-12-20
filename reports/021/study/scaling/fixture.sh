#!/bin/bash
set -eu
cd "$1"
sed -e 's/changes=64/changes=1/' base.ml >fixture.ml
cat >>fixture.ml <<'ML'
let ()=
 set_mode History;
 let update,ask,_,_,_=build()in
 let run()=ignore(ask())in
 run();update changes.(0) false;run();update changes.(0) true;run();
 print_endline(History.to_json(history()))
ML
ocamlopt -o fixture siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx list.cmx counters.cmx level_tree.cmx fixture.ml
./fixture 12345 24 circle 2 trace 2 2
