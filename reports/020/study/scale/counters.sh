set -eu
cd "$(dirname "$0")"
ml=${ML:-../../../../src}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$ml"/{siphash,symbol,proj,history,engine,hash_trie}.ml frontier.ml "$tmp/"
patch -s -d "$tmp" -p0 < counts.patch
python3 unique.py
python3 counters.py "$tmp"
(cd "$tmp"; ocamlopt -I +unix unix.cmxa siphash.ml symbol.ml proj.ml history.ml engine.ml hash_trie.ml frontier.ml counted.ml -o counted)
echo seed,edit,puts,gets,forces,misses,reevaluations,reuses,signaled,aligned,repair_aligned,repair_checks,readers_scanned,pub_puts,pub_gets,pub_forces,pub_misses,pub_reevaluations,pub_reuses,pub_signaled,pub_aligned,pub_repair_aligned,pub_repair_checks,pub_readers_scanned,new_name,frontier_only,trie_only,both,other,equal_fifo,visited_writes,pops > costs.csv
for s in 12345 12346 12347; do
 "$tmp/counted" "$s" 8 walk 64 0 5 7 >>costs.csv 2>"$tmp/$s.trace"
 cmp "$tmp/$s.trace" paths/$s.trace
done
