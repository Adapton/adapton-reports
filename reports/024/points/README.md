# Build a point-region quadtree

Native OCaml 5.3, adapton-ml 2c62f8f766c1a0fae20022a06c857676d2e9dc0f. Set PORT to its absolute src directory and run bash run.sh. Use the Timing, Performance (direct counters), check and history runs separately.

Generate independent uniform integer x and y in [0,65536), representing the unit square. IDs are input positions. Precompute symbols and 64 distinct positions outside timing. Delete the first selected ID from its original chunk and demand, restore that ID and demand again. Repeat for 128 actions. Exactly one omission at a time. Both clients pay for building the input tree and the owner table. K cuts by input ID level. A spatial region splits at its midpoint when at least two independently tagged point symbols reach K, down to unit resolution. East and south own ties. Absent children use a None slot with no published child cell. A leaf stores points in input order.

Fresh partitions the active input directly from the tree. The incremental client reduces partial quadtrees and publishes addressable cells. One force completes the index. Export, range queries and full reconstruction checks are outside timing. The timing comparison excludes an explicitly maintained index. Use 10K, seeds 12345–12347, three repetitions, median cumulative CPU time by repetition then seed. The small replay uses 24 points and a single pair.

## Coordinate candidates

Run bash coords.sh and python3 coords.py. Two alternative publication layers over the same level-tree reduction. At 10K, K8 and K9, compare 64 removal and reinsertion pairs and a separate sequence of 64 pairs inserting and deleting a strip on the existing root seam (x or y at 32768). The first two structural actions insert 256 units on x then remove them. A single named cell holds the gap vector. Widths grow by 32 per pair and axes alternate. One root force returns a complete sparse tree. The original membership comparison against fresh construction is a separate experiment. These candidates both carry placement on links. Time without counts, collect direct counts without history, then validate all coordinates and a range query.

## Reading the archives

Run `python3 summary.py` for the base construction sweep. In time.csv each row gives N, K, seed, repetition, incremental flag and cumulative CPU microseconds at steps 0 to 128. In count.csv the fields are N, K, seed, step, point ID, signals, reader visits in propagation, checks, reevaluations, misses, puts and forces. The direct counters are temporarily inserted into the engine for counted runs. Run `bash run.sh check 2>checks.txt` to record initial chunk summaries for each client. Each summary gives number of regions including vacant slots and the largest bucket. The two clients must match.

The coordinate CSV files begin with K, seed, repetition, workload and representation. The remaining fields are the same 129 cumulative times or the step and seven counters. coords.sh compiles the same input construction and reduction with a different publication layer. The point trials use exactly the same schedule as the construction sweep. The strip trials always keep 10,000 points. Every validation pass decodes every ID and world position and tests a pruned rectangle query against the full traversal. The two coordinate variants are candidates. No design choice is implied.

The 24-point viewer reads history.json, layout.txt and values.txt for point 23, and their split- counterparts for point 13. Layout records are read only with an empty thunk stack. Each @ starts a settled tree snapshot. A dash denotes a vacant child link. The final 24 rows are ID, x, y and whether the spatial symbol meets K. Neither performance run uses a history.
