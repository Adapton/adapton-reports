# Report 011

> **Before reuse for polish** — Match fan-out, body shape and demand. Check whether the plotted line is a model and record actual edit prefixes before scoring polish. See the [workload guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md).

From the reports repository root, run `python3 tools/tc11/report.py` and
`python3 tools/make_report_site.py _site`. The generator validates and reads
the archived [nine-port sweeps](../tc2/README.md), [two-port grid](../tc10/README.md)
and the two new CSVs here. No benchmark needs to run to render the report.

## Repeating the new trials

Use CPython 3.12.16 and Node 24.24.0. These are standalone research adapters
for unmodified public engines. They do not produce consensus histories.
Run one at a time from this directory with assertions enabled.

```sh
git clone https://github.com/Adapton/adapton-py /tmp/adapton-py
git -C /tmp/adapton-py checkout df7e29869b03456923e3737e41b28c853d15a5bb
git clone https://github.com/Adapton/adapton-ts /tmp/adapton-ts
git -C /tmp/adapton-ts checkout f62991e913108c86440f384abc47e8a0a0d6a4ff
export PYTHONPATH=/tmp/adapton-py
export TS_ENGINE=/tmp/adapton-ts/src/index.ts
python3 run.py py > /tmp/py.csv
python3 run.py ts > /tmp/ts.csv
```

Each row gives trial, shape, definition count, K, D, edit (−1 for build),
graph ns, emit ns and fresh ns. Each CSV has 5 × 36 × 31 rows.
Each process handles one build and 30 edits. The timer excludes interpreter
startup, input decoding, symbol levels and key hashes. It includes partitioning
the AST, putting edited syntax into its chunk, forcing every chunk handle in
source order, and then separately reading and concatenating all output blocks.
The fresh baseline follows the incremental demand and builds a plain map.
No warm-up is discarded. JIT compilation and garbage collection can affect both paths.

The script generates the same restricted AST, hash bits and edits for both
adapters. A chunk reads its predecessor root, caches every input node it
visits, checks pending writes before trie lookup, then partitions the writes
by low hash bits and puts each changed path once. Buckets use native mappings.
The checker supports the generated expressions only. Type codes and error
counts are checked against a local fresh traversal after every demand.
These checks share expression rules and do not test resolution identities.
