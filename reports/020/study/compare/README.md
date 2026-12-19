# Single-cell comparisons in Report 020

Use OCaml 5.3.0 and [adapton-ml at e8ee5d4](https://github.com/Adapton/adapton-ml/commit/e8ee5d4915668745a8e7253fe51c49997ae66a23). From this directory run `ML=/absolute/path/to/adapton-ml bash run.sh` to replace both CSV files or `python3 summarize.py` to read the recorded runs. The weighted benchmark reads ../snapshots.txt.

Both CSV files use this column order without a header.

    seed,size,workload,level,rep,variant,initial_us,edits_us,signals,reevaluations,misses,repair_checks,gets,readers_scanned

Size is the multiplier of the 14 × 16 board for weighted A* or the number of points for the hull. Each run starts from an empty graph. Rep 0 collects direct edit counts only, including publication and demand. Ignore its times. Reps 1–7 time the build and the entire sequence of 128 edits in CPU microseconds with counts and history disabled. The zero count fields in these rows mean disabled. OCaml Sys.time excludes waiting for the CPU. Timings include answer checks and exclude generation of inputs and oracle answers. The order rotates among fresh, exact and test. Symbols for the input and static board layout are prepared once.

The summary prints size, workload, level, then exact/test totals over the three count runs for signals, re-evaluations, misses, repair checks, gets and readers scanned. The final three columns give fresh/exact/test milliseconds for the first answer, edits alone and cumulative time. Take the median of the seven runs per seed, then the median across seeds. Sum build and edits within each run before taking medians for cumulative time.

The frontiers retain the cheapest distance and first step. The weighted oracle is fresh A* with the same relaxation loop. Hull validation uses gift wrapping on the full point set. The timed fresh hull baseline scans in x order with the same final convexity test as the tree variant. The level-tree variant chooses a structural pivot rather than the most distant point, so the final pass is necessary.
