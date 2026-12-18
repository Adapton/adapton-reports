set -e
cd "$D"
if [ "$1" = ml ];then
mkdir -p ml/bench
cp -r $U/ports/ml/{src,dune,dune-project,adapton.opam} ml/
cp $H/live.ml ml/bench/main.ml
cp $H/../ms14/monotonic.c ml/bench
echo '(executable (name main) (libraries adapton unix) (foreign_stubs (language c) (names monotonic)))' >ml/bench/dune
(cd ml;dune build --profile release bench/main.exe)
python $H/measure.py ml $D/ml/_build/default/bench/main.exe
else
mkdir -p rust
cp -r $U/ports/rs/{src,Cargo.toml,Cargo.lock} rust/
echo 'pub fn dead_count()->usize {with(|e|e.slots.iter().map(|s|s.dead as usize).sum())}' >>rust/src/lib.rs
cd rust
cargo build --offline --release --lib
rustc --edition=2021 -O -L dependency=target/release/deps --extern adapton_rs=target/release/libadapton_rs.rlib $H/live.rs -o $D/rs
python $H/measure.py rs $D/rs
fi
