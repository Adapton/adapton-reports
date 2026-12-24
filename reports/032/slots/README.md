# Do fixed leaves need a name in the graph?

[Ranked timings and paired construction and session differences](results.md)

The [single-reader experiment](../leaves/README.md) gave each input a
private connection to a named thunk. The editor already knows the
position of every leaf it will ever edit. Can it allocate those slots
directly and keep the same edges, signaling and demand order?

## Results through batch 128

The same private scanning client, Slots, finished ahead of Incremental
in all eight session medians in Chrome and all eight in native OCaml.
It won 21 of 24 paired Chrome seeds and 23 of 24 native seeds. This
comparison uses one client across the entire matrix. The advantage
comes largely from construction. Slots won only 6 of 24 paired Chrome
seeds on repair time alone. Longer sessions could change the ranking.

### Chrome after js_of_ocaml

At width 512 with one edit per row, the indexed client fell from 46.40
ms with registered leaves (Bits) to 19.95 with private leaves (SlotBits).
Incremental took 28.55. SlotBits won both construction (3.90 versus
9.55) and repairs (5.70 versus 7.60). With eight edits per row SlotBits
still finished ahead, 36.10 versus 42.45, despite slower repairs
(18.00 versus 15.40). Stable batches cost 12.95 versus 9.15 ms.

The symbol control explains much of the gain. With one edit per row
at width 512, keeping unique symbols but bypassing registration reduced
median paired construction time by 6.80 ms. Dropping the per-leaf
symbol as well saved another 17.90 ms in the paired comparison.
[Symbol.nat](https://github.com/Adapton/adapton-ml/blob/0e4562ba8eb3ba06535d9db90940c04d3a6cd855/src/symbol.ml)
encodes the integer and computes a hash and level. The trial measures
that whole construction path. It does not isolate individual operations.

SlotBits beat Incremental on 22 of 24 paired Chrome sessions. The two
clients tied on separate medians at width 8 with eight edits per row.
Slots was faster there (6.95 versus 8.35 ms). The index helped most
at width 512 with one edit, where it cut Slots' 12.85 ms of repairs
to 5.70 ms.

### Native OCaml

At width 512 with one edit per row, SlotBits took 4.10 ms overall,
Slots 4.94 and Incremental 10.27. With eight edits, Slots took 8.06,
SlotBits 8.71 and Incremental 12.47. Incremental repaired those eight
edits per row in 2.96 ms across the session versus 4.54 for Slots.

## What to try next

Keep Slots as a baseline for private fixed regions. Extend the edit
horizon with the same controls and measure when faster repairs can
overcome the construction difference. Test direct signaling from each
leaf to its sole row edge separately. Keep ordinary names at boundaries
where other computations need to find, share or replace a leaf.

## What changes in the graph?

* **Direct** and **Bits** are the previous named controls. Both use the
  compact input connection and directly evaluate a signaled leaf's pure
  function. Direct scans the row. Bits finds signaled edges using
  30-bit groups and a summary.
* **Slots** and **SlotBits** make the corresponding leaf slots in an
  array during construction. Each slot still has its own identity,
  thunk, cache and reader storage. All use the same placeholder in the
  unused name field. The row roots stay registered. First demand still
  evaluates the leaves and builds the ordinary row edges.
* **Labelled** gives each private SlotBits leaf its original unique
  symbol without registering it. Compare Bits with Labelled to estimate
  the combined cost of installation, lookup and binding. Compare
  Labelled with SlotBits to estimate the additional cost of symbols.
  Timing differences can also include allocation and runtime effects.
* **Incremental** is the same flat Jane Street client. Each variable
  maps to a derived integer. The row observes the weighted sum over
  `I.all`. Physical and structural equality agree on these integers.

The private slots belong to one fixed graph with no external lookups
or rebinding of leaves. Each input has exactly one leaf reader, each
leaf has one row reader and the roots have no downstream readers.
History, graph copying and enumeration by name would need additional
support. The experiment changes benchmark code only. It measures
elapsed time and engine work. It supplies no heap measurements or
integrated Hazel results.

## What the editor does

The [shared driver](https://github.com/Adapton/adapton-ml/blob/0e4562ba8eb3ba06535d9db90940c04d3a6cd855/tools/report030/wide.ml)
demands all 16 weighted sums at opening and after each of 128 batches.
At position j, the contribution is the integer input divided by two,
rounded down, times 1 + (j mod 17). Each batch edits one or eight
positions per row, uniformly choosing one per equal-sized stratum.
For seed 17 and one edit per row at width 512, row zero first changes
position 320 from 970 to 971 and then position 408 from 254 to 255.
Both preserve the derived integer. Every eighth batch flips the next
bit instead, changing each edited derived value. Contributions can cancel.

## Validation and reproduction

Use the [generator](https://github.com/Adapton/adapton-ml/blob/0e4562ba8eb3ba06535d9db90940c04d3a6cd855/tools/report030/slots.py),
[slot allocation](https://github.com/Adapton/adapton-ml/blob/0e4562ba8eb3ba06535d9db90940c04d3a6cd855/tools/report030/private_slots.ml)
and [workflow](https://github.com/Adapton/adapton-ml/actions/runs/51473467176).
Run `opam exec -- python3 -u tools/report030/slots.py 512 1` for width
512 and one edit per row. Release builds use OCaml 5.4.1, Incremental
v0.17.0 and js_of_ocaml 6.4.1.

Separate runs check every answer against full recomputation, require
identical inputs, edits and answers across all clients and targets,
and compare each Adapton client's engine counters across targets.
All Adapton clients also check a same-value write, an unchanged derived
answer, two writes restoring a value before demand and later changes
on the same connection. Checks verify the saved integer and leaf
result, live targets and cleared signals. Private variants check the
registry size, the back-link from every leaf to its row edge and the
identity of the owning row. All ten engine counters other than puts
must agree with Direct. The private builds bypass named puts for leaves.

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
Each edited position signals one engine edge. The direct
input update and specialized body work fall outside engine counters.
Run `python3 reduce.py` here to check the matrix and regenerate the tables.
