# Report 012 · Merge-sort crossover explorer

> **Before reuse for polish** — Separate full and prefix demand, count the first answer and keep actual removals distinct from undo. Sampled totals only locate checkpoint wins. See the [workload guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md).

Rebuild from the repository root with Python 3.12.

```sh
python3 tools/ms12/report.py
python3 tools/make_report_site.py _site
```

The report is self-contained. [collect.py](collect.py) checks the full
matrix in [raw/](raw/) before calculating medians. Each link in
[sources.json](sources.json) identifies the implementation and driver
revision. The explorer links to both the underlying program and the raw
timings. The [earlier revision](https://github.com/Adapton/adapton-reports/tree/3743eb3417bd3637ee783962e9226d3e03a55cee/tools/ms12)
retains the old Python and Julia routines and the SVG-derived estimates.

## Fixed blocks and Lean

Use the benchmark command in each pinned repository, then copy the resulting
`bench/samples.csv` to `tools/ms12/raw/KEY.csv`. The ten block-based
implementations use the same `bench/run.py`. It shuffles the checkpoints,
rotates the four methods within each trial, discards seed 10 and keeps seeds
11 through 15. For edit i starting at zero, block (11 + 37i) modulo the
number of blocks receives a new minimum of −i−1 at its first position.
At most 16 edits occur, so no block is edited twice. All the incremental
outputs must match the corresponding prefixes of the fresh output.

Lean runs `lake build crossover` followed by
`.lake/build/bin/crossover > bench/samples.csv`. Its evaluator runs the
fresh and incremental programs in alternating order and verifies every
result against an independently sorted list. The recorded rows use the
same seeds and checkpoints, with a minimum of 15−i in slot (11 + 37i)
modulo the input size.

The shared Linux host reported an Intel Xeon Platinum 8573C. Each driver
ran with affinity to one logical CPU. Other builds and runs could overlap
on the host. These are elapsed times including runtime and GC variation.

| Key | Runtime or compiler | Incremental join |
|---|---|---|
| ml | OCaml 5.3.0, release | Forward array merge |
| hs | GHC 9.6.6, -O2 | Lazy list merge with take |
| py | CPython 3.12.16 | islice over heapq.merge |
| ts | TypeScript 5.9.3, Node 24.24.0 | Forward array merge |
| rkt | Racket 8.16 | Recursive list merge |
| ex | Elixir 1.18.3, OTP 27 | Recursive list merge |
| jl | Julia 1.10.10 | Forward vector merge |
| scala | Scala 3.3.6, JDK 21 | Forward vector merge |
| mo | moc 2.3.1, Wasmtime 51.0.0 | Forward array merge |
| swift | Swift 6.0.3, -O | Forward array merge |
| lean | Lean 4.36.0, native evaluator linked to the shared Lean runtime | Stable list merge, complete output only |

## Rust and Fumola

Build the pinned Rust and Fumola checkouts in release mode. The Rust run
used rustc 1.100.1. Fumola uses the compiled evaluator. The
[measurement workflow](../../.github/workflows/ms12-fumola.yml) builds
one executable for every job to share. Each combination of size, K and
round gets a separate runner and runs all six demands on it. Download
the ms12-fumola artifact from the [benchmark run](https://github.com/Adapton/adapton-reports/actions/runs/50141730321)
or rerun the workflow manually. To run locally with enough memory, set
RS and FUMOLA to the respective checkout paths.

```sh
(cd "$RS" && cargo build --release --bin report92)
(cd "$FUMOLA" && cargo +nightly build --release -p fumola_jit --features run --bin fumola-mixed)
ulimit -s unlimited
python3 tools/ms12/removals.py rs "$RS" tools/ms12/raw/rs.jsonl
python3 tools/ms12/removals.py fumola "$FUMOLA" tools/ms12/raw/fumola.jsonl
```

For each size and level, three rounds rotate the six demand settings by
two positions per round. Each uses the balanced sort, a natural-number
comparator and sticky threshold K + 8. The symbol level sets a stopping
boundary. For a requested fraction f and C chunks, take
m = max(1, floor(f × C)) and L = K + ceil(log₂ m) − 1. Include the first
chunk and stop just before the first subsequent chunk whose level exceeds
L. The initial value count is recorded in `delems`. It need not be f
times the input size.

Raw times are microseconds. Use `build` for the initial result and the
median of `stream_us[1:]` for the repair in each round. The first entry
is a special root removal. The other eight positions come from
`sorted(random.Random(7).sample(range(1, n), 8))`. Each repair runs in a
scratch scope restoring the initial state. Both drivers check the requested
prefix against a fresh reference. The plot takes the median first run and
median repair across the three rounds separately. The Fresh and Tree fresh
lines repeat the median `plain` and `ptsort` costs across all 18 runs for
the setting. These straight lines project repeated costs through eight
edits. They are separate from the measured cumulative checkpoints above.
