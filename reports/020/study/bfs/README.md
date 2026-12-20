# Report 020 · BFS with a chunked FIFO and batched visited set

> **Before reuse for polish** — Use this for the FIFO and visited-set design. Verify local-level boundaries in both data structures and the search loop. Replay and distinct-board trials answer different questions. See the [workload guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md).

Use OCaml 5.3.0 on a 64-bit system, Python 3 and Bash. Follow the [search pilot](../README.md) through building the engine and unpacking snapshots.txt. Use adapton-ml revision 2c62f8f766c1a0fae20022a06c857676d2e9dc0f. From this directory run

```sh
cp ../ML/src/hash_trie.ml ../engine/
(cd ../engine && ocamlopt -c hash_trie.ml)
export ML="$(cd ../engine && pwd)"
bash run.sh batch 16 3 4 0 2
bash bench.sh > measurements.csv
python3 audit.py
python3 summarize.py
```

The build extracts the existing board, independent BFS oracle and two-ended FIFO definitions from the adjacent measured sources. It compiles the unmodified binary Hash_trie module directly with its constructors visible. The batch writer is local to integrated.ml. No library interface changes are required. The optional single-configuration command accepts mode, maximum pops per span, item level, trie depth, timing repetitions, number of rule toggles and optionally the number of boards. Repetition zero collects Performance counters. Further repetitions use Timing. Every pass checks every pair of distance and first cell outside timing. The original direction also has to match the recorded Hazel spread result. The oracle permits leaving a risky start, and checks optimality against reverse distances.

Each snapshot has its own search name. A span is named by the search and span index. A queue entry is named by its tile index. Its payload is a dummy because the tile identifies the entire item. Equal immutable chunks can be interned across searches. Search state carries the layer counters, queue and visited root. A rule read is recorded only when admission tests a support. On the last pop of each layer the remaining queue is reversed for Hazel tie order. This swaps the open lists, rebuilds the middle from its handles in reverse order and toggles orientation on each handle. Sealed values are read in the required order on refill.

Each span holds new visits locally and caches both positive and negative lookups. A terminating span returns the answer and discards its scratch space. A continuing span publishes one visited version. The single control uses repeated Hash_trie.add for the same unique keys at that boundary. Batch partitions by hash bits, sharing old children and writing the union of modified paths once. The rows and packed variants set bits in integer masks covering one or four rows per key. The bits control copies a 224-byte string, one byte per tile. All span variants use the same queue. Empty tries are shared across boards. Tables and engine state are reset between repetitions.

measurements.csv contains raw samples. Byte counts measure allocation, not live heap. paths counts trie cell writes in visited updates, excluding the empty trie. nodes and edges count retained DCG structure. A zero in an uninstrumented column is a placeholder. The independent audit computes pops for fresh execution and for rerunning only old rule readers. summary.csv takes the median of each phase across three timing runs, with work from the separate counter run. The starting timer includes graph construction. All timers exclude parsing, precomputed names and levels, snapshot collection, hazard generation, correctness checks and rendering. Configuration order is fixed. These are single-host pilot measurements.

For the separate cumulative run, execute `bash repeat.sh > repeated.csv` after the first benchmark, then rerun `python3 summarize.py`. It alternates protection on and off for 20 edits and includes edit zero in every sum. Each point is the median of three cumulative sums. The two chunked controls here use 32 pops per span and queue item level 3. The 224-byte control always has one byte per tile regardless of the command-line depth. The fresh baseline uses the original layer-list algorithm. Its span, level and depth arguments are ignored.
