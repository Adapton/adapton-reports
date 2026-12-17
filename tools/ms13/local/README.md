# Checking local merge-sort changes in eleven ports

The explorer's **Preserve DCG history** experiment uses the data here for
eleven ports. [Python and TypeScript](../README.md) use the earlier checks.
The patches are candidates for evaluation. No graph granularity changes
are included in these pairs.

## Block experiments and Lean

Use two clean copies of each revision in [sources.json](../../ms12/sources.json).
Apply only the matching [patch](patches) to the second copy, for example
`git apply /path/to/tools/ms13/local/patches/ml.patch`. Use the
[Report 012 build commands and toolchains](../../ms12/README.md) for each
copy. For each block driver, run `python3 bench/run.py COMMAND [ARGS...]`
and keep `bench/samples.csv`. Lean writes the CSV to standard output.
Save the files under [raw](raw) as KEY-before.csv and KEY-after.csv.

The first process ran the candidate for jl, swift, hs, rkt and lean and
the original for scala, ex, mo and ml. Each pair used the same logical
CPU on a shared Linux host. Other jobs could run concurrently. The CSV
columns ending in _ns measure elapsed nanoseconds. Each driver checks the
outputs against the fresh reference. The plotted curves retain all six
checkpoints and five seeds per size after warmup.

For the separate repeats, make an executable wrapper per copy that enters
its checkout and runs COMMAND with its arguments. The wrappers inherit
stdin and stdout. Use the benchmark program directly, bypassing bench/run.py.
For example, from this directory with absolute wrapper paths, run

```sh
taskset -c 2 python3 repeat.py ml /path/to/before /path/to/after
```

[repeat.py](repeat.py) alternates the process order in four pairs. It
sends 16-edit inputs to the block programs, discards seed 10, and rotates
the order of the four methods. Lean runs its own grid and we retain the
16-edit rows. Each KEY-repeat.csv stores nanoseconds. The explorer takes
the median of the five seeds per process, divides After by Before, then
takes the median across pairs. Fresh is a control for process variation.

### Untimed history runs

Use separate copies of both variants. In each checkout run the following
with LOCAL set to the absolute path of this directory, substituting the
key and driver as needed. Rebuild both logging programs and use new wrappers.

```sh
python3 "$LOCAL/instrument.py" ml bench/main.ml bench/main.ml
dune build --profile release bench/main.exe
python3 "$LOCAL/check.py" ml /path/to/log-before /path/to/log-after
```

Run the last command once per pair. [instrument.py](instrument.py)
turns on each port's own history recording and emits one JSON document
per DCG run. The same output checks still run. Use these paths and launch
adjustments for each driver.

| Key | Driver | Logging setup |
|---|---|---|
| ml | bench/main.ml | Dune release build |
| hs | bench/Main.hs | Pass the argument `history` |
| rkt | bench/main.rkt | Run with Racket |
| ex | bench/main.exs | Use mix run with two schedulers |
| swift | bench/main.swift | Link the same engine with Swift Foundation |
| scala | bench/Benchmark.scala | Use the engine's JSON dependencies |
| jl | bench/main.jl | Include the port's test/json environment on JULIA_LOAD_PATH for JSON |
| mo | bench/Bench.mo | Run `python3 "$LOCAL/motoko.py"` from the checkout with moc and Python wasmtime |
| lean | Crossover.lean | Rebuild crossover and run it without arguments |

For GHC the largest full history is expensive to hold as lazy strings.
Apply [hs-log.patch](hs-log.patch) in both logging checkouts to store
the ASCII records of this benchmark as strict bytes until emission.
Use `ghc -O2 -rtsopts -isrc bench/Main.hs -o logged` and run
`./logged history +RTS -A16m`. This logging aid is specific to ASCII
inputs. At 4,096 values and seed 11, the original logger and the
packed logger emitted byte-identical output for all three demands
on both variants. The combined stdout SHA-256 in each run was
`56f34523523c77f03bec20632305415af24372a5c20abefca4b5a4c60362f808`
for the single input line `4096 11 16 0`. Both timed programs use
the original engine. The five seeds can
also run as independent jobs with the same case order within each seed.

[check.py](check.py) compares ordered JSON arrays and all their fields
directly. Swift prints a graph UUID and Elixir prints a process reference.
We require exactly one distinct owner token per graph before giving it
a common spelling. We preserve all other payloads as printed, including
abbreviated representations. Motoko's block printer omits block contents.
The check of outputs at each step is independent of the graph comparison.

Each KEY-history.json row contains size, seed, demand cap, event count,
node record count, edge record count and two SHA-256 digests of compact
JSON with sorted object keys. Each row covers the initial run and all
16 edits. Digests are comparable within a pair. The report builder checks
coverage and equality before it displays the results.

## Rust and Fumola

Use [consensus at bcd5405](https://github.com/Adapton/adapton-consensus/tree/bcd5405e61571df6f495ee2ecbed548d2344691e)
for the manifest, standard histories, comparison code and drivers.
For Rust place the [pinned checkout](../../ms12/sources.json) at
impl/adapton-rs in two separate copies of consensus. Apply
[rs.patch](patches/rs.patch) in the second Rust checkout. Build
`cargo build --release --bin listtree` under drivers/rust in both.
For Fumola use [the version with edge statuses](https://github.com/Adapton/Fumola/tree/daf6822fe8d9c21b8d0194f995958f686c8e679d)
in both copies and apply [fumola.patch](patches/fumola.patch) in the
second. Build `cargo build --release --bin fumola-eval` in each.
From this directory run

```sh
python3 named.py rs /path/to/consensus /before/drivers/rust/target/release/listtree /after/drivers/rust/target/release/listtree
python3 named.py fumola /path/to/consensus /before/Fumola /after/Fumola
```

[named.py](named.py) runs mergesort-tree and mergesort-list, alternating
order for six pairs and discarding the first. Each JSON file stores
microseconds by variant, repetition and step. The explorer sums each run
through the selected step before taking its median. Separate logging runs
must each agree with the standard. Then we compare all 25 output rows
and the parsed histories directly, retaining edge statuses. Rust prints
addresses in debug output. Replacing them by first-occurrence IDs within
each history preserves aliasing. The counts and digests cover one input
per fixture and port. The timing repetitions reuse that input.
