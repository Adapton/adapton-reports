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
