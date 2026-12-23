# Can a per-thunk signaled mask speed up repair?

[Session rankings, paired changes from Fixed and work counts](results.md)

## Keep Fixed as the browser baseline

The mask is correct on these traces. Its speed depends on how the engine
uses it and on the compilation target. In Chrome, skipping ahead showed
a small advantage in paired sessions that did not consistently carry
through to the workload medians. In native OCaml, checking for any
signaled edge helped more consistently than skipping ahead. Typed
Incremental had the lowest session and repair medians throughout.

### Chrome after js_of_ocaml

Cumulative milliseconds at edit 128 including opening. Lower is better.
Each row comes from a separate job. Compare across a row.

| Workload | Fixed | Maintain | Mask | Skip | Incremental | Incremental typed |
|---|---:|---:|---:|---:|---:|---:|
| Lazy, near | 27.60 | 26.85 | 26.45 | 25.95 | 27.80 | 24.05 |
| Lazy, far | 34.30 | 34.20 | 33.85 | 34.55 | 34.50 | 30.45 |
| Lazy, uses | 35.70 | 37.25 | 37.15 | 36.80 | 35.30 | 32.75 |
| Plain, near | 37.25 | 37.45 | 36.80 | 38.30 | 38.55 | 33.20 |
| Plain, far | 37.25 | 38.80 | 37.75 | 37.85 | 35.05 | 33.05 |
| Plain, uses | 16.30 | 17.50 | 16.85 | 15.55 | 17.30 | 15.45 |

Mask beat Fixed in three of six session medians. Skip beat Fixed in
two. On plain use-only edits, Skip came within 0.10 ms of typed
Incremental, but repairs still took 9.85 versus 7.70 ms. With plain
nearby edits, Skip took 38.30 ms against 33.20 ms for typed Incremental.

### Why pairing matters

We also subtract Fixed from Skip within each rotation before taking
medians. By that measure Skip shortened sessions in 14 of 18 seed and
workload pairs, but shortened repairs in only 11. These comparisons
reuse the same three seeds and do not establish a general speedup.

For example, with lazy trimming and use-only edits, Fixed's session
medians for seeds 17, 42 and 73 were 35.45, 39.55 and 35.70 ms.
Skip's were 33.50, 37.25 and 36.80 ms. Two seeds improved, yet the
middle time for Skip was higher. A median of differences answers a
different question from the difference between two medians. Retain
the session ranking for the end-of-trace comparison.

### Native OCaml

Mask had the fastest Adapton session median in five of six workloads
and stayed within 8% of typed Incremental in each. Skip increased
paired repair time against Fixed in all six workloads. The largest
increase was 2.06 ms on plain nearby edits. On this short trace shape,
computing the next position may cost more than scanning a few direct
references. Longer or more sparsely signaled traces need a separate test.

## What the bitmask records

Bit *i* is set exactly when edge *i* of the thunk's trace is live and
signaled. The fixed scope client has three to five edges per thunk.
The prototype adds a bit value to each edge and an integer to each
thunk. It keeps direct references, the original live and signaled flags
and the ordinary signaling walk. It avoids the indexed owner lookup in
the [spatial inlining trial](../inline/README.md).

* **Fixed** uses [fixed trace replay](../links/README.md) with both
  equality optimizations. It scans for a live signaled edge.
* **Maintain** updates the mask but continues scanning. This control
  includes the cost of maintaining the extra fields and their layout.
* **Mask** also tests the mask for a signaled edge in constant time.
  It still walks the trace in order during repair.
* **Skip** additionally selects the lowest set bit in the unvisited
  suffix. It reads the current mask after each nested demand and
  restarts at the beginning if only earlier bits remain.
* **Incremental** compares outgoing environments structurally.
  **Incremental typed** uses Adapton's exact integer-array comparison.
  Both observe a tree of answers from the same checker.

### Why nested repair matters

A parent reads a cell, then forces a child that writes the cell. A change
to the child's input signals the force. During repair the parent passes
its earlier read, then the child updates the cell and returns the same
unit result. If the parent relies on a snapshot of the original mask, it
can miss the newly signaled read and return a stale answer. The regression
test repeats this case, demands again without editing, then changes and
restores the input before demanding.

The mask resets when the entire old trace becomes pending. Replay
reactivates each edge unsignaled. The engine preserves signals that arrive
during evaluation. In verification runs, the prototype rebuilds the
expected bit pattern from live edges to check mask reads and settled
thunks. The driver compares eleven counters after every demand across
the four Adapton builds. All six clients must agree on program, edits,
chunk cuts and checker work across both targets. A separate flat resolver
checks every answer at opening and after each edit.

## Workload and reproduction

The [scope workload](../links/README.md#what-the-jobs-check) uses 50,000
fixed positions, 512 base names and 97 K9 chunks. For seed 17 in the
distant trace, slot 6440 binds name 512 and the next edit reads it at
27160. Near and far change bindings and reads. Uses changes only reads.
Plain carries bindings forward. Lazy defers shrinking until a binding
changes. Every edit ends in a root demand with all answers ready.

Run `opam exec -- python3 -u tools/report030/scope_signaled.py 512 far lazy`
from the [pinned benchmark](https://github.com/Adapton/adapton-ml/blob/2c0caae14caa0eabfe90157760b86b997390c85d/tools/report030/scope_signaled.py),
substituting near, far or uses and plain or lazy. The [jobs](https://github.com/Adapton/adapton-ml/actions/runs/51456979796)
use release builds of OCaml 5.4.1, Incremental v0.17.0 and js_of_ocaml
6.4.1. Each job rotates the six clients through each starting position
for seeds 17, 42 and 73. Target order alternates. Each trial starts a
fresh native process or Chrome page. Timing includes setup, submission
and demand. It excludes generating edits, checking answers, flattening
outputs and collecting counters. Compare within a job.

Run `python3 ../links/reduce.py --signaled` here to validate coverage
and regenerate the tables. The files retain Chrome versions, TRACE
cumulative microseconds, WORK pairs of chunks and slots checked and
COUNTS in the [fixed-link order](../links/README.md#reproduce).
This isolated timing test does not measure space, integrated Hazel or
Fresh. It assumes stable targets and trace order. A general engine would
need a strategy for longer or changing traces.
