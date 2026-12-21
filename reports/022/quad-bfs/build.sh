set -eu
d=$(mktemp -d)
cp "$PORT"/{siphash,symbol,proj,history,engine,hash_trie}.ml frontier.ml scene.ml "$d"
out=$PWD
cd "$d"
for mode in time count; do
 cp "$PORT/engine.ml" .
 sed -i '/^let set_signaled/i let signals=ref 0' engine.ml
 if [ "$mode" = count ];then sed -i '/x.signaled <- b;/a\    if b then incr signals;' engine.ml;fi
 ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml hash_trie.ml frontier.ml scene.ml -o "$out/$mode"
done
