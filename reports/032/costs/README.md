# Where does scope repair spend time?

[Session times, paired repair differences, exclusive timings and call counts](results.md)

## Change the comparison first

Putting a version first on changed inputs saved 2.10–5.10 ms of repair
time in Chrome after js_of_ocaml and 0.29–0.83 ms natively across six
paired comparisons. The median difference favored versioning for all
three seeds in each comparison, although one Chrome seed saved only
0.05 ms. Moving answers to side storage alone ranged from a 0.65 ms
saving to a 0.30 ms increase in Chrome. Keep the projected result
until there is a stronger reason to change how readers observe it.

### Chrome after js_of_ocaml

Cumulative ms through edit 128, including opening. Compare across each row.
The repair savings above use differences within rotations, so they need
not equal differences between these session medians.

| Policy and edits | Stock | Version | Side | Both | Incremental |
|---|---:|---:|---:|---:|---:|
| Lazy, near | 33.35 | 29.35 | 33.50 | 28.45 | 27.50 |
| Lazy, far | 48.45 | 43.70 | 46.55 | 40.65 | 39.25 |
| Lazy, uses | 34.15 | 30.25 | 31.10 | 29.55 | 27.10 |
| Plain, near | 51.40 | 50.00 | 52.10 | 45.85 | 46.05 |
| Plain, far | 42.00 | 40.90 | 42.65 | 39.95 | 36.80 |
| Plain, uses | 14.45 | 11.95 | 14.75 | 11.45 | 11.00 |

With both changes the Chrome session was within 10% of Incremental in
every row. Treat the 0.20 ms lead on plain nearby edits as a close result.
Incremental had the lowest median repair time throughout. On native OCaml
the combined session was within 5% of Incremental in each row.

### Why a version helps

Each source write encountered three structural input comparisons in this
trace. The engine compares the replacement to the installed input, checks
what its reader saw during signaling, and checks that observation again
during repair. A source triple puts the chunk body before the limit.
Even one changed slot can require walking a long shared prefix of entries.
A serial lets these comparisons stop at the first field. It leaves the
checker work and the structural cutoff on outgoing environments intact.

For distant reads with lazy trimming the median was 1,804 source writes
and 5,412 input comparisons. Exclusive readings for the stock algorithm
in the diagnostic build give the following breakdown across all repairs.

| Work | Chrome ms | Native ms |
|---|---:|---:|
| Graph traversal and remaining demand work | 5.90 | 1.14 |
| Input equality | 4.50 | 0.67 |
| Environment equality | 4.45 | 0.81 |
| Signaling | 3.05 | 0.54 |
| Source installation | 1.50 | 0.25 |
| Environment publication | 1.80 | 0.47 |
| Thunk completion | 1.40 | 0.26 |
| Checker | 23.15 | 23.64 |
| Editor and sampling | 3.10 | 1.15 |

Instrumentation raised Chrome repair time from 42.10 to 48.05 ms and
native repair time from 26.91 to 28.79 ms. The table guides priorities.
The version experiment independently tests the input comparison cost.
To investigate the remainder, try an exact typed integer-array comparison
for outgoing environments. A version on every outgoing array would prevent
unchanged contents from stopping propagation.

## What the probes measure

We replayed the [lazy trimming study](../lazy/README.md) with 512 base names,
50,000 fixed slots and 128 edits. Each job compares six builds on the same
machine. Plain carries bindings forward. Lazy expands limits immediately
and defers decreases until the next binding edit. Near and far change
bindings and uses. Uses changes only reads. This is an isolated checker,
without Hazel integration or shifts in source positions.

### Uninstrumented comparisons

* **Adapton** runs the projected completion client from the previous study.
* **Version** puts a fresh serial before each changed input. Structural
  comparison stops at the serial instead of walking the old and new input
  triples. A separate verification run asserts that every sent input really
  differs. This shortcut requires a reliable change indication. Giving a
  fresh serial to a no-op can cause unnecessary repair.
* **Side** writes the same answer array into a private slot per chunk and
  returns unit. Parents use ordinary force. This changes both answer storage
  and projection, so its difference measures the combination. Only read
  slots after a successful root demand. A mutable side channel is unsuitable
  for other incremental readers that need a dependency on the answer.
* **Both** applies the two changes together.
* **Incremental** observes the answer tree with a structural environment
  cutoff. It uses the same editor and checker.

The driver checks all 50,000 answers against a flat resolver after opening
and every edit. It compares inputs, edits, chunk boundaries and per-demand
checker work across all clients and both targets outside timed runs.

### Instrumented Adapton

The sixth build inserts nested clocks into a generated copy of the stock
engine. One bucket runs at a time. The meter resets after opening.

| Bucket | Work included |
|---|---|
| Editor | Editing chunks, maintaining the index, driver and sampling outside demand and engine calls |
| Graph | Root demand, force and trace traversal, repairing edges, frame setup, reads, projections and remaining client glue |
| Input equality | Structural comparisons of source triples, including checks inside signaling and repair |
| Env equality | Other structural comparisons, which are dense environments in this client |
| Signal | Reader discovery, reverse traversal and marking, excluding structural comparison |
| Poke | Installing an edited source, excluding signaling and structural comparison |
| Put | Publishing an outgoing environment and recording its edge, excluding signaling and structural comparison |
| Finish | Finishing a thunk after its body returns, including trace reuse, caching the result and updating its demand edge |
| Checker | Copying and trimming the environment, resolving uses and constructing the answer array |

Physical equality hits stay in the calling bucket. Counts for Signal are
calls to the signaling routine, including early exits. The Graph residual
includes more than traversal alone. Finish excludes answer construction.
These are costs within Adapton. Subtracting them from the gap to Incremental
would assume the peer does none of the corresponding work.

Clock calls, code layout, JIT compilation and garbage collection can shift
these readings. Chrome's clock can round short events to zero. Use the
uninstrumented trials for speed claims and the measured build to identify
where to investigate. Reported times include all repairs, with no warmup
discarded. The test does not measure space.

## Reproduce

Use the [pinned generator](https://github.com/Adapton/adapton-ml/blob/2357e0640f82e8403ba9494efb7bb085c41ab7d8/tools/report030/repair_cost.py)
and [workflow run](https://github.com/Adapton/adapton-ml/actions/runs/51424538584).
Run `opam exec -- python3 -u tools/report030/repair_cost.py 512 far lazy`
for near, far or uses with plain or lazy. Each release build uses OCaml 5.4.1
and Incremental v0.17.0. Chrome runs js_of_ocaml 6.4.1. The driver rotates
all six clients through each starting position, alternates target order,
and starts a new process or browser page for every timing.

Run `python3 reduce.py` here. WORK contains per-demand chunks and slots checked.
TRACE contains cumulative microseconds measured with performance.now or Mtime.
Profile records append exclusive microseconds and entry counts in the table
order, followed in the counts array by physical hits. Editor is the default
bucket with zero explicit entries. Seeds are 17, 42 and 73.
