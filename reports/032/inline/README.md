# Spatial inlining for fixed scope traces

[Rankings, repair differences and engine counts](results.md)

## Keep Fixed for now

The two flat layouts reduced modeled storage, but the work of locating
fields usually outweighed the time saved. Fixed gave the fastest Adapton
session in five of six Chrome workloads and all six native workloads.
The four builds matched on every recorded engine counter at each demand.

### Chrome after js_of_ocaml

Median cumulative ms at edit 128, including opening. Lower is better.
Compare clients within a row because the jobs used separate runners.

| Workload | Fixed | Boxed | Inline | Masks | Incremental | Incremental typed |
|---|---:|---:|---:|---:|---:|---:|
| Lazy, near | 25.25 | 26.35 | 26.10 | 25.75 | 25.50 | 21.35 |
| Lazy, far | 41.55 | 44.35 | 44.20 | 44.75 | 39.35 | 37.55 |
| Lazy, uses | 25.95 | 30.15 | 29.80 | 26.75 | 25.25 | 22.60 |
| Plain, near | 31.55 | 33.90 | 33.85 | 32.10 | 28.10 | 27.45 |
| Plain, far | 38.35 | 42.85 | 40.45 | 36.55 | 36.15 | 32.65 |
| Plain, uses | 15.50 | 17.50 | 16.30 | 16.15 | 16.80 | 14.80 |

Inline lowered the session median relative to Boxed in all six jobs,
sometimes by very little. The paired repair measurements help explain
why that was insufficient. Moving from Fixed to Boxed cost 1.25–4.80 ms
across repairs. Folding those fields into the owner saved 0.25–1.00 ms
against Boxed. These changes include the cost of generated accessors.
The experiment cannot isolate cache effects or attribute the difference
to a particular JavaScript runtime operation.

The exception was Masks on plain distant reads. Its session finished
1.80 ms sooner than Fixed, but the median paired repair saving was only
0.10 ms. Across seeds 17, 42 and 73 the paired session differences were
+2.10, −0.65 and −0.10 ms. Separate medians need not give the same
difference as paired runs. With lazy trimming on distant reads, Masks
lost to Fixed on all three seeds.

Typed Incremental had the lowest Chrome session median in all six rows.
Fixed took about 5–18% longer. The most useful next trial would keep
Fixed's direct edge references and add a dirty summary per thunk. That
would test cheaper dirty checks separately from indexed field access.
It would need to account for pending edges and signals arriving during
nested repairs.

### Native OCaml

Fixed finished within 6% of typed Incremental in all six jobs. The
plain use-only session was essentially tied at 5.56 versus 5.57 ms.
Masks increased paired repair time over Fixed by 0.18–1.29 ms.
The native trials also give little reason to adopt the indexed layout.

## What moves into the trace?

We keep [Fixed](../links/README.md) as the reference, including resolved
slots, ordered replay, the original signaling algorithm and both
[equality optimizations](../equality/README.md). The graph shape stays
fixed even as a read changes which binding it observes. The editor
still demands one root after every edit. A chunk has up to two child
demands, two reads and one write.

* **Fixed** stores references to separate edge records in an ordered array.
* **Boxed** gives each trace a number and each edge a position within that
  trace. Reverse readers use integer handles. An owner holds the source,
  width and five references to separate records. This control introduces
  the lookup and capacity costs before inlining.
* **Inline** moves those records' fields into the owner. Compare Inline
  with Boxed to isolate the layout change, and with Fixed to judge the
  complete implementation. Action payloads and application arrays remain
  separate. Each access still selects a position.
* **Masks** also packs live and signaled flags into two integers. Testing
  whether any live edge is signaled takes a bitwise intersection instead
  of walking the edges. Checking an individual edge still takes a mask
  operation.
* **Incremental** uses structural comparison on outgoing environments.
  **Incremental typed** uses the same exact integer-array comparison as
  Adapton. Both observe the same answers.

### Modeled storage for edge records and trace containers

There are 97 chunks and 96 child links. This gives 387 live edges in
485 reserved positions for the three indexed layouts. The counts below
use one native OCaml word per field or array entry and one header word
per block. They include the 98-entry owner table where applicable.

| Layout | Calculation | Words |
|---|---|---:|
| Fixed | 387 × 8 for edges plus 387 entries and 97 array headers | 3,580 |
| Boxed | 97 × (8 + 5 × 7) plus 99 | 4,270 |
| Inline | 97 × (3 + 5 × 6) plus 99 | 3,300 |
| Masks | 97 × (5 + 5 × 4) plus 99 | 2,524 |

This narrow model excludes global sentinels, scratch buffers, reverse
reader arrays, payloads and the rest of the graph. It cannot predict
total heap use, allocation traffic or JavaScript object sizes.

## Workload and reproduction

We replay the [fixed-link diagnostic](../links/README.md) on 50,000
stable positions with 512 base names and K9 chunks. On seed 17 in the
distant trace the first edit binds name 512 at position 6440 and the
second reads it at 27160. Near and far change bindings and reads.
Uses changes only reads. Plain carries bindings forward. Lazy defers
shrinking until a binding changes. Source positions never shift. This
isolated experiment does not run Hazel or Fresh.

The [generator](https://github.com/Adapton/adapton-ml/blob/434151b256b4bb183e38c3fc6e9f0167e01faa46/tools/report030/scope_inline.py)
specializes disposable builds for one fixed graph. Scratch and history
are outside this experiment. No installed engine changes. Reproduce the
[jobs](https://github.com/Adapton/adapton-ml/actions/runs/51450488447)
with `opam exec -- python3 -u tools/report030/scope_inline.py 512 far lazy`,
substituting near, far or uses and plain or lazy. OCaml 5.4.1, js_of_ocaml
6.4.1 and Incremental v0.17.0 use the release profile.

The untimed pass checks every answer against a flat resolver at opening
and after all 128 individual edits. It requires identical source, cuts,
edits and checker work across clients and targets, plus identical counts
for all eleven Adapton diagnostics per demand. Timing disables counters.
It charges setup, edits and demands, excluding source generation, answer
flattening and validation. Each job uses fresh Chrome pages or native
processes with alternating target order and six client rotations on
each of seeds 17, 42 and 73. Compare within a job.

Run `python3 ../links/reduce.py --inline` here to validate coverage and
regenerate the tables. The text files retain the browser version, TRACE
cumulative microseconds, WORK chunk and slot counts and COUNTS engine
diagnostics in the [previous order](../links/README.md#reproduce).
