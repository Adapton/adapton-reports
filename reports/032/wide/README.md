# Do signaled masks pay for long, sparsely signaled traces?

[Ranked sessions and repair times by edit type](results.md)

## When does skipping help?

With one signaled position per row, Skip improved on Fixed for the
longer traces. With eight signals, Skip lost to Fixed at every measured
width in Chrome. Incremental finished sooner than every Adapton build
in all eight jobs on both targets. These findings apply to this wide
weighted sum. They do not revise the earlier scope measurements.

### Chrome after js_of_ocaml

Cumulative ms through batch 128 for all 16 rows, including opening.
Lower is better. Compare clients within a row.

| Signals per row | Width | Fixed | Maintain | Mask | Skip | Incremental |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 10.2 | 9.8 | 8.9 | 9.4 | 5.4 |
| 1 | 32 | 21.2 | 22.0 | 20.3 | 19.4 | 8.9 |
| 1 | 128 | 42.3 | 45.0 | 40.6 | 38.9 | 16.5 |
| 1 | 512 | 122.6 | 124.4 | 112.0 | 109.1 | 30.2 |
| 8 | 8 | 26.1 | 25.8 | 25.6 | 27.5 | 9.8 |
| 8 | 32 | 28.6 | 33.6 | 30.9 | 34.6 | 12.1 |
| 8 | 128 | 83.9 | 88.7 | 86.6 | 86.3 | 29.3 |
| 8 | 512 | 168.2 | 177.4 | 169.0 | 170.3 | 42.3 |

Skip beat Fixed on all three paired seeds at widths 128 and 512 with
one signal. At width 8 the separate medians favor Skip but all three
paired comparisons favor Fixed. With eight signals, Fixed beat Skip
in every paired Chrome seed. Width alone is a poor selection rule.
These samples do not identify a density threshold or separate every
effect of signal count from the fraction of positions signaled.

### Where the time goes

At width 512 with one signal, the 112 stable batches fell from 17.9
to 6.9 ms with Skip. The 16 batches that changed derived values fell
from 32.3 to 30.0 ms. The row can skip unsignaled edges while checking
its cached result. Once a child value changes, the row body must still
force every leaf and rebuild the sum. Incremental took 2.3 and 7.1 ms
respectively. Its row consumes the list of settled integers without
making a fresh demand per element. This is a plausible contributor to
the gap, but the experiment does not isolate per-element force overhead.

At that width with eight signals, stable batches took 46.6 ms for
Fixed and 47.0 ms for Skip. Both still signal and check each edited
leaf. Skipping unused positions saved too little to improve the session.
A direct way to test the remaining cost is to compare the same aligned
edits and value-changing edits with a specialized fixed reduction that
can reuse settled children.

### Native OCaml

At width 512 with one signal, Skip reduced repairs from 8.85 to 5.80 ms
and the session from 22.32 to 19.39 ms. Incremental took 11.08 ms for
the session. With eight signals, Skip won narrowly at width 512
(26.77 versus 27.40 ms) and lost at every smaller width. That narrow
native win did not carry over to Chrome.

## Controlled workload

The [scope trial](../signaled/README.md) has only three to five edges
per thunk. Here the width is a parameter. This diagnostic uses 16
independent rows of 8, 32, 128 or 512 integers. Each row computes a
weighted sum after dropping each nonnegative input's low bit. At
zero-based position *j*, the weight is 1 + (*j* mod 17). The editor
reads all 16 sums at opening and after every batch.

A batch changes one or eight distinct positions per row. The generator
chooses one position uniformly within each equal-sized stratum. For
seed 17 at width 512 with one change, row zero first changes position
320 from 970 to 971, then position 408 from 254 to 255. Both edits leave
the derived values unchanged. Every eighth batch toggles the next bit
instead. All edited derived values then change, requiring a new sum in
each row. The 128 batches therefore include 112 opportunities to reuse
the sum and 16 full reevaluations. The generator deliberately favors
reuse. It is a mechanism test, separate from Hazel and the polished
scope benchmark. A signal count describes the wide thunk in one row.
Each edited leaf also receives a signal on its own read.

## Clients and checks

* **Fixed** keeps direct references to edges and reuses them in order.
  It scans the trace to find signals. Each row forces its leaf thunks
  in order and uses the same weighted sum on every reevaluation.
* **Maintain** adds a signaled mask but still scans. This control
  includes the extra fields and their maintenance.
* **Mask** uses a constant-time check for any live signaled edge.
  Up to 30 positions fit in one integer. Longer traces use 30-bit
  groups with one summary bit per nonempty group.
* **Skip** also jumps to the next signaled edge. It consults the
  current summary after nested repairs and wraps to earlier signals
  only when the suffix has none. The benchmark supports at most
  900 positions and keeps direct edge references.
* **Incremental** watches each integer and maps it to the derived
  integer. The row combines its dependencies with `I.all`, maps the
  same weighted sum and observes the result. Physical and structural
  equality agree on these immediate integer values. This comparison
  covers that fan-in implementation. It does not compare a running
  sum updated by deltas or a balanced reduction tree.

Before timing, a separate loop recomputes every answer directly.
All clients and targets must match on inputs, edits and answers.
The four Adapton builds also match eleven counters per demand.
The checks require exactly two signals per edited input, one leaf
reevaluation per changed slot and one row reevaluation per row on
every eighth batch. An additional nested test makes a child signal
64 earlier reads across group boundaries. A second demand and a
change followed by restoration check reuse.

## Reproduction

Use the [driver and generator](https://github.com/Adapton/adapton-ml/tree/49524fa73b917fc010d3f6cad36b7ad451dd99e0/tools/report030)
and [workflow](https://github.com/Adapton/adapton-ml/actions/runs/51459950278).
Run `opam exec -- python3 -u tools/report030/wide.py 512 1` with the
desired width and signal count. The release builds use OCaml 5.4.1,
Incremental v0.17.0 and js_of_ocaml 6.4.1. Each job rotates all five
clients through every starting position on seeds 17, 42 and 73.
Target order alternates. Each timing starts a fresh Chrome page or
native process. The timer covers graph construction, edits, propagation
and answer retrieval. It excludes input generation, checking and
counters. Compare within each job. Runner differences can move the
apparent crossover between widths.

The text files contain Chrome versions, TRACE cumulative microseconds
and COUNTS in the [fixed-link order](../links/README.md#reproduce).
Run `python3 reduce.py` to check the sample matrix and regenerate
the tables. This study measures time and work. It does not measure space.
