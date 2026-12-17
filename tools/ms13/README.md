# Report 013 · Before and after merge-sort experiments

Build the standalone report and series page with Python 3.12 from the repository root.

```sh
python3 tools/ms13/report.py
python3 tools/make_report_site.py _site
```

## Reproduce a pair

Use the revisions in [sources.json](../ms12/sources.json). The Julia link
identifies the merge helper. Its calling driver lives in the same checkout
at `bench/main.jl`. Use two clean checkouts of the same revision and
apply the corresponding [patch](patches) in the second checkout with
`git apply /path/to/tools/ms13/patches/ts.patch` for TypeScript, for example.
These are experiments confined to the benchmark drivers.

Follow the [original benchmark commands](../ms12/README.md) in both
checkouts. Preserve both CSV files under [raw](raw) as KEY-before.csv
and KEY-after.csv. For example, after building the TypeScript package,
run `python3 bench/run.py node bench/main.mjs` from each checkout
and collect `bench/samples.csv`. For Lean use the crossover executable's
standard output. The Julia, Swift, Haskell, Racket and Lean candidates ran
first. The other six controls ran first. Each pair used one logical CPU
on a shared Linux host. Other builds and benchmarks could overlap.
The original and modified drivers both verified the outputs.

The builder validates the counts, seeds, edit checkpoints and matching
orders. It uses the median of ten observations for the shared fresh
baseline at each point and five per variant. Each incremental run includes
graph creation. No timings determine consensus.

For Rust and Fumola the input is the existing [removal dataset](../ms12/raw).
The builder pairs measurements at the same size and nominal demand, from
coarse to fine, pooling the plain sort at each size. See [collect.py](../ms12/collect.py)
for the per-run projection and [removals.py](../ms12/removals.py) for the
original harness. Changing K can change the returned prefix. The page
flags unequal lengths and reports both counts. These comparisons reuse
Report 012 measurements and have no new driver patch.

## TypeScript sensitivity check

With a clean built TypeScript checkout at the linked revision, run
`taskset -c 3 python3 tools/ms13/probe.py /path/to/adapton-ts` from the
reports repository. Choose an available logical CPU. Node 24.24.0 was
used here. The script applies the patch to a temporary driver and writes
[paired observations](raw/ts-repeat.csv) and [untimed work counts](raw/ts-work.csv).
The eight pairs alternate process order and have a shorter checkpoint
schedule than the main study. The chart retains the original timings.
