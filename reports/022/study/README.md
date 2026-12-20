# Report 022 · OCaml crossover audit

Read the [experiment guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md) before adapting these pilots. Use the scripts for measuring viability. A dashboard row is specific to the recorded contract. Timing by itself cannot certify polish.

## Reuse audit

|Earlier work|What to keep|Before claiming polish|
|---|---|---|
|001 and 010–013 sorting and typing|Stable identities, edit handles, matched demands and native controls|Replace modeled prefixes with the real sequence. A paired optimization trial needs a fresh control. Separate full and prefix demand.|
|002–003 rename and direct reads|Spelling oracle and binding identity|Include rewriting on both sides. Vary fan-out and positions. The short consensus fixtures are too small to rank implementations.|
|004–009 and 017 Hazel|Replay scripts, real program shapes and diagnostics|Separate external builds, fresh checking, DefStatics and incremental dev. Reproduce preparation costs before comparing runtimes.|
|015 and engine counts|Reader retention and signaling diagnostics|Use separate timing, counter and history runs. These checks have no standalone fresh crossover.|
|018–019 spatial|Point, object, nearest and probe-changing queries|Record each edit. Keep scan, fresh rebuild and maintained index distinct. Include any upstream snapshot-to-delta cost.|
|020 FIFO and search|Stable queue ends, batched trie writes, unique-board traces and proposals|Use local levels. Keep fixed counts, repeated forks, distinct boards and trajectories separate. Queue totals and weighted totals do not identify an exact crossover.|
|021 QuickHull|Cloud generator, local hull summaries and owner handles|For the current single pivot list use [the scale driver](../../021/study/scaling/README.md). paired.sh includes the historical local-array comparison only. Earlier coordinate-change and height scripts are diagnostics only. One missing ID cannot express accumulated deletions. Check chain work as well as graph counts.|

## Workload cards for the new runs

- **core.csv** uses native OCaml 5.3.0 Timing mode. Columns are client, seed or repetition, incremental flag and cumulative CPU microseconds starting at zero. The plain clients rebuild from the current state. Arrays are prepared for fresh execution, and incremental setup creates the input representation. Input generation is outside the timed region except that the consensus list driver regenerates its array and creates symbols inside setup. Its position index is built between the initial demand and edit one. The driver includes timing bookkeeping and demands roots without exporting. Isolate that preparation and match representations before a final rating.
- **ll, lt, sl, st, remove.** List and tree input, unsorted and sorted, K7 and 10K random integers. Seeds 12345–12347 each choose 128 distinct positions without replacement. Replace one value, demand, replace the next, demand. Remove instead for the last case and keep each deletion. A copy is only a value reference for unsorted conversion. Sorted fresh uses Array.stable_sort on a copy or a compacted list of survivors. Compaction includes list conversion. Test a lower-allocation compactor before promoting that result.
- **trie, shallow, direct.** Three repeats at 2,500 pairs of large-body definitions, K4. Cycle through an expression preserving type, a changed type and restoration at the first, middle and last pairs eight times. Demand the final loop state with diagnostics computed. Fresh uses a new hash table. The shallow variant subtracts three levels from the default depth. This tests depth only. The direct variant uses the same definitions and operations.
- **r8, r17, scope.** 101 repetitions of the manifest fixtures. Rename times include the shared spelling rewrite and the two separate checks, with oracle comparison and printing outside the measured spans. The scope control scans all six slots after each state change. Use only for coarse conclusions given clock granularity. Avoid interleaving oracle and timing runs when scaling up.
- **dijkstra.csv** records seed, repetition, trace flag and cumulative CPU microseconds. Four repetitions per seed for seeds 12345–12347 on 1,000 vertices. Delete one undirected edge, demand single-source distances, restore and demand. The first 64 edges in reverse construction order are geographically biased. Fresh recomputes distances. Do not generalize to random edges or game AI.
- **paired.csv** uses the Report 021 generator. Columns are shape, seed, level, mode, three structure fields (placeholders for global runs), initial CPU microseconds and 128 individual action times. For 10K points and each seed 12345–12347 choose 64 distinct nonendpoint IDs. Remove, demand both chains, restore the same ID at the original position, demand again. Point coordinates never change. K5 identifies the global grouped coordinates with input K7, tournament K6 and output K2. K7 identifies the local leaf level. Each time client is compared with fresh global or static local reconstruction. Three runs per seed. The original local count, verification and history passes remain in Report 021.

## Reproduction

Run from this folder with Python 3.11+, Bash and native OCaml 5.3.0. Use absolute paths. PORT is adapton-ml at 2c62f8f766c1a0fae20022a06c857676d2e9dc0f under src. DRIVERS is adapton-consensus at 429eac748a52cc4d8573e869cb188c95d3d2a334 under drivers/ocaml. ML points to the root of adapton-ml at e8ee5d4915668745a8e7253fe51c49997ae66a23.

```bash
set -eo pipefail
export PORT DRIVERS ML
bash core.sh | python3 audit.py --collect
bash dijkstra.sh > dijkstra.csv
bash paired.sh > paired.csv
python3 audit.py
```

Run only the last command to reproduce curves.json from archived data. The dashboard is an editorial snapshot. Refresh benchmarks.json and run ../update.py after reviewing new results.

For the new runs take pointwise median cumulative times across observations, first within a seed for the paired hulls. The script also reads the published OCaml blocks in 012, large-1000 in 017, far and scale queries in 018, 1M demand 8 in 019 and the fork, weighted comparison and FIFO controls in 020. The historical studies retain their original aggregation, including independently measured checkpoints. Arrays in curves.json use milliseconds. First and sustained refer only to available samples. Inspect edits for gaps. With only endpoints, a final win is just a bound. A null sustained value means tied or behind at the end.

## Reverse a chunked list

Use the PORT revision above. Run `bash reverse.sh`, then `bash reverse.sh neighbors` for K8 and K10. Each command runs native Timing first and checks the full output separately. Run `python3 reverse.py` to regenerate reverse.json from both archives, then `python3 ../update.py`. Columns are size, K, seed, repetition, incremental flag, initial chunk count, maximum length and cumulative CPU microseconds for edit zero through 128.

The common starting material is an array of random integers from the port generator with positional occurrence symbols. Generation, symbol construction and the edit schedule are outside both timings. Both pay for partitioning at whole symbol level K, a position-to-block index and a linked input list. Each block stores an immutable item array and one omission offset. Only one position may be absent at a time. Removal and restoration change that offset via a direct handle without copying the input block. The two clients share the same local reversal kernel. It allocates a reversed array of occurrence references for each processed block.

The plain client builds a new linked list of reversed chunks. The incremental client also builds a chunked intermediate tree, memoized appends and a cached output tree. Both produce the full reversed sequence. Compare construction against an additional plain output tree if that tree itself is required by a client. An explicit reverse-link index is a separate maintained algorithm. Array copy has been retired as a polish target.

Seeds 12345–12347 select payloads and 64 positions without replacement. The input uses positional symbol levels, so chunk lengths at one size and K are shared across seeds. Take pointwise medians across three repetitions per seed, then across seeds. Compare full cumulative curves, never averaged crossing indices. Separate checks compare every item and identity after each demand, the intermediate leaf count, chunk names and lengths and the stream against the output tree. Hardware counters remain unmeasured.

Run `PORT=/absolute/path/to/src bash reverse-count.sh`, then `python3 reverse-count.py`. The temporary build adds direct propagation and repair counters in Performance mode. Each record gives n, K, seed, edit, zero-based position, original chunk length, edges signaled, reader visits during propagation, marked-edge checks, reevaluations, misses, puts and forces. The separate heads run uses seed 12345 and edits each first occurrence. K8 and K9 include singleton chunks. At K10 each random edit must reproduce its chunk head’s profile. The small K2 history in Report 23 checks structure independently.

## Interface audit

The role field is independent of implementation availability and prior evidence. Use the exact driver when revisiting a row. The OCaml tree/list clients are in drivers/ocaml/listtree.ml and the Loop clients in drivers/ocaml/typecheck.ml in the pinned consensus checkout. Check the actual edit and demand functions, including work performed outside thunks. Use the report links for variants. Never transfer a historical component’s result to its successor.

For active components, name the client that needs them and what remains outside the measured boundary. A stale component survives for reproduction. Do not schedule tuning or a Rust port solely because it has a historical crossover. Whole benchmarks can still have interface costs that block a polished rating.

## Direct leaf handles for mergeSort-tree

Same port revision and OCaml 5.3 as core.ml. Generate the same integer keys (port generator modulo 137N, symbols 1 to N), positions without replacement and 128 cumulative replacement values. At 10K with seed 12345 replace zero-based slot 9263 with 958356, demand, then slot 7394 with 195199 and demand. Equal values retain input order. This is the original tree replacement contract. No prefix or removal edits. Precompute the common symbol/value pairs and schedule. Charge each client for its own setup. Fresh extracts an integer array, updates one element, copies and uses Array.stable_sort Int.compare for every answer. It returns sorted values only, a conservative lower-output baseline. Incremental builds the chunked input tree directly and indexes each position by leaf and offset. One named write prepends a replacement to that leaf's immutable edit list. Materialize a private array and replay those edits in order inside the leaf sort. One force builds the full chunked output tree over the memoized merge stream. At each input cut use the highest local symbol level, earliest tie. Input and merge cuts use the same local threshold. Sweep K4–12 at 10K and K6–12 at 50K and 100K. Isolate descent and eager copying at 10K K7. Time four shuffled repetitions for each of three seeds, with fresh shared across K. Collect counters separately and check symbols and values by stable sorting outside timing.

For a targeted count run at K8, K9 and K10 use every local cut symbol once in input order. Replace its key by the opposite extreme of the generator range (zero or 137N − 1). The cut stays put on input and moves in the sorted stream. Each edit accumulates. Recheck full answers independently. Keep these counts out of timing and random maxima.

Unzip handles-data.zip and run python3 handles.py for analysis alone. To collect new data run bash handles.sh, bash handles-heads.sh, then python3 handles.py. Optionally run bash handles-copy.sh for the pre-memo copy control. All build in temporary directories. Timing mode disables instrumentation including the library's named counters. The direct Performance runs add signal, reader and check increments using reverse-count.sh. No history is recorded. Three concurrent seed workers shuffle variant order per repetition. Some separate checks and diagnostic jobs overlapped timing on the same host. Avoid ranking close timings. The classification applies to this study. The port source remains unchanged.

CSV keys are N, K, seed and variant. Time adds repetition and 129 cumulative CPU readings in microseconds. Fresh (K0 in the files) runs once per repetition per seed and size and supplies the same reference curve to each K. Check adds initial input leaf count and maximum, then output leaf count and maximum. We compare the entire ordered sequence of keys and occurrence symbols against a stable native sort at every demand, including equal-key ties. For multi-leaf input also check output chunk cuts. Count adds step, zero-based slot, replacement key, signals, reader visits, repair checks, reevaluations, misses, puts, forces, input slots copied, replacements applied, leaf elements sorted and items emitted across merge levels. Zero is setup. The eager copy control replaces one element directly with no edit list. Patches accumulate only within one leaf and are replayed when that leaf is sorted. Distinct edits bound their number by the leaf size for this workload. This does not establish long-run bounds for repeated writes to the same position.

handles.json stores the two pointwise median curves, first and sustained crossings, sustained crossings by seed, startup and speedups at 8, 32 and 128. The shape rows follow seed order. For each counter stats and heads give median, nearest-rank p95, maximum, seed, step and position for one maximum. No startup counts enter these summaries. In the heads test two positions can receive the same replacement key, and as more keys tie at the extremes the workload diverges from the random trace. It also has a different length. Use this as a structural challenge only.
