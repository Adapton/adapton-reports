# What carries a scope repair beyond the edited chunk?

[Results by workload and build](results.md) · [Reducer](reduce.py) · [All four jobs](https://github.com/Adapton/adapton-ml/actions/runs/51386590654)

## What changed after JavaScript compilation?

For the original small scopes, every method rescanned the same slots
per seed. With eight names, moving from Values to Projected saved 2.40 ms
of the 11.75 ms spent on repairs in Chrome, versus 0.20 ms of 2.37 ms
natively. Tagged alone saved 1.85 ms in Chrome. Comparing regenerated
output arrays can be costly even when their consumer only needs to know
that a visit finished. Projected improved on Values for all three seeds at both widths in Chrome. Projected
spent 9.35 ms repairing and Incremental spent 6.25 ms. Projected still
finished the session earlier at 15.65 versus 20.20 ms. With one name
Incremental led on repairs and the complete session. These experiments
do not measure time inside the compiler or individual runtime functions.

For renames, the dominant cost was carrying a new binding beyond
its last possible reader. Both libraries benefited when given the same
last-use rule. Cumulative times below include the index scan and all
128 edits. Use separate comparisons within each width.

| Base names | Slots scanned before → after | Projected Adapton in Chrome (ms) | Incremental in Chrome (ms) |
|---|---:|---:|---:|
| 64 | 3,256,610 → 230,878 | 66.20 → 14.15 | 56.75 → 13.60 |
| 512 | 3,232,274 → 539,260 | 81.10 → 32.35 | 74.35 → 25.45 |

The native 64-name winner did not carry over. With trimming, Adapton
took 3.98 ms versus 4.48 ms natively, while Incremental led in Chrome.
At 512 names Incremental led in both builds. The same checker counts
leave the difference in runtime cost unresolved. These jobs cover time
and scan counts only. Measuring CPU time in equality checks, dependency
traversal and garbage collection separately would help explain the gap.

The wide schedule moves from earlier to later source positions. Late
edits have less program left to traverse. The final 32 edits therefore
cannot by themselves establish a warm-up effect. The 64-name setup was
retried after a dependency installation timeout before benchmarking.

## Contract

This is an isolated checker experiment. The reader demands the binding and
type of every use after each edit. It observes neither the outgoing scope
after the last chunk nor a history of writes to an intermediate array.
The editor can read current chunk results after the root demand settles.
Inspecting an arbitrary thunk before repair would not give that guarantee.

The [driver](https://github.com/Adapton/adapton-ml/blob/d373f6bf090644b0b0bd4d752cd450c6ba7681a8/tools/report030/scope_repair.py)
retains the [one- and eight-name checker](../scope.md), its input and edit
schedule and the existing Incremental adapters. Only the measurement harness
and untimed checks change. Each trace covers 50,000 positions in 97 K9
chunks (2 to 1,782 slots), an initial answer and 64 edit/undo pairs.
Encode a binding as its one-based position, positive for integer and negative for Boolean. Zero means
no binding at a use. Binding positions themselves return zero.

The [larger workloads](https://github.com/Adapton/adapton-ml/blob/d373f6bf090644b0b0bd4d752cd450c6ba7681a8/tools/report030/scope_vocabulary.ml)
are separate tests. They start with 64 or 512 base spellings bound to
integers. Remaining slots initially choose a uniform base name and bind
an integer or Boolean with probability one eighth. In each of 64 regions,
install a binder, a use of its base name and a use of a distinct extension
name. Every fourth region also attempts to place a use 1,536 slots later,
skipping conflicts and positions beyond the end. The generator uses
interned integer IDs. Parsing, string interning and changing chunk order
are outside this test.

* **Omit** removes the selected binder and restores it. The following
  base-name use falls back to an earlier binding.
* **Rename** gives the same binder an extension name and restores it.
  The following extension use changes from unbound to bound and back.
  The original name falls back as in the omission control. This cycles
  through 64 previously unbound spellings, one active at a time. Names
  already occur as uses. This does not test a stream of arbitrary new
  tokens or many simultaneously live extensions.

Both larger clients copy the incoming dense environment and apply the same
checker. The vector grows to fit a newly bound ID. Incremental uses a
structural cutoff on the outgoing environment. Its output is an observed
tree of arrays. The 1 and 8 cases use the older scalar and per-name peer
graphs. Do not attribute different timings across those drivers solely to
vocabulary size.

## Variants

* **Values** uses the [fixed graph](https://github.com/Adapton/adapton-ml/blob/d373f6bf090644b0b0bd4d752cd450c6ba7681a8/tools/report030/scope_fixed.ml)
  and writes one result array per chunk. A local write can compare a long
  prefix with the previous output before detecting a difference.
* **Tagged** puts the edited position before the array in the output cell.
  This can reject equality immediately on direct edits. If the tag agrees
  the engine still compares the arrays. The graph and checker are unchanged.
  The cell is private. A different tag may cause an extra signal even if
  answers match. The contrast also changes the cell representation and
  therefore does not time the comparison primitive alone.
* **Projected** [returns a completion field and the array](https://github.com/Adapton/adapton-ml/blob/d373f6bf090644b0b0bd4d752cd450c6ba7681a8/tools/report030/scope_projection.ml).
  The parent forces just the unit field. It still orders traversal. Reads
  of the preceding environment continue to track actual binding values.
  The editor inspects the settled results using retained handles. This
  eliminates a destination cell per chunk and changes the result interface.
* **Last use** additionally scans the program during opening to index the
  last syntactic use of each extension name. At chunk exit discard trailing
  extension slots with no possible later reader. Both **Projected** and
  **Incremental** use the same rule. No edit schedule is consulted.
  Base spellings stay present. This rule depends on fixed use sites.
  Adding or moving a use requires updating the index and invalidating the
  affected summaries, or rebuilding. A client exporting its final scope
  cannot silently drop a binding.

## Checks and measurement

Check each result at each position against a whole-program scan in a separate
pass. The wide oracle tracks binding positions in a hash table, independent
of the dense vector and last-use rule. Seed 17 first edits and then restores slot 46872 at one name, 27954 at eight, 494 at 64 and 584 at 512 (zero-based). Require identical programs, chunk
starts and edit schedules to native Fresh and equal checker counts across
builds for each method and seed. Fresh is a correctness reference only.
Work counts measure calls to the chunk checker and input slots scanned
after opening. They exclude structural comparisons and dependency checks.

Use seeds 17, 42 and 73. Each width runs on its own Linux runner. Use
OCaml 5.4.1, Incremental v0.17.0, js_of_ocaml 6.4.1, Mtime 2.2.0 and
Playwright 1.55.0 with release builds and Chrome 159.0.8154.58. Every method occupies each run
position once per seed. Alternate native processes and fresh Chrome pages.
The timer includes graph construction, first answer, edits and demands,
with required stabilization. Input generation and oracle scans are outside
timing. Native uses a monotonic clock and Chrome uses performance.now.
Each repetition includes its own JIT and GC costs. Treat small differences
as descriptive. A warm editor may behave differently.

For each interval subtract cumulative readings within each run, take the
median across rotations for a seed, then the median across seeds. Never
sum the phase medians to obtain the session median. Each time row contains
width, edit kind, seed, rotation, target, method and 129 cumulative readings
in microseconds. Work rows contain width, edit kind, seed, method, chunks
and slots. Raw data by base vocabulary size
[1](1.json), [8](8.json), [64](64.json), [512](512.json).

Run in the pinned implementation with the dependencies above, then import
the logs in this directory.

```sh
for width in 1 8 64 512
do
  opam exec -- python3 -u tools/report030/scope_repair.py "$width" >"/tmp/scope-$width.log"
done
```

```sh
for width in 1 8 64 512
do
  python3 reduce.py "$width" "/tmp/scope-$width.log"
done
python3 reduce.py
```
