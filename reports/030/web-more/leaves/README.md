# Should each chunk remember its reversal?

[Workflow](https://github.com/Adapton/adapton-ml/actions/runs/51576757902) ·
[Driver](https://github.com/Adapton/adapton-ml/blob/7c9f73a2e82bb338782a7d49e4e5f77cb5073e91/tools/report030/browser_reversal_leaves.py) ·
[Eager reduction](https://github.com/Adapton/adapton-ml/blob/7c9f73a2e82bb338782a7d49e4e5f77cb5073e91/tools/report030/polished/eager.ml)

This is a client experiment on the [same level tree](../topology/README.md).
It does not regrade reversal against Fresh. Each of 50,000 occurrences has
a positional symbol and a generated value. K10 boundaries give 54 chunks.
The seeded shuffle selects 64 distinct positions. For seed 12345, remove
position 11351, demand, restore it, demand, then repeat at 31566.
The editor records an omission by index and leaves the original array intact.
The input shape is fixed. Every demand supplies the full reversed structure.

Adapton gaps memoizes each internal gap. Adapton leaves also memoizes
the chunk computation by symbol, passing the current block as an argument.
Both write the mirrored tree eagerly. Incremental maps each watched chunk
and combines the results with map2 using the same splits. It returns an
immutable tree. The independent check inspects all items, chunk identities
and lengths after each operation. It also asserts one reversal per edit in
the leaf client and checks the initial graph size. The extra thunks increase
the opening node count from 267 to 321. The earlier gap-only replay counted
680 reversals across 384 edits on these schedules.

## Measurements

Use OCaml 5.4.1, Incremental v0.17.0 and js_of_ocaml 6.4.1 in the linked
workflow. Run the driver with no arguments. Keep Chrome, CHECK, WEB,
NATIVE_CHECK, NATIVE and SPACE lines from reversal.log in samples.txt.
Run `python3 reduce.py` here, then in the parent directory.

Time includes chunk construction, the first answer, edit submission and
demand. Input generation and validation are separate. Take the median of
six cyclic rotations for each seed, then the median across seeds 12345–12347.
Subtract opening within each run before reducing repairs. The time traces
store nanoseconds converted from the clock. Display units are milliseconds.

Space runs retain the raw input and edit schedule at baseline, then the
index, chunks, editor, inspector and demand closures with the current answer.
Report absolute post-collection heap totals in both backends. Chrome
baselines clustered near 10.94 and 13.77 MB. The larger reading exceeds
the opening heap, so subtracting it would give misleading negative values.
The totals include common runtime and input costs. They cannot isolate
graph size or establish peak memory or process size. Chrome uses Runtime.getHeapUsage after explicit collection.
A separate 4096-byte interval V8 sampling pass includes collected objects.
The sum of sampled sizes estimates allocation, including some runtime costs.
Take the median of three fresh pages per seed for each Chrome space measure.
Native uses one process per seed with Gc.stat live words and Gc.allocated_bytes.
Use the median across seeds in each backend. SPACE records seed, method,
native [baseline, opening, final, allocated at opening, allocated at end],
three Chrome [baseline, opening, final] triples and three allocation estimates
in bytes. Compare within a backend. No Hazel application code runs here.
