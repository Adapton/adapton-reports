set -eu
out=$PWD
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{siphash,symbol,proj,history,engine,hash_trie}.ml frontier.ml "$d"
sed -e 's/else if client="cached"/else if client="cached" || client="all"/' \
 -e '/^let search_b/r priority.ml' \
 -e 's/thunk root search_b (H.empty ~name:init ~depth)/thunk root weighted ()/' \
 -e 's/else fresh_bfs free/else weighted ()/' \
 -e 's/assert((d,next)=fresh_bfs free)/validate (d,next)/' scene.ml > "$d/bench.ml"
cd "$d"
for mode in time count; do
 cp "$PORT/engine.ml" .
 sed -i '/^let set_signaled/i let signals=ref 0' engine.ml
 if [ "$mode" = count ];then sed -i '/x.signaled <- b;/a\    if b then incr signals;' engine.ml;fi
 ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml hash_trie.ml frontier.ml bench.ml -o "$out/priority-$mode"
done
