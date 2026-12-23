# Can exact change detection narrow the scope repair gap?

[Ranked session times and paired repair changes](results.md)

## Which change should an editor keep?

Use exact source changes first. They saved 1.05–4.55 ms of paired repair
time in Chrome in all six comparisons. Reusing equal environments made
the combined Adapton client fastest among Adapton variants in all three
lazy workloads, but added cost on the plain distant trace. Incremental
also benefited from typed equality. Its typed cutoff gave the lowest
median cumulative time in every Chrome and native comparison.

### Chrome after js_of_ocaml

Cumulative milliseconds at edit 128, including opening. Lower is better.
Each row runs on its own runner. Compare across a row.

| Policy and edits | Adapton | Input | Env | Both | Incremental | Incremental typed |
|---|---:|---:|---:|---:|---:|---:|
| Lazy, near | 34.60 | 33.00 | 30.90 | 28.50 | 27.00 | 23.90 |
| Lazy, far | 57.90 | 58.75 | 55.90 | 50.70 | 48.75 | 47.00 |
| Lazy, uses | 43.45 | 41.80 | 41.95 | 37.85 | 36.95 | 32.65 |
| Plain, near | 34.25 | 32.70 | 34.60 | 32.50 | 29.50 | 27.70 |
| Plain, far | 52.95 | 47.65 | 53.55 | 51.35 | 44.30 | 41.75 |
| Plain, uses | 22.95 | 20.60 | 23.60 | 16.85 | 18.65 | 16.10 |

Both changes together shortened the Adapton session by 3–27% across
these traces. The combined client took 5–23% longer than typed
Incremental. On plain use-only edits, it finished ahead of the
original Incremental client but behind the typed one. Comparisons against
only the original cutoff would give a different impression.

On the plain distant trace, input alone saved 4.55 ms of paired repair
time. Both changes together cost 0.25 ms more than stock by that measure.
Paired differences are computed inside each rotation before aggregation.
They can have a different sign from differences between separate medians.
The extra array scan and version bookkeeping may cost more than they save
when propagation is long. This experiment does not separate those costs.

### Native OCaml

With both changes Adapton stayed within 8% of typed Incremental on every
trace. The closest session was plain use-only at 6.76 versus 6.73 ms.
On lazy nearby edits the times were 15.50 versus 15.13 ms. Native results
alone understate the gap for the browser target. The previous study's
10% Chrome observation used a different second optimization and a generic
Incremental cutoff. It does not transfer to this comparison.

## What changes

The [repair probes](../costs/README.md) found that Adapton could compare
a changed input three times. Here the editor has to establish whether it
really changed. All Adapton clients use the original projected result.
No engine code changes.

* **Input** keeps the last write per position in each small batch, discards
  writes that restore the original value, and checks the final chunk limit.
  Immutable chunks are copied only for actual edits. Each changed source
  gets a new leading version so the engine can stop comparing immediately.
  No-op and canceled edits must send nothing, including no binding flush.
* **Env** compares outgoing integer arrays by length and contents. A writer
  reuses the previous pair of version and array on equality. Otherwise it
  advances the version and publishes the new array. This retains an exact
  structural cutoff. Timing includes maintaining the previous pair per
  boundary. This client assumes one writer per boundary, immutable outputs
  and a demand after each batch.
* **Both** combines those changes. **Incremental typed** uses the same
  integer-array equality function as its cutoff. The original Incremental
  line uses structural comparison. Both receive the same actual edits.
  All six clients use the same checker.

## Workload and verification

This diagnostic reuses the [moving-use workload](../dynamic/README.md)
and [lazy policy](../lazy/README.md). There are 50,000 fixed positions,
512 base names, 16 extension names and 97 chunks of 2–1,782 slots at K9.
In the distant trace for seed 17, position 6440 becomes a binding for
name 512, then position 27160 becomes a use of it. Each edit demands the
root with every answer ready. Near and far change both bindings and reads.
Uses keeps bindings stable. Plain carries the environment forward. Lazy
defers shrinking until a binding changes. Neither policy shifts positions.

Before timing, each target and client checks all answers against a flat
resolver at opening and after every edit. The driver checks the source,
chunk boundaries, edit sequence and checker work for exact agreement.
Separate checks cover canceled writes, unchanged writes, unequal lengths
and a changed final element. The timed streams do not introduce extra
no-ops. This isolates scope maintenance. It does not measure space, fresh
recomputation or integrated Hazel performance.

## Reproduce

Use the [pinned benchmark](https://github.com/Adapton/adapton-ml/tree/699a2d74b8709e41ea1c2847e0d23e8db3eac6ce/tools/report030)
and [six jobs](https://github.com/Adapton/adapton-ml/actions/runs/51429848642).
Run `opam exec -- python3 -u tools/report030/scope_equality.py 512 far lazy`
with near, far or uses and plain or lazy. The release build uses OCaml
5.4.1, js_of_ocaml 6.4.1 and Incremental v0.17.0. Each timing starts a
new native process or headless Chrome page. The driver rotates the six
clients, alternates target order and uses seeds 17, 42 and 73. Compare
within a job. Preparation of the graph and editor is timed. Source
generation, validation and flattening the answer are outside timing.

The text files retain browser versions, WORK pairs of chunks and slots
checked per demand and TRACE cumulative microseconds from Mtime or
performance.now(). Run `python3 reduce.py` here to check coverage and
regenerate the tables.
