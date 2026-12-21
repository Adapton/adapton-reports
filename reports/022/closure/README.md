# Full directed closure · workload card

Use the Report 22 matrix study’s adapton-ml source and OCaml 5.3 native compiler. See closure.ml and run.py. Start from a fixed adjacency array in vertex order. CPU startup includes all client preprocessing. The edit schedule and common raw graph generation are outside timing.

Generate a forward chain (first or last eighth edits), linked diamonds (shortcut or arm), disconnected rings of 16 vertices, one ring, or two equal rings with one or two forward bridges. Each edit uses an existing edge handle. For the sole bridge at 1024 remove 0 → 512, demand, then restore 0 → 512 and demand. Use the same one-absent-edge protocol for every client. Measure 16 pairs, repeat positions allowed.

Demand all positive-length paths, including self only on cycles. A single root forces a binary tree over rows. The solver shares a packed bitset per strongly connected component. Fresh runs the same solver on the whole input. The incremental client cuts only between forward-dependent blocks, using local symbol levels and deferring cuts past backward edges. One large cycle can prevent every cut. One omission cell per input chunk, one solver thunk per output chunk. No maintained transpose. Charge for all force dependencies. No export in timing.

Record observed widths, signals, reruns, misses, reads, forces and vertices solved independently of timing. Check all rows against traversal separately. Use seeds 12345–12347, medians and strict sustained lead through 32 edits. See run.py for sizes and repetition count.

## Reproduction

From this directory export PORT pointing at adapton-ml/src, then run the following with OCaml 5.3.0, Bash and Python 3.

```sh
bash build.sh
python3 run.py
python3 histories.py
bash history.sh 4096 shortcut 12345 6 > shortcut-history.json
```

Use a clean samples directory after any change. The source inputs to build.sh are siphash.ml, symbol.ml, proj.ml, history.ml and engine.ml. The time build uses Timing mode. The count build adds a counter at the engine's transition to signaled and at the local solver. Signal counts omit Here in performance mode. The history script labels the first edit pair and validates the results. Each history includes one extra signal to the outer demander on each edit. Counts in the sweep come from performance counters.

JSON rows use k=0 for fresh. us and bySeed hold cumulative CPU microseconds including the first answer. counts is indexed by seed, then edit 0–32. Its fields are signals, reevaluations, misses, gets, forces, vertices solved and changed ordered pairs. The last field is a separate comparison of materialized answers outside the measured kernel. peaks excludes edit zero. edges stores the 16 ordered pairs per seed. Three distinct seeds can yield the same edit schedule, particularly for the unique bridge.
