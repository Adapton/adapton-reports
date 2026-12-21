# Dense product recording

From reports/029, run PORT=/path/to/adapton-ml/src python3 record.py with OCaml 5.3.
Use the same engine sources as Report 27. The script instruments Report 22's
polish/scaled.ml in a temporary directory. Seed 12345, dense positive entries,
K3 local symbol cuts and dimensions 32, 64, 128, 256. A row block and B column
block each have one omission cell. Remove one entry, demand product, restore
the same entry, demand product. Repeat for the first three edit pairs per
side. The root returns the complete tree. Check every output entry after
every demand against the independent integer reference in scaled.ml.
No timing or new performance claim. History mode only. The compact replay
stores active dependencies and repair events, not value strings or CPU time.

# Variant recordings

Run python3 variants.py from this directory with the same PORT. The script
uses Report 26 multi.ml with 128 slots, 8 spellings at K3 and the first three
binder removal/restore pairs, Report 22's isolated pivot generator with
256 Gaussian or uniform disk points at K3 and its first three pivot pairs,
and Report 27's OCaml deferred and filtered builders on Report 25's
balanced sticky tree with 256 keys at K4 and the same first three replacements.
Seed 12345 throughout. Each source retains its answer check. Hull verification
peeks at the demanded output tree to avoid generating observer reads.
The prefix limit uses rank rounded up and may finish a chunk. The first
chunk uses deferred fallback. These runs use smaller workloads and local
levels for readability and make no timing claims. Numeric indices start at
zero except the displayed source lines. The compact files are gzip JSON
encoded as Base64. traces.py follows each demand root through current traces.
