set -eu
rustc -O plain.rs -o "$BIN/plainrs"
ocamlopt unix.cmxa plain.ml -o "$BIN/plainml"
d=$(mktemp -d)
cp "$PORT"/{symbol,siphash}.ml "$d"
cd "$d"
cat >cuts.ml <<'ML'
let () = for i=1 to 100000 do
 let k=Symbol.whole_level(Symbol.nat i)in
 if k>=8 then Printf.printf "%d %d\n"(i-1)k
done
ML
ocamlopt siphash.ml symbol.ml cuts.ml -o cuts
./cuts >"$BIN/positions"
