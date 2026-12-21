set -eu
out=$PWD
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{siphash,symbol,proj,history,engine,hash_trie}.ml frontier.ml "$d"
sed -e '/^let rec solve/e cat window.ml trace.ml' \
 -e '/^ | Next(u,s)/s/->memo/->if mode="history" then observe u s;memo/' \
 -e 's/client="project"/(client="retain" || client="project" || client="window")/' \
 -e 's/client="cached"/(client="cached" || client="wide")/' \
 -e 's/set_mode(if/set_mode(if mode="history" then History else if/' \
 -e 's/thunk root search_b/thunk root (if client="retain" then retain else if client="window" || client="wide" then window else search_b)/' \
 -e '/^  let z=stats/i\  if mode="history" then dump i;' scene.ml > "$d/trial.ml"
cd "$d"
for mode in time count; do
 cp "$PORT/engine.ml" .
 sed -i '/^let set_signaled/i let signals=ref 0' engine.ml
 if [ "$mode" = count ];then sed -i '/x.signaled <- b;/a\    if b then incr signals;' engine.ml;fi
 ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml hash_trie.ml frontier.ml trial.ml -o "$out/new-$mode"
done
