# Can a fixed reduction reuse settled children?

[Ranked timings, repair breakdowns and paired comparisons](results.md)

## What changed?

The [wide trace study](../wide/README.md) found that a signaled bitmask
can shorten the search for sparse signals. When one derived integer
changes, Fixed still reruns the sum and demands each child again.
Can we use the values already recorded on the edges? Alternatively,
could smaller reductions limit the work to the paths that changed?

## Results through batch 128

Settled beat Fixed on cumulative time in all eight Chrome jobs and
all eight native jobs, taking the median across rotations and then
across seeds. It won 21 of 24 paired Chrome seeds and all 24 native
seeds. Flat Incremental finished sooner than every Adapton variant
in every job median. Incremental also won every matched tree comparison.

### Chrome after js_of_ocaml

At width 512 with one edit per row, Indexed reduced cumulative time
from 106.65 to 70.45 ms. Settled took 79.20 ms. Most of the repair
gain came from reusing child observations. Across the 16 value-changing
batches, Fixed took 29.00 ms, Settled 4.45 and Indexed 3.95.
The index helped most on the 112 stable batches, reducing Settled's
12.80 ms to 6.45. With eight edits per row, Settled beat Indexed on
every paired seed at every width. The widest row took 112.90 ms with
Settled versus 147.10 with Fixed.

With one edit per row at width 512, the Fixed tree cut explicit
demands from 8,208 to 304 per value-changing batch across the 16
rows. Each edit now signaled ten edges instead of two, even on stable
batches. Repairs fell from 43.65 to 18.20 ms, but construction and
first demand rose from 62.55 to 86.10 ms. This was the only Chrome
job in which the Fixed tree beat flat Fixed overall. Incremental's
tree reduced repairs from 7.95 to 3.45 ms here but cost 35.40 ms
overall versus 28.95 flat. Its tree had a lower session median at
widths 8 and 128 with one edit. Both trees lost to their flat
counterparts at every width with eight edits per row.

### Native OCaml

At width 512 with one edit per row, Indexed repaired in 1.53 ms,
ahead of flat Incremental at 2.08 ms and behind its tree at 1.30 ms.
For the whole session, Indexed took 14.08 ms versus 10.69 flat
Incremental and 11.31 for its tree. Neither tree improved cumulative
time over its own flat baseline in any native job.

## What should we try next?

Keep the flat specialization as the next experimental baseline.
Indexing looks useful for very sparse, wide rows. For the widest
single-edit Chrome case, Indexed spends 59.55 ms opening versus
19.95 for flat Incremental. That difference alone is nearly as large
as the session gap. With eight edits, stable batches also remain
expensive (40.90 ms for Settled versus 9.40 for flat Incremental).
Test construction and stable leaf repair separately, starting with
a compact representation of each input and its one fixed reader.
Check that a later edit still signals the reader after an equal answer.

## Controlled workload

We rerun the same isolated diagnostic. Each of 16 rows computes the sum
of `(1 + j mod 17) * (input[j] / 2)` using integer division and zero-based
positions. The editor reads all row sums at opening and after each of
128 batches. Each batch edits one or eight positions per row, one
uniformly chosen in each equal-sized stratum. At width 512 with one
edit and seed 17, row zero first changes position 320 from 970 to 971,
then position 408 from 254 to 255. These low-bit flips leave the
derived integers unchanged. Every eighth batch flips the next bit,
changing every edited derived integer. Contributions can cancel.

This schedule deliberately favors reuse. It tests graph mechanisms
in isolation. It supplies no measurement of Hazel, the polished
checker, space consumption or dynamic graph changes.

## Six clients

* **Fixed** validates a flat trace and replays the whole weighted sum
  on a changed child, reusing direct edge references.
* **Settled** builds that trace at opening. On later demands it scans
  for signaled edges, settles all of them and compares each integer
  with its old observation. If any changed, it reads all saved integers
  in order to compute the full sum. It keeps no running delta.
* **Indexed** does the same work using the previous study's 30-bit
  groups and summary to find signaled positions.
* **Incremental** uses the same flat `I.all` and mapped sum as before.
* **Fixed tree** and **Incremental tree** multiply at the leaves and
  add at internal nodes, splitting the same ranges at their midpoint.
  Fixed uses two ordered demands per join. Incremental uses `I.map2`.
  Both can reuse unchanged subtrees. Both also maintain extra nodes
  and must handle paths from edited leaves even on stable batches.

The specialization assumes pure independent integer children, one
unchanging edge per position and a top-level root with no downstream
readers. A child cannot signal a sibling. The specialized driver updates
the cached answer directly, bypassing ordinary root demand and replay.
Its timing includes that shortcut. It cannot isolate the cost of a
single force, and it does not implement arbitrary nested repair.
Physical and structural equality agree for these integer observations.

## Checks and reproduction

Use the [generator](https://github.com/Adapton/adapton-ml/blob/55127f95d96519234c667c486058bc91337b674f/tools/report030/reductions.py),
[reduction](https://github.com/Adapton/adapton-ml/blob/55127f95d96519234c667c486058bc91337b674f/tools/report030/settled.ml),
[shared driver](https://github.com/Adapton/adapton-ml/blob/55127f95d96519234c667c486058bc91337b674f/tools/report030/wide.ml)
and [workflow](https://github.com/Adapton/adapton-ml/actions/runs/51463413771).
Run `opam exec -- python3 -u tools/report030/reductions.py 512 1`
with the desired width and number of edits per row. Release builds use
OCaml 5.4.1, Incremental v0.17.0 and js_of_ocaml 6.4.1.

Separate check runs compare every answer with direct recomputation
and require identical inputs, edits and answers across clients and
targets. The specialized checks also verify targets, live edges, saved
observations and cleared signals after repair. The Adapton counters
must agree across targets for each client and between Settled and
Indexed. Specialized driver loops and sum rebuilds are outside the
engine counters. A zero force count there still includes settling
signaled leaves via internal repair.

Each seed (17, 42 and 73) rotates all six clients through every
starting position. Target order alternates. Each timing uses a fresh
page or process and covers construction, writes, propagation and
answer retrieval. It excludes generating inputs, checking and counting.
Compare within a job because widths and edit counts run separately.

The text files record Chrome versions, TRACE cumulative microseconds
and COUNTS in [fixed-link order](../links/README.md#reproduce).
Run `python3 reduce.py` here to validate the matrix and regenerate
the tables.
