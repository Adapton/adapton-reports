# Fixed connections in the scope checker

[Session rankings, paired repair changes and work counts](results.md)

## What paid off?

Fixed trace replay is the most consistent step across targets. Compared
with resolving slots alone, replay reduced paired repair time in five
of six Chrome workloads and all six native workloads. Specializing
signaling as well helped distant reads in Chrome but gave back some of
those savings natively. Keep the two techniques independently selectable.

### Chrome after js_of_ocaml

Median cumulative milliseconds through edit 128, including opening.
Lower is better. Each row uses a separate runner. Compare within rows.

| Workload | Equality | Bound | Fixed | Direct | Incremental | Incremental typed |
|---|---:|---:|---:|---:|---:|---:|
| Lazy, near | 27.55 | 27.55 | 25.25 | 27.00 | 26.60 | 23.00 |
| Lazy, far | 43.35 | 43.70 | 40.00 | 38.70 | 41.30 | 37.55 |
| Lazy, uses | 28.15 | 27.20 | 27.20 | 27.25 | 26.10 | 24.45 |
| Plain, near | 39.90 | 36.95 | 37.50 | 38.35 | 35.00 | 33.20 |
| Plain, far | 39.15 | 39.85 | 37.10 | 35.80 | 35.60 | 33.10 |
| Plain, uses | 12.95 | 12.25 | 13.05 | 11.95 | 13.40 | 12.25 |

Direct reduced paired repair time against Equality by 0.65–4.95 ms
across the six jobs. The median paired saving was positive for 17 of 18
workload and seed combinations. For lazy distant reads, all four Adapton
builds recorded the same work, with medians of 2,153 reevaluations and
11,078 readers scanned. The improvement came with unchanged logical work.
The timing experiment cannot separate cheaper operations from generated
code layout and runtime effects.

Typed Incremental had the lowest repair median throughout. Its session
also finished first in five rows. On plain use-only edits, Direct's
11.95 ms edged out 12.25 ms. It opened in 4.50 versus 5.65 ms and spent
7.30 versus 6.35 ms repairing. Direct led on only one of three seeds
when comparing within rotations. Treat this as a close result. The
separate session medians and paired seed comparisons can disagree.

### Native OCaml

Fixed was the fastest Adapton variant in all six native session medians,
within 5% of typed Incremental throughout. It also stayed within 13% in
Chrome. These bounds use one variant across the six workloads. For lazy
distant edits, Direct added 1.30 ms of paired native repair time over
Fixed while saving 1.65 ms in Chrome. Native timing alone would give
poor guidance on whether to specialize signaling for a browser editor.

## What can stay fixed?

Moving a use changes the binding it sees. In this checker each chunk still
reads its own source and the incoming environment, publishes the next
environment and visits the same children in the same order. That gives
us a place to try the [Report 031 idea](../../031/index.html#resolved).
The general engine already follows resolved targets during trace repair.
Binding saves lookups when executing the body again and submitting edits.

Each step keeps the two [equality optimizations](../equality/README.md).
The editor detects net changes before versioning inputs. Each writer checks
integer arrays exactly and reuses the outgoing version and value on equality.

1. **Equality** runs that client against the ordinary engine in the same
   build layout as the specializations.
2. **Bound** resolves source, environment and child slots during setup.
   Reads, writes and demands use those slots while checking the graph and
   naming space. Opening pays for binding.
3. **Fixed** also reuses the original edge array in place. Each access
   reactivates the next pending edge. A changed target, extra access or
   missing access fails the trial. This skips searching for reusable edges,
   pushing them onto the trace buffer and checking the rebuilt sequence.
4. **Direct** also follows the one downstream reader that can require a
   signal, then the unique parent chain. It still examines live readers,
   checks their observations and stops at an already signaled edge.
5. **Incremental** observes the same answer tree as the previous trial
   with a structural environment cutoff. **Incremental typed** uses the
   same integer-array equality function as the Adapton clients.

These generated builds are specific to a single root and graph, immutable
chunk values, one environment writer per boundary and fixed dependencies.
A production implementation would need to reject or rebuild changing
regions before using these paths. The experiment changes no installed
engine, public API or history definition.

## What the jobs check

We repeat the [moving-use diagnostic](../dynamic/README.md) on 50,000
stable positions, 512 base names, 16 extension names and 97 K9 chunks.
For seed 17 in the distant trace, edit 1 binds name 512 at slot 6440.
Edit 2 reads it at 27160. Nearby and distant traces change bindings
and reads. Uses changes only reads. Plain carries the environment
forward. Lazy [defers shrinking](../lazy/README.md) until a binding edit.
Each edit ends with a root demand and all answers ready.

The untimed pass checks every answer against a flat resolver at opening
and after each of 128 edits. The driver compares source, chunk cuts, edits
and checker work across all six clients and both targets. In Performance
mode it also requires identical Adapton counters after each demand. Timed
runs disable counters. They include graph and editor construction,
edit submission and demand. They exclude generating the source, flattening
answers and checking them. This diagnostic measures elapsed time and work.
It does not test retained space, Fresh, source shifts or integrated Hazel.

## Reproduce

Use the [generator](https://github.com/Adapton/adapton-ml/blob/8d031ddf3f614449a2cb20e6c5b0117ebd0f8d27/tools/report030/scope_links.py)
and [workflow run](https://github.com/Adapton/adapton-ml/actions/runs/51436621503).
Run `opam exec -- python3 -u tools/report030/scope_links.py 512 far lazy`
with near, far or uses and plain or lazy. Release builds use OCaml 5.4.1,
js_of_ocaml 6.4.1 and Incremental v0.17.0. Each job rotates six clients
through all starting positions for seeds 17, 42 and 73, alternating target
order. Each timing starts a new Chrome page or native process. Compare
within jobs. Small differences can reflect noise.

Run `python3 reduce.py` here. TRACE records cumulative microseconds from
performance.now or Mtime. WORK records chunks and slots checked per demand.
COUNTS records puts, gets, forces, misses, reevaluations, edge signals,
edge alignments, aligned repairs, repair checks, readers scanned and reuses.
