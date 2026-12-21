set -eu
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
out=$PWD
cp "$PORT"/{siphash,symbol,proj,history,engine,hash_trie}.ml frontier.ml "$d"
sed '/^type .a result=/,$d' scene.ml > "$d/bench.ml"
sed -n '/^let weights=/p;/^let terrain=/p' priority.ml >> "$d/bench.ml"
cat multi.ml >> "$d/bench.ml"
cd "$d"
for mode in time count; do
 cp "$PORT/engine.ml" .
 sed -i '/^let set_signaled/i let signals=ref 0' engine.ml
 if [ "$mode" = count ];then sed -i '/x.signaled <- b;/a\    if b then incr signals;' engine.ml;fi
 ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml hash_trie.ml frontier.ml bench.ml -o "$out/multi-$mode"
done
