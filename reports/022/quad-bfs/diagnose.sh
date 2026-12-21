set -eu
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
out=$PWD
cp "$PORT"/{siphash,symbol,proj,history,engine,hash_trie}.ml frontier.ml "$d"
sed '/^let ()=$/,$d' scene.ml > "$d/bench.ml"
cat compare.ml >>"$d/bench.ml"
python3 isolate.py >>"$d/bench.ml"
cat guard.ml >>"$d/bench.ml"
sed -n '/^let edge_names/,$p' trace.ml >>"$d/bench.ml"
sed -n '/^let ()=$/,$p' scene.ml | sed -e 's/set_mode(if/set_mode(if mode="history" then History else if/' \
 -e 's/thunk root search_b (H.empty ~name:init ~depth)/thunk root (if Sys.argv.(7)="guard" then guarded else weighted) ()/' \
 -e 's/else fresh_bfs free/else plain_search ()/' \
 -e 's/reset_stats();/guard_pops:=0;reset_stats();/' \
 -e 's/assert((d,next)=fresh_bfs free)/validate (d,next)/' \
 -e '/^  let z=stats/i\  if mode="history" then dump i;' \
 -e 's/%d\\n"/%d %d\\n"/;s/!pops !spans/!pops !spans !guard_pops/' >>"$d/bench.ml"
sed "/^let edge_names/,$ d" "$d/bench.ml" > "$d/audit.ml"
cat pairs.ml >> "$d/audit.ml"
cd "$d"
for mode in time count; do
 cp "$PORT/engine.ml" .
 sed -i '/^let set_signaled/i let signals=ref 0' engine.ml
 if [ "$mode" = count ];then sed -i '/x.signaled <- b;/a\    if b then incr signals;' engine.ml;fi
 ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml hash_trie.ml frontier.ml bench.ml -o "$out/diag-$mode"
done
ocamlopt -I +unix unix.cmxa siphash.cmx symbol.cmx proj.cmx history.cmx engine.cmx hash_trie.cmx frontier.cmx audit.ml -o "$out/audit"
