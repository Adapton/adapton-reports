#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
d=$1
mkdir -p "$d"
cp "$ML"/src/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml "$d"
python3 peek_build.py "$d"
python3 height_build.py "$d"
python3 cloud_build.py "$d" time
python3 scaling/build.py "$d"
python3 local_work.py "$d/scale.ml"
cd "$d"
for m in bench stats;do
 if [ "$m" = bench ];then sed -e 's/merged:= !merged+na+nb;//' -e 's/scanned:= !scanned+hi-lo;//' scale.ml > timing.ml;f=timing;else f=scale;fi
 ocamlopt -o "$m" siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml "$f.ml"
done
