# How much does a single fixed reader cost?

[Ranked timings and paired comparisons](results.md)

The [settled reduction study](../reductions/README.md) found that
Adapton could reuse a row's saved observations. Each input still had
its own named cell, a reader list and a read edge. If one fixed leaf
is the only reader, its position already tells us where to signal.
How much of the remaining cost can that eliminate?

## Results through batch 128

The private connection alone improved every session comparison with
Settled, on all 24 paired seeds in Chrome and all 24 native. Adding
direct leaf evaluation helped most when several inputs changed per row.
The comparison with Incremental depended on the compilation target.

### Chrome after js_of_ocaml

At width 8, Direct beat Incremental on all three seeds for each edit
count. At widths 32, 128 and 512, Incremental finished sooner than
every Adapton client in the job medians. For eight edits per row at
width 512, the session fell from 130.60 ms with Settled to 82.10 with
Compact, 72.50 with Direct and 68.80 with Bits. Incremental took 41.45.

With one edit per row at width 512, Bits reduced the session from
Indexed's 105.70 to 67.60 ms. Construction fell from 68.40 to 39.45 ms,
still well above Incremental's 13.85 ms. First demand took 20.55 versus
15.10 ms. Bits won repairs on all three seeds both here and at width
128. At width 512 it spent 3.85 versus 7.90 ms on batches with changed
values, enough to offset spending 4.45 versus 2.90 ms on stable ones.
Overall repairs took 8.30 versus 10.40 ms. Incremental finished the
session in 39.80 ms. With eight edits per row at that width, the
stable cost grew to 17.40 versus 11.45 ms and Bits lost repairs on
every seed. Each column uses independent medians.

### Native OCaml

Direct had lower median session time than Incremental in all eight
jobs. The smallest single-edit result was close (0.240 versus 0.244 ms)
and reversed when pairing by rotation, with Direct winning just one
seed. In the other seven jobs Direct won all three paired seeds.
For one edit per row at width 512, Bits constructed the graph in 7.24
versus 7.56 ms and finished in 10.90 versus 14.43 ms. Native performance
alone would give an overly optimistic picture for browser use.

## What to isolate next

Keep the private link for fixed regions with a proven sole reader.
On the browser target, measure what it costs to create and register
the remaining named leaf thunks. Compare them with private, preallocated
leaf slots addressed by position while retaining the same row edges and
demand order. Separately check whether direct signaling to a sole row
reader reduces stable repair work. This test does not attribute the
construction gap to any one operation.

## What the editor does

The [shared driver](https://github.com/Adapton/adapton-ml/blob/ae133fe1ec9a3d2a6c47e65ea83b0257a720246c/tools/report030/wide.ml)
demands all 16 weighted sums at opening and after each of 128 batches.
At position j, the contribution is the integer input divided by two,
rounded down, times 1 + (j mod 17). Each batch edits one or eight
positions per row, uniformly choosing one per equal-sized stratum.
For seed 17 and one edit per row at width 512, row zero first changes
position 320 from 970 to 971 and then position 408 from 254 to 255.
Both preserve the derived integer. Every eighth batch flips the next
bit instead, changing each edited derived value. Contributions can cancel.

## What each client maintains

* **Settled** scans each row's fixed edges, settles signaled leaves and
  recomputes the full sum from saved observations if any leaf changed.
  **Indexed** uses the same reduction with a summary of 30-bit groups.
* **Compact** stores a private mutable integer at the same index as its
  only reader, a named leaf thunk. A changed write invalidates that
  leaf's cache and signals its readers through the engine. Multiple
  writes before demand coalesce. Demand runs the ordinary thunk body
  on a cache miss. The observed old value survives on the row edge.
* **Direct** uses the same connection and scan. It evaluates the pure
  leaf function directly and updates both the leaf cache and the row
  edge's saved integer. **Bits** adds Indexed's signal lookup to Direct.
* **Incremental** uses one variable and a mapped leaf per input, then
  observes the weighted sum over each row's `I.all` list. Integer
  observations give the same physical and structural equality answers.

All Adapton variants retain named leaves and top-level roots with no
downstream readers. Only the three new variants give up general input
names, dynamic readers and independent rebinding. This private layout
requires a fixed cell-to-leaf mapping for the whole graph lifetime.
The scan and indexed paths both settle every signaled leaf, including
those after the first changed observation. The diagnostic deliberately
favors reuse. It measures time and engine work in isolation. It cannot
establish heap savings or predict integrated Hazel performance.

## Validation and reproduction

Use the [generator](https://github.com/Adapton/adapton-ml/blob/ae133fe1ec9a3d2a6c47e65ea83b0257a720246c/tools/report030/leaves.py),
[connection](https://github.com/Adapton/adapton-ml/blob/ae133fe1ec9a3d2a6c47e65ea83b0257a720246c/tools/report030/compact.ml)
and [workflow](https://github.com/Adapton/adapton-ml/actions/runs/51468363759).
Run `opam exec -- python3 -u tools/report030/leaves.py 512 1` for width
512 and one edit per row. Release builds use OCaml 5.4.1, Incremental
v0.17.0 and js_of_ocaml 6.4.1.

Separate runs check every answer against full recomputation, require
identical inputs, edits and answers across all clients and targets,
and compare each Adapton client's engine counters across targets.
Compact variants also check a same-value write, an unchanged derived
answer, two writes restoring a value before demand and later changes
on the same connection. Checks verify the saved integer and leaf
result, live targets and cleared signals.

Each job rotates six clients through all starting positions for each
seed (17, 42, 73), alternating target order. Each sample starts on a
fresh page or in a fresh process. Construction ends when the edit and
demand functions are ready. First demand includes any deferred setup.
The timer includes writes, propagation and answer retrieval, excluding
input generation, checks and counters. Compare within each job.

Each text file includes the Chrome version, TRACE records (width,
edits per row, seed, rotation, target, client, cumulative microseconds
at opening and after each batch, then a singleton construction time)
and COUNTS in [fixed-link order](../links/README.md#reproduce).
Each compact edit signals one engine edge instead of two. The direct
input update and specialized body work fall outside engine counters.
Run `python3 reduce.py` here to check the matrix and regenerate the tables.
