set -eu
cd "$(dirname "$0")"
ml=${ML:-../../../../src}
python3 trace.py
ocamlopt -I +unix unix.cmxa -I "$ml" "$ml"/{siphash,symbol,proj,history,engine,hash_trie}.cmx frontier.cmx trace.ml -o trace
mkdir -p histories
for mode in base split branch; do for dir in forward reverse;do
 p=histories/$mode-$dir
 ./trace 12345 8 fork 4 0 5 7 "$mode" "$dir" trace >$p.log 2>$p.spans
 head -5 $p.log >$p.csv
 tail -n+6 $p.log >$p.json
done;done
for seed in 12345 12346 12347;do
 for mode in base split branch;do
  ./trace "$seed" 8 fork 64 9 5 7 "$mode" forward time >"histories/$mode-$seed.timing"
 done
done
for seed in 12345 12346 12347;do
 ./trace "$seed" 8 fork 512 9 5 7 branch forward time >"histories/long-$seed.timing"
done
