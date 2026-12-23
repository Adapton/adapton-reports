# Integrated peer comparison

## Sources and replays

- [OCaml before](https://github.com/Adapton/adapton-ml/tree/f8738a0306626b24d94f04984190b0c5ca8c0604/tools/report030) and [integrated client and runner](https://github.com/Adapton/adapton-ml/tree/dd04facfe7823069d11fe93c4e33337e13e71d24/tools/report030). Follow the [workflow](https://github.com/Adapton/adapton-ml/blob/dd04facfe7823069d11fe93c4e33337e13e71d24/.github/workflows/integrated.yml) for [the measured jobs](https://github.com/Adapton/adapton-ml/actions/runs/51343540234). Use OCaml 5.2 with incremental.v0.17.0 and mtime.2.2.0. Each group has its own Linux runner. Build both archives in the same environment. Run opam exec -- python3 tools/report030/integrated.py GROUP at the integrated revision with full history. Strip the PAIR prefix from each log record and keep one file per group.
- [Rust before](https://github.com/Adapton/adapton-rs/tree/204f900e785ae47cde45350bfd048dcf6c3b0571/tools/report030) and [integrated client and runner](https://github.com/Adapton/adapton-rs/tree/394e62fc74ae8b7e5180cab218e95431f9523dd9/tools/report030). Run python3 tools/report030/paired.py from the port root. Local Linux x86-64, AMD EPYC 9V74, Rust 1.100.1, locked release builds with Salsa 0.28.7 and incremental 0.2.8. The scope client and library were identical in both trees. Measure each Rust scope implementation once per rotation.

Use the same executable for the contemporary Adapton, Fresh and peer lines. Only the before line runs the older executable. Compare within one language and workload. Different jobs can run on different processors. Shared hosts and short traces make small differences uncertain. The scope controls in Rust are additional evidence. They carry no OCaml rating.

## Contracts

The [earlier study](../polished/README.md) gives the reference clients, edits and demands. Each timed process constructs the required structures, produces its first answer and then answers each individual edit. No timed output traversal is added. A separate process checks the entire requested answer at every demand before each timed series. The drivers use their original assertions, including stable item identity and binding identity.

| Case | Contract | Seeds | Edits |
|---|---|---|---|
| Sort | 100K distinct slots, 128 accumulated replacements, demand through the next original cut. First chunk K10, other percentages K9. | 12345–12351 | 128 |
| Scope | 50K slots K9, omit then restore a declaration. Request the entire binding and type answer, with one or eight spellings. | 17, 42, 73 in OCaml and 12345–12347 in Rust | 128 |
| Reversal | 50K K10, omit then restore an indexed item and ask for the reversed root. | 12345–12347 | 128 |
| QuickHull | 50K disk or Gaussian K7, remove then restore a pivot, ordinary hull demand. No published-neighbor read. | 12345–12347 | 32 |
| Quadtree | 100K uniform or clustered K9, omit then restore a point, request the sparse tree. | 12345–12347 | 128 |
| Matrix | 512 square K3, omit then restore an entry on the indicated side, request the tile tree. | 12345–12347 | 32 |

For sort the seed 12345 replacements begin at positions 32736 and 93632. Input generation and the edit schedule precede the sort timer. The layout, initial cutoff and first demand are charged. Fresh selects and sorts the requested prefix or sorts the complete input. For OCaml sorting, Incremental · physical tests array identity. Incremental · structural compares contents at each leaf and merge. Rust peers use their original packed runs. Consult [Report 032](../../032/index.html) for the isolated memory trials and their example edits. The original [Report 031](../../031/index.html) experiments with fixed connections and buffer capacity are separate controls. Neither is folded into these timings.

## Raw measurements

Each .b64 file is base64-encoded zlib-compressed JSON. From reports/030 run python3 study/paired.py rs or python3 study/paired.py ml to check and summarize the archived samples. Append raw JSONL filenames to reimport a complete language. Run python3 study/build.py to rebuild the page.

Rows are [case, seed, rotation, method, live bytes, cumulative series]. Each timing rotation records nanoseconds. OCaml scope and reversal measure process CPU microseconds converted to ns. The other timers measure elapsed time. Each seed rotates every method through every position once. Summarize each cumulative point within seed by its median, then take the median across seeds. Compute repairs as the last timestamp minus the first in each run before reducing. Typical edit is the pooled median of adjacent differences. Wins compare full-session seed medians. Ties do not count.

Rotation −1 is a separate diagnostic process with cumulative requested bytes from the same setup boundary. OCaml records total live heap after a final major collection, including prepared inputs and runtime roots. Rust records the change in outstanding allocation layouts since the start of setup and charges successful reallocations at the new requested size. Both keep the state alive at measurement. Diagnostic records include probe overhead. The two live measures have different baselines. Neither is peak RSS. A retained endpoint cannot supply an intermediate curve. MB means 1,000,000 bytes.

### Measured hosts

The OCaml scope and reversal group and 25% sort ran on AMD EPYC 7763. The matrix group used AMD EPYC 9V45. First chunk, 10% sort and geometry ran on Intel Xeon 6975P-C. 50% ran on Intel Xeon Platinum 8573C and full demand ran on AMD EPYC 7763.

### Reading the legend

Adapton before is the uncombined OCaml client or Rust tuple client. Adapton is the integrated build. General and Bespoke are separate scope algorithms. Incremental means Jane Street Incremental in OCaml or its Rust port. The structural variant compares immutable sorted contents. Salsa uses tracked Rust queries. Fresh rebuilds the demanded output. The references under Earlier Results retain their own versions, clocks and memory boundaries. The original memory pilots may include initialization and formatting outside this replay’s measurement window.

On the geometry and matrix plots, use the original Incremental adapter. The quadtree plot uses physical identity and the hull plot requests just the hull. The structural quadtree control and the separate reader contract remain available in the earlier results. No speed comparison includes a stale reader.
