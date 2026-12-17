# Report 014 · Where does merge sort spend its time?

From the repository root run `python3 tools/ms14/report.py` then
`python3 tools/make_report_site.py _site`. The builder reads the local
Report 013 curves, filters out graph-changing trials and adds the new
[measurements](raw). The two reports share the same setting names.
The curves are separate from the phase runs, which include instrumentation
and run through the last edit in one session. The arithmetic means of the
phases add to the arithmetic mean total. The uninstrumented curves use medians.

## Reproduce the phase runs

Use the [pinned sources and compiler versions](../ms12/README.md), with the
[Report 013 changes](../ms13/local/README.md). Use separate scratch trees
for each version. Python, TypeScript and OCaml use their adopted merges in
KEY.json and the earlier merge in KEY-other.json. For the other ports
KEY.json is Before and KEY-other.json is After. Use the post-merge
Python revision below, TypeScript at 88d0215333c860579447d35539a8bbd2d14a0015
and OCaml at 01e14c227294afb1db399bd2a5170cd80d141415. The relevant
benchmark files match the tested patches.

Set H to the absolute path of this directory. Run
`python3 "$H/marks.py" KEY DRIVER` on a disposable copy of the driver
before building. Then run `python3 "$H/phase.py" KEY COMMAND [ARGS...]`.
For example, from a Python checkout with the package on PYTHONPATH, run

```sh
python3 "$H/marks.py" py bench/main.py
PYTHONPATH=. python3 "$H/phase.py" py python3 bench/main.py
```

Move the output raw/KEY.json to raw/KEY-other.json for the other version
before running the primary one. Rows are size, seed, cap and 34 nanosecond
durations. The first two cover setup and initial demand. The remaining
32 alternate edits and repairs. The driver checks every output outside
the phase readings. Use the [Report 013 driver paths](../ms13/local/README.md)
plus bench/main.mjs for TypeScript. Rebuild after instrumentation.

- OCaml uses [monotonic.c](monotonic.c) in bench with
  `(foreign_stubs (language c) (names monotonic))` in the executable stanza.
- For Haskell use GHC -O2 -fno-full-laziness -fno-cse for the timing probes.
  The generated driver uses unsafePerformIO solely for these timestamps.
  The collector rejects missing or non-monotone readings.
- Motoko uses `python3 "$H/motoko.py"` as COMMAND from the checkout.
  Streaming WASI debug markers include host callback overhead.
- Lean uses a separate driver. In Crossover.lean replace everything starting
  at measureSort with [phases.lean](phases.lean), build crossover and collect
  its 20 output lines into a JSON array. It checks each split history
  against the original, unsplit evaluation of the same variant.
- [rust.py](rust.py) takes the consensus root and two consensus checkout
  roots with the Rust implementation under impl/adapton-rs, as in
  [Report 013](../ms13/local/README.md). Use Rust 1.90. The script adds an
  allocation-only binary to the scratch drivers. In rust.json each fixture
  maps to two variants. Each holds 16 runs of four span times per step in
  microseconds and five separate runs of allocator counts. In the allocation
  runs each row stores live requested bytes, cumulative ordinary allocations,
  reallocations and shrinking reallocations, including driver overhead.
- [fumola.py](fumola.py) takes the same consensus root and one built Fumola
  checkout per invocation. Rename the second output as above. Each fixture
  contains five sequences of 50 span readings in microseconds. The first
  two spans cover the input and output tree. Then edit and repair alternate.

The runs used a shared Linux host with process affinity. Other tasks
could run concurrently. Different phases may absorb scheduling or runtime
pauses. The paired repeats provide separate evidence for timing claims.
Use `python3 "$H/repeat.py" KEY BEFORE AFTER` with absolute paths to executable
wrappers for the uninstrumented drivers. For Swift also compile Engine.swift
as module Adapton with `swiftc -O -parse-as-library -module-name Adapton
-emit-module -emit-object Engine.swift -o engine.o`. In that directory run
`python3 "$H/swift.py" BEFORE_SOURCE AFTER_SOURCE` to compare both in one process.

## Python experiments and object lifetime

Use CPython 3.12 and [adapton-py at 095eafc](https://github.com/Adapton/adapton-py/tree/095eafc19dac007310a82b543c1c54fb09822998).
Run `python3 "$H/engine.py" CHECKOUT SCRATCH` to produce the variants in
an empty scratch directory. The original and each variant use the adopted
merge. [probe.py](probe.py) checks both modes and records history digests.
The builder checks all five candidates against the Report 013 digests.
The baseline rows also carry cProfile exclusive times in ns, separate
wall and cyclic collection times in ns, and peak tracemalloc bytes.

For each variant run the upstream bench/run.py from a copy in its scratch
directory with `python3 main.py` as the command and retain samples.csv as
py-VARIANT.csv. Use repeat.py with key py-VARIANT against the unmodified
wrapper. For the profiles, mark a copy of main.py and run phase.py with
key py-VARIANT-phase. Each of the engine-only patches (guard, scan and
direct) also ran the upstream unittest suite and tests/check.py against
[consensus v6](https://github.com/Adapton/adapton-consensus/tree/bcd5405e61571df6f495ee2ecbed548d2344691e).

For each variant run `python3 "$H/lifetime.py" SCRATCH/VARIANT VARIANT`
with Memray 1.21.0 installed. For the builder-only control use SCRATCH/before
and the label builder. Each row records seed, cap, engine alive (0 or 1),
attached nodes, traced bytes with outputs, peak bytes, traced bytes after
dropping outputs, traced bytes after collection, then a separate count
and requested bytes for Python malloc, calloc and realloc calls. Traced
bytes include interpreter caches. They are not a direct graph size.
The count of engines comes from weak references.

Run `python3 "$H/batches.py" SCRATCH` to rotate four processes across eight
rounds. Each observation stores elapsed ns, GC callback ns, surviving
engines and final forced collection ns. The last field is excluded from
elapsed time. Run `gc_check.py py MARKED_DRIVER` or `gc_check.py rkt MARKED_DRIVER`
with the appropriate runtime to repeat the phase diagnostics. The last
two arrays give elapsed ns and GC time (ns for Python, ms for Racket).

[Python PR #8](https://github.com/Adapton/adapton-py/pull/8) moves both
cleanup steps to a finally block for exceptional exits. The measured
detach.patch deletes the builder immediately after construction and clears
the maps after the final demand. We rechecked all 60 history digests with
the final PR code. The timing curves remain those of the experimental patch.
No production engine lifetime policy changes in this study.
