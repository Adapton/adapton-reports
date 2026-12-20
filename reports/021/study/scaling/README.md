# Paired QuickHull scale sweep

## Primary contract

Use single.ml, the single chunked pivot stream and the demanded tree. The separate local experiment merges upper and lower arrays. Do not reuse its ratings for the pivot stream. See [the experiment guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md). This is a study driver, not a shipped Core library.

Both clients use the same shuffled input, fixed endpoints, geometry and schedule. Nonendpoint IDs are chosen without replacement. Remove one ID, demand, restore the identical ID and demand. Repeat 64 times. No coordinate edit. Only one point can be absent. One cell per input chunk records that ID. The champion membership read is sufficient because a losing point cannot change an ancestor pivot, and the second-ranked point must be present if the first is absent. The producer visits both input subtrees, contracts empty branches, and keeps the pivot and its right continuation while descending left. Only emitted symbols of level at least K start another output chunk. The tree root consumes the full stream. Explicit materialization is outside the timing runs.

Use Python 3.11+, Bash, GNU coreutils, GCC and native OCaml 5.3.0 on 64-bit Linux. Set ML to an absolute checkout of Adapton/adapton-ml at e8ee5d4915668745a8e7253fe51c49997ae66a23. From this directory run the following in fresh scratch space. build.sh prepares shared geometry and the earlier control. single.sh builds the pivot client, counters and the ordinary fresh list control.

```bash
set -eu
work=$(mktemp -d)
d=$work/bin
mkdir -p "$work/count" "$work/local"
bash build.sh "$d"
bash single.sh "$d"
python3 paired.py "$d" "$work/time"
python3 single-count.py "$work/count" 2 counts
bash single-check.sh "$d" >single-check.csv
bash probe.sh "$d" >challenge.csv
bash check-probe.sh "$d" >challenge-check.csv
python3 single-results.py "$work/time" "$work/count"
bash fixture.sh "$d" >"$work/history.json"
```

Each time client runs once per seed in the reported paired sweep. Workloads can run concurrently. Compare seeds rather than treating a one-edit difference as stable. The fresh client runs through eight edits and extends with a new complete run when the bound fails. Inspect single.json for actual lengths. The summary checks the bound for each seed and median. Compare ordered hulls in a separate pass using signed 128-bit determinants. The circle uses radius 10¹³ to avoid rounding away vertices. The other two radial distributions match cloud.ml. Comparison, partition and emission use fixed coordinates and IDs. Floating-point ranking in timed code is checked against the exact hull, not claimed exact for general inputs.

In single.json, tree gives chunk count, longest input chunk and depth. IDs identify each pair. Times are individual CPU microseconds starting at zero. Counts are gets, forces, signals, checks, reruns, misses, readers, puts, candidate visits during winner selection and during splitting. The summary lists median, maximum, seed, action and point ID per metric. Challenge CSV columns are size, shape, seed, mode, tree fields, unused placeholder, edit, ID, instrumented time and the same count fields. Ignore instrumented time. Checks list size, shape, seed, original hull size and number verified. Run python3 single-results.py with no arguments to recompute from packed data.

## Separate array-merge experiment

The earlier local algorithm in ../local.ml returns two arrays, so these files are comparison evidence only. They keep a distinct baseline and a different prefix rule. Each fresh control at 100K or larger stops after a pair when the cumulative time exceeds the largest entire incremental trace. Inputs are shared with the single-list sweep. Do not pool times across sweeps.

```bash
python3 sweep.py "$work/local" 6 time counts
python3 controls.py "$work/local" "$d" 3 100000 50000 10000 1000000
bash check.sh "$d" >checked.csv
bash pivot.sh "$d" >pivots.csv
python3 summarize.py "$work/local"
python3 diagnose.py
```

In runs.json the last two work counts are merge entries and leaf slots. Pivot rows give size, shape, seed, removal edit, ID, class, prior candidate count, replacement, vanished segments and leaf size. The pivot analysis is restricted to leaves of the local alternative.
