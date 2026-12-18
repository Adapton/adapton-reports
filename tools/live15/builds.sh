set -e
cd "$D"
case "$1" in
lean)
cp -r "$U/ports/lean" lean
cd lean
patch -p1 <"$H/lean.patch"
export PATH=$(echo $U/compiler/lean-*/bin):$PATH
lake build AdaptonLean:static
L=$(echo $U/compiler/lean-*/lib/lean)
lake env lean -R $H -c $D/l.c $H/Live.lean
lake env leanc -O3 -c $D/l.c -o $D/l.o
gcc -o $D/leanexe $D/l.o $(find .lake/build/ir -name '*.o.export' ! -name 'Crossover.*') -L$L -Wl,-rpath,$L -lleanshared -lleanshared_1 -lleanshared_2 -lInit_shared
python $H/measure.py lean $D/leanexe
;;
fum)
mkdir -p fumola
cp -r "$U"/fumola/{Cargo.*,crates,fumola} fumola/
cd fumola
patch -p1 <"$H/fum.patch"
cargo build --release -p fumola --bin fumola-eval --no-default-features --locked
python "$H/measure.py" fum python "$H/fum.py";;
esac
