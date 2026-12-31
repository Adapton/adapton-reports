# Benchmark status

[Open the dashboard](https://adapton.github.io/adapton-reports/benchmarks/). Report 22 remains frozen. Its first 70 inventory rows seed the register. Later workloads enter as Unassessed until someone reviews the evidence for that port.

## Repeat the native refresh

Install Python 3.10 or newer. Use an idle machine on steady power. The Rust crate includes the replay command and native drivers. Install the whole crate so that the runner can find its siblings.

    cargo install adapton-bench --locked --version '=0.1.1'
    adapton-bench-replay-rust --list
    adapton-bench-replay-rust --case mergesort-tree-10 --size 100000 --output prefix.jsonl --note "record compiler, profile, revision, machine load and power"
    adapton-bench-replay-rust --output rust.jsonl --note "record compiler, profile, revision, machine load and power"

The [published Rust source](https://github.com/Adapton/adapton-rs/tree/92f994810ff20333a2150594c2e53091577397ec/adapton-bench/dashboard) uses the [core crate](https://crates.io/crates/adapton-rs/0.4.1) from revision bb9e14c. The earlier Git tag v0.4.1 lacks its byte-block support.

The [OCaml candidate](https://github.com/Adapton/adapton-ml/tree/a447fb8ca2fe5e0bad93d71ef79e04baaa66e575/bench/dashboard) is available from GitHub. Use a dedicated OCaml 5.4 switch with the dependencies from both opam files. The candidate has no opam release.

    git clone --branch bench/release-inventory https://github.com/Adapton/adapton-ml.git
    cd adapton-ml
    git checkout --detach a447fb8ca2fe5e0bad93d71ef79e04baaa66e575
    opam install . --deps-only
    eval "$(opam env)"
    dune build --profile release @install
    dune exec --profile release adapton-bench-replay-ocaml -- --list
    dune exec --profile release adapton-bench-replay-ocaml -- --output ocaml.jsonl --note "record compiler, profile, revision, machine load and power"

The runners cover the native refresh table, with ten Rust size cases and 55 OCaml size cases. Use a new output file for each run. For each seed the runner invokes check mode separately, alternates the clients and takes the pointwise median of three cumulative timing traces. It then takes the median across seeds. Keep the raw JSON Lines for independent review.

A sustained lead begins when repair is strictly cheaper than Fresh at every remaining observation, including the last. Edit zero includes setup. Compare early (before edit ten), later and no sustained lead, then check whether the final speedup exceeds one. A review flag can mean an improvement. Inspect the curves and repeated trials. Invalid runs cannot support a grade. Matching these two checks alone cannot certify startup overhead, repair costs or the observation contract.

## Maintain the register

Edit catalog.json here. Preserve stable IDs. Describe the workload, edit, demand, reference and limitations. Link the study and pin each implementation to a GitHub revision. Use Missing for an unverified implementation, Source only for research code, Candidate for a development driver and Released for a shipped driver with registry and verification links. A shipped driver can still require inputs and a replay recipe.

For each port copy supported sizes from its package manifest into replay only after checking the executable and case ID. Record any change in the crossover pattern with the study. Review grades independently in each port using the [benchmark guide](../../BENCHMARKS.md). Keep missing ports in the queue. For components, audits and retired studies, document whether a standalone comparison is meaningful before implementing one.

From the reports root run

    python3 tools/update_benchmarks.py
    python3 tools/benchmark_queue.py
    python3 tools/make_report_site.py _site

Commit the catalog, generated guide and both queue files together. The queue can contain separate implementation and replay tasks for the same port. Pages checks both generators.

## Reproduce the Report 45 width experiment

[Open the width comparison](https://adapton.github.io/adapton-reports/benchmarks/#sweep).
Use Python 3.10 or newer. For Rust, install the complete crate as above. For OCaml,
use the candidate checkout and build above. From that checkout run

    dune exec --profile release adapton-bench-mergesort-ocaml -- --sweep --size 10000 --demand first >ocaml-raw.jsonl 2>ocaml-summary.jsonl
    adapton-bench-mergesort-rust --sweep --size 10000 --demand first >rust-raw.jsonl 2>rust-summary.jsonl

After installing the OCaml package you can call its runner directly. Omit
both selectors for the full sweep. Allow hours for the larger cases. Use new
filenames and save the machine, revision, power and compiler settings. Check
the exit code before importing both summary files together. They stay in the browser.
The dashboard shows the reference measurements and the imported results side by side.
Importing leaves grades and the queue unchanged.

Both ports compare the same correction schedule against Fresh at each K.
Rust also tests Mrope. Rust full demand requests the last rank, while OCaml
uses a dedicated full sorter. The full-demand Rust study in the frozen
register remains a distinct contract. The sweep covers timing and answer
checks. Instrumented counts and the arrivals workload have separate drivers.

The sweep field is independent of the original refresh recipes. Run
`python3 tools/benchmark_widths.py` to regenerate the Rust reference from
the three-width measurements in Report 45.
