# Report 013 · Before and after merge-sort experiments

> **Before reuse for polish** — An optimization beating the prior implementation does not establish a crossover against fresh sorting. Keep history verification separate. See the [workload guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md).

Build the standalone report and series page with Python 3.12 from the repository root.

```sh
python3 tools/ms13/report.py
python3 tools/make_report_site.py _site
```

See [the eleven new local changes](local) for their patches, repeat runs, and DCG checks. The instructions below cover the earlier experiments.

## Reproduce an earlier pair

Use the revisions in [sources.json](../ms12/sources.json). The Julia link
identifies the merge helper. Its calling driver lives in the same checkout
at `bench/main.jl`. Use two clean checkouts of the same revision and
apply the corresponding [patch](patches) in the second checkout with
`git apply /path/to/tools/ms13/patches/ts.patch` for TypeScript, for example.
The patches change only the benchmark drivers. Python and TypeScript have since merged their history-preserving changes. Use the pinned earlier revisions to reproduce the original comparisons.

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

## DCG histories for the merged Python and TypeScript changes

Use full clones containing the four revisions in [history.py](history.py).
Check out Python at `095eafc19dac007310a82b543c1c54fb09822998` and TypeScript at
`88d0215333c860579447d35539a8bbd2d14a0015`. In the TypeScript checkout
run `npm ci && npm run build`. Then from this repository run

```sh
python3 tools/ms13/history.py /path/to/adapton-py /path/to/adapton-ts
python3 tools/ms13/report.py
```

The script loads the pinned benchmark functions from Git, enables history
recording and returns each graph’s snapshot alongside the outputs. The
engine source must be unchanged between the two revisions of each port.
[history.mjs](history.mjs) runs the JavaScript driver against the compiled
TypeScript engine. The original and updated functions each use a new graph.
We compare each full 16-edit trace, including initial demand, within a port.
The Python engine has a fixed repr to keep process addresses out of thunk
descriptions. All other fields retain their normal representation.

[history.csv](raw/history.csv) stores one pair per size, demand cap and seed.
The scripts compare outputs and full records directly before recording
SHA-256 digests of compact JSON for the history alone. The two ports have
different serialization conventions. Compare digests only within a row.
These untimed runs use CPython 3.12.16 and Node 24.24.0.
