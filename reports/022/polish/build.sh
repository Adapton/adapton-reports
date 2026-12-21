set -eu
out=$PWD
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{siphash,symbol,proj,history,engine,list,counters,level_tree}.ml ../../021/study/scaling/orientation.c "$d"
for mode in time count;do
 python3 hull.py "$mode" > "$d/hull.ml"
 cd "$d"
 cp "$PORT/engine.ml" .
 sed -i '/^let set_signaled/i let signals=ref 0' engine.ml
 if [ "$mode" = count ];then sed -i '/x.signaled <- b;/a\    if b then incr signals;' engine.ml;fi
 ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml list.ml counters.ml level_tree.ml orientation.c hull.ml -o "$out/hull-$mode"
 cd "$out"
done
