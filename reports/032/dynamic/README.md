# What happens when the last use moves?

The [previous scope trial](../repair/README.md) changed bindings while uses stayed fixed.
An editor also needs to recover a binding it stopped carrying when a new use appears farther down the file.

[Session rankings and repair costs by operation](results.md)

## Where trimming pays

Across both widths and both targets, each library did best with indexing for
nearby uses and plain propagation for distant or use-only edits. Maintaining
the index beat rebuilding it in every median session. For both plain and
indexed clients, Incremental finished sooner than Adapton on every seed
after taking the median over rotations.

At 512 base names in Chrome, the index cut Adapton's cumulative time through
edit 128 from 53.65 to 44.05 ms with nearby uses. Incremental went from
46.80 to 35.50 ms. Both indexed clients rescanned 604,464 slots, down from
1,272,886. Adapton spent 35.15 ms on repairs against Incremental's 26.55 ms.
Native indexed sessions were closer at 20.49 and 19.14 ms respectively.
Equal checker counts leave the timing gap unexplained. These measurements
cannot separate graph scheduling, comparison, publication and runtime costs.

The binding edits explain why distance matters. In the nearby Chrome trial,
Adapton's 32 binding edits fell from 39.45 to 14.90 ms in aggregate.
Moves rose from 3.50 to 4.70 ms. In the distant trial, binding edits still
fell from 44.20 to 13.20 ms, but moves rose from 4.35 to 24.35 ms and
additions and removals also became more expensive. The indexed session
took 79.15 ms against 58.75 ms plain. The index saved a reverse scan but
could not avoid repairing newly affected boundaries.

With stable bindings and distant reads, plain propagation already stops
when the edited chunk returns the same environment. At 512 names, changing
the limits raised checker rescans from 154,810 to 1,714,890. In Chrome,
Adapton rose from 25.10 to 69.70 ms and Incremental from 18.70 to 61.80 ms.
Use plain propagation as the control for an editor. A useful next trial
would keep a conservative upper bound after deletion and shrink it only
occasionally. A newly distant read must still expand the bound before demand.

## How the editor keeps the answer current

Imagine a binding in chunk 1 whose last use is in chunk 3. Its value can disappear
from the environment leaving chunk 3. Move the use to chunk 7 and the editor must
reconsider the outputs of chunks 3 through 6. Updating only the two chunks that
contain the move can leave the new use unresolved.

Both libraries run the same checker with three policies.

* **Plain** carries the full dense environment forward.
* **Rebuild** scans the program backwards after each edit. At each chunk exit
  it keeps the base vocabulary plus enough array slots for the highest numbered
  extension name read in any later chunk.
* **Index** maintains ordered use positions per extension name and an ordered set
  of downstream names at each boundary. It batches both ends of a move, updates
  only boundaries between the old and new final chunks, and sends changed limits
  and edited chunks before the next demand. With no uses, the name crosses zero
  boundaries. Moving a nonfinal use without changing the final chunk leaves the
  limits alone.

The limit is conservative. It counts unbound reads, ignores shadowing and can
retain unused lower slots. The checker resolves all local uses before trimming.
A long move can touch many boundaries even if a higher name masks the change.
Only a changed maximum requires publishing a new limit at an otherwise unchanged
boundary. The editor gets no advance knowledge of future reads.

## Workloads and controls

Each trace has 50,000 stable positions, K9 chunks, 64 or 512 base names and 16
extension names. Each of 16 rounds restores the source in eight edits. Every
fourth round also has a persistent nearby read.

* **Near and far** rename a base binding to an extension name, add a final use,
  add and remove an earlier use, move the final use closer and back, remove it,
  then restore the binding. The final use starts 512–2,047 positions away in
  near and at least 16,666 away in far. Each operation category has 32 edits.
* **Uses** keeps the extension bindings in place. Each round adds a nearby use,
  a distant use and an earlier use, removes the earlier use, moves the distant
  use closer and back, then removes the distant and nearby uses. This gives
  48 additions, 48 removals and 32 moves.

Adapton projects completion and retains answers on settled thunks. Jane Street
Incremental observes a tree of answers and compares outgoing environments
structurally. Before timing, a flat reference resolver checks every answer at
opening and after every edit. The driver also checks source data, chunk cuts,
edits and checker counts across targets. It checks the limits by a reverse scan
and the indexed last positions against the current source. The timer covers
editor and graph setup, copying touched chunks, maintaining limits and demanding
the answer. It excludes generating the trace, validating and flattening answers.

These are isolated scope tests for a browser target relevant to Hazel. Blank
slots model addition and deletion. No text shifts or chunk rebalancing occur.
This experiment measures elapsed time and checker work. It does not measure
retained space, an integrated editor or unbounded vocabulary growth.

## Reproduce

Use the [pinned driver](https://github.com/Adapton/adapton-ml/tree/8ba4b14794da3c44c3c232bbb2bee4ec4c3a19dc/tools/report030)
and [workflow](https://github.com/Adapton/adapton-ml/blob/8ba4b14794da3c44c3c232bbb2bee4ec4c3a19dc/.github/workflows/scope_dynamic.yml).
Run `opam exec -- python3 -u tools/report030/scope_dynamic.py 64 near` with
the chosen width and workload. OCaml 5.4.1, Incremental v0.17.0 and js_of_ocaml
6.4.1 use the release profile. Each workload and width has its own Linux runner.
Compare clients within a job. Each timing starts a fresh native process or
headless Chrome page. The harness rotates six clients through all starting
positions and alternates the order of targets.

The text files retain Chrome versions, check summaries, WORK and TRACE records
from the [run](https://github.com/Adapton/adapton-ml/actions/runs/51416442763).
WORK lists pairs of chunks and slots checked per demand. TRACE lists cumulative
microseconds from Mtime or performance.now(). Run `python3 reduce.py` here.
It validates coverage and equal checker work within each policy group. It sums
per-operation deltas within each run, then takes the median across rotations
for each seed and the median across seeds 17, 42 and 73. Small differences
should be treated cautiously.
