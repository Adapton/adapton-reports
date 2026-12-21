set -eu
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
out=$PWD
cp "$PORT"/{siphash,symbol,proj,history}.ml "$d"
cd "$d"
for mode in time count; do
 cp "$PORT/engine.ml" .
 cp "$out/closure.ml" .
 sed -i '/^let set_signaled/i let signals=ref 0' engine.ml
 if [ "$mode" = count ];then
  sed -i '/x.signaled <- b;/a\    if b then incr signals;' engine.ml
  sed -i '/count vertices/a\  visited := !visited + high - low;' closure.ml
 fi
 ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml closure.ml -o "$out/$mode-run"
done
