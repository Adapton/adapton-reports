set -eu
cd "$(dirname "$0")"
ml=${ML:-../../../../src}
python3 unique.py
ocamlopt -I +unix unix.cmxa -I "$ml" "$ml"/{siphash,symbol,proj,history,engine,hash_trie}.cmx frontier.cmx unique.ml -o unique
mkdir -p paths
for s in 12345 12346 12347;do
 ./unique "$s" 8 walk 64 3 5 7 >paths/$s.csv 2>paths/$s.trace
done
