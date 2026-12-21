set -eu
out=$PWD
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
cp "$PORT"/{siphash,symbol,proj,history,engine}.ml "$d"
for mode in time count;do
 cp product.ml "$d"
 cd "$d"
 cp "$PORT/engine.ml" .
 sed -i '/^let set_signaled/i let signals=ref 0' engine.ml
 if [ "$mode" = count ];then
  sed -i '/x.signaled <- b;/a\    if b then incr signals;' engine.ml
  sed -i 's/row.(t)<-/incr work;row.(t)<-/;s/row.(c-off)<-/incr work;row.(c-off)<-/' product.ml
 fi
 ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml product.ml -o "$out/product-$mode"
 cd "$out"
done
