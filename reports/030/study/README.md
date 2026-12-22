# Current edition

Use the [polished workload card](../polished/README.md). The previous plan experiments below are retained for reproduction at [4316da29](https://github.com/Adapton/adapton-reports/tree/4316da29b88f4982c7e21b694393e1c9e25efb9c/reports/030).

# Report 030 · workload card

Compare equivalent small dependency graphs within one language. For each method
use a fresh process per complete trace. Feed the v8 manifest from commit
984fe05325cd39cdd5da3b569775e38335e546a7 to plans.py. Standard Python
oracles check every output before timing. Repeat 21 times rotating the three
methods. Record monotonic nanoseconds per step. Exclude executable startup,
plan compilation, text parsing, process shutdown and answer formatting.
Charge graph construction at zero, writes and full root demand afterward.
Fresh reruns every operator from the edited inputs. See the workflow for pins.

- 300 seeded items (seed 10), with original slot IDs. Remove slot 0 then
  replace slot 107 by 753 on the sorting traces. Rebuild the affected input
  chunk outside timing and send its replacement. Cut before IDs whose upper
  hash limb has at least K trailing zeros. Preserve original boundaries after
  deletion. List plans right-fold chunk outputs. Tree plans bisect chunk ranks.
  Each internal node concatenates or stably merges ordered values. One eager
  flat answer per node. No lazy prefix demand or dynamic rechunking.
- Eight pairs of definitions. Change a0 to an integer sum then a float.
  The input tag determines the literal type. Addition checks both operand
  types. These direct edges specialize the program, bypassing trie lookup.
- Rename uses seeded terms and target slots. Derive operand spellings from
  the referenced binder records, keeping duplicate reads. Scope starts with
  104006 then 124006 then 104206. Carry the visible binder and its type.
  Both return full witness records. No text parsing or source rewriting.
- The two checkpoint plans remove and restore pivot 6 and change and restore
  the second key. Reuse the fixed partitions and range cuts. Omit publisher
  side effects and reader probes. Check hull order and stable sorted keys.
  These runs measure output computation only. No trace agreement is claimed.

## Reproduce the published sample

Use [the measured workflow](https://github.com/Adapton/adapton-reports/blob/cdc277f72ae12214629f227b8e1dbf049e978fe9/.github/workflows/030.yml)
for all three checkout revisions and build commands. The recorded jobs used
Rust 1.95.0 with Salsa 0.28.7 and OCaml 5.2.1 with Incremental v0.17.0 and
Mtime 2.2.0. The runner writes one DATA record per method and case. Save the
two job outputs as rust.log and ocaml.log. From this directory run

```sh
PYTHONPATH=/path/to/adapton-consensus/tools python3 collect.py rust.log ocaml.log
python3 build.py
```

The JSON nesting is language, workload, method, round, then step (nanoseconds).
Index 0 is the first answer. In each round sum the desired prefix before
taking its median across rounds. The quartiles are ordered samples 6 and 16.
The page contains hand-written findings specific to this sample. Review the
text when replacing data. Initial chunk lengths range from 1 to 17 with
median 3. The first two rename targets use zero-based slots 3 and 0 for the
eight-definition trace and 3 and 5 for the seventeen-definition trace.

## Four-way OCaml comparison

Keep the original three-method sample in runs.json. Run the original OCaml
revision 9128b9439407a129f1dedaabd902307f4b1c11c2 and the merged optimization
3478627001c165b2e32435f6dfe843520942afdf on the same runner with Incremental
v0.17.0 and Fresh. Both builds use the same trial.ml. Use the original binary
for Incremental and Fresh. The new run uses 24 rounds so every method starts
six rounds. Plans, edits, complete answers and timing boundaries stay the same.
The Rust comparison keeps the original 21 rounds.

To reconstruct the first edition, use commit 85c6d41dc79c5606fc1dd058cb05099ff03b0979
with the historical commands above. Its index.html is also preserved as
[original.html](../original.html). For the new OCaml sample use the
[paired workflow](https://github.com/Adapton/adapton-reports/blob/174b8bd70ac7b4630a2d1e77049bca1d5338ac95/.github/workflows/030.yml).
Save its OCaml job log as paired.log, keep the original runs.json, and run

```sh
PYTHONPATH=/path/to/adapton-consensus/tools python3 collect_ocaml.py paired.log
python3 build.py
```

The optimized file contains OCaml alone, keyed by workload, method, round
and step. Compute percentiles by linear interpolation at zero-based ranks
p × (rounds − 1). For 24 rounds this averages the two central observations
for the median. Each speedup divides the original median by the optimized
median for the same prefix or demand. Wins count paired full-trace totals
strictly below Incremental in the same round.

## Scaling extension

The original commands use the checked-in data under scaled/ when building
the combined report. See [SCALE.md](SCALE.md) for the separate experiment,
including the untimed publication probe.

## Combined edition

Run `python3 build.py` from this directory after collecting the data.
Keep reports/026/multi.json in the checkout for the historical K9
eight-name panel. The former scale.html URL preserves deep links by
forwarding to index.html. The archived original.html remains unchanged.
The main plots select the optimized series for OCaml. The earlier
series is used only by the paired revision table.
