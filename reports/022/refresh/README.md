# December 23 crossover replay

The register covers the graded OCaml and Rust clients. The table separates matrix sides and quadtree distributions that previously shared rows. The two scope strategies in Rust remain evidence. The scope count is the number of spellings. None of the exploratory combined-edge, output-sharing or input-overlay builds enters this table.

## Reproduce

Use Linux x86-64, OCaml 5.3.0, a C toolchain, patch, Python 3.10+ and rustc 1.100.1. Check out [adapton-ml at 699678a](https://github.com/Adapton/adapton-ml/tree/699678aea441a4cf0776c19ac3535c36dfcb5de4/tools) and [adapton-rs at c132ff8](https://github.com/Adapton/adapton-rs/tree/c132ff8938ecf6276e9cf196bbf8e3626ea10f28/tools/report030). Start in this directory with ML and RS pointing to those checkouts.

    d=$(mktemp -d)
    python3 "$ML/tools/contract032/build.py" "$d/ml"
    cargo build --release --locked --manifest-path "$RS/tools/report030/Cargo.toml" --target-dir "$d/rs" --bin demand --bin scope
    mkdir "$d/samples"
    runner="$PWD/run.py"
    (cd "$d/samples" && python3 "$runner" ml "$d/ml/stock" 1 && python3 "$runner" rs "$d/rs/release" 1)
    python3 render.py "$d/samples"

To use archived data run only    `python3 render.py`. Base64 decode samples.zlib.b64, decompress with zlib and parse JSON for the list of [language, workload, size, seed, runs]. Runs give method, repetition and cumulative nanoseconds from opening. The OCaml adapter uses process CPU time at microsecond resolution. Rust uses elapsed time. Compare each curve only to its own control.

## Reading the evidence

Use the port-owned [Report 030 clients](../../030/polished/README.md). Each setup keeps its generator, index schedule, demand, independent checks and Fresh baseline. At opening build and demand the result. Then demand immediately after each edit. Scope, reversal, hull, product and tree alternate omission and restoration. Sort accumulates replacements and requests the first chunk at K10 or the specified prefix at K9. QuickHull uses the pivot schedule with ordinary demand.

Run check mode for both participants before three alternating timing pairs per seed. Seeds are 12345–12347 except OCaml scope (17, 42, 73). Take pointwise medians within seed, then across seeds. The first lead is strict. Sustained begins just after the final tie or loss, provided the client finishes ahead. Compute the Report 030 column on the intersection of seeds, retaining its own rotations. For sorting this means three of the original seven seeds. The register column quotes the earlier published grades' crossover summaries where available. Differences in hardware, timing mode, order, rotation count and workload contention can move a crossing. These are replications, not isolated optimization effects.

The shared measurement host ran up to four OCaml workers and two Rust workers. Memory pressure interrupted some million-point checks. Only complete trials are retained. Retry those cases with fewer workers. A single worker is recommended above. Do not pool partial or different-size trials.

## Additional measurements in the same table

The table also includes 40 Report 035 results. The 43-case replay and its
count of changes use only the historical cases with a Report 030 baseline.
The extra rows have no earlier register or Report 030 value. Each is a
separate within-run comparison to Fresh. Use the runtime filter to
distinguish native OCaml and Chrome after js_of_ocaml compilation.

The renderer reads the [logic audit](../../035/logic-audit.csv) for K5,
[forest measurements](../../035/forest.csv) for linked named sites and the
K3 stable tree, and [submission comparison](../../035/submission.csv) for
K3 Indexed. Other levels and edit schedules remain in Report 035.
