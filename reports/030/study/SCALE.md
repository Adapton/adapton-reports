# Report 030 scaling workload card

Keep the original study intact. Run the same pinned release drivers on three
larger synthetic sizes per family, 120 edit steps with full demand after each.
Check every output against the Python references before timing. Rotate method
order across 12 fresh-process rounds. Time setup and initial demand together,
then input writes plus root demand. Exclude plan construction, input chunk
preparation, parsing and serialization. Keep fresh evaluation as a control.

- List and tree, unsorted and sorted, use 1024, 4096 and 8192 seeded items.
  Keep level cuts at K=6 and check K=4 and K=8 at 4096. Alternate a removal
  and a replacement at distinct original slots. Keep flat intermediate results.
- Type checking uses 64, 256 and 1024 pairs. Change an integer to a sum,
  then a float, then restore. Rename at seeds 27 and 2026 keeps binding edges
  and changes spelling at 128, 512 and 2048 definitions.
- Scope repeats the manifest's six-slot block 16, 64 and 256 times. Walk ten
  transitions in one block, then move to another. One transition changes two slots. Demand all blocks.
- Key sort uses 256, 1024 and 4096 records with stable ID tie breaks.
  Move one key and undo. Demand four ordered partitions covering all keys.
- QuickHull uses 256, 1024 and 4096 intervals of the concave parabola
  (i, -i²). Every active index belongs on the upper hull. Each dyadic interval
  splits at its midpoint by maximal vertical gap. Only odd leaf pivots are
  removed and restored. Keep all higher pivots fixed and concatenate the
  half-open segments plus the final endpoint. Check against active IDs.
  This measures gate repair, excluding pivot search, publication and readback.

The separate publication probe runs outside the timing harness.

## Replay

Run [scale030.yml](https://github.com/Adapton/adapton-reports/blob/ea19d127fda0548009cbef8a7c121676007d7ad2/.github/workflows/scale030.yml) at
ea19d127fda0548009cbef8a7c121676007d7ad2. Download the two JSONL artifacts
or save each complete job log from [run 50966609559](https://github.com/Adapton/adapton-reports/actions/runs/50966609559).
From this directory, using consensus 984fe05325cd39cdd5da3b569775e38335e546a7, run

```sh
PYTHONPATH=/path/to/adapton-consensus/tools python3 collect_scale.py rust.jsonl ocaml.jsonl
python3 build.py
```

The scripts under scaled/ are raw nanoseconds grouped by family, language,
case (family/size/K), method, round and demand. Zero in the K field means
the family has no chunk sweep. The page computes each prefix sum per round
before taking the median. Ratios divide peer and Adapton medians. Wins
compare individual paired prefixes strictly. Demand zero counts setup once.

## Checks on the plans

For 8,192 items, remove original slot 4,738 then write 754 to slot 492.
K6 cuts at the original IDs and yields 115 chunks with min/median/max
2/50/330. At 4,096 items the same statistics are 1/12/83 for K4,
2/43.5/257 for K6 and 32/245.5/1282 for K8. At 1,024 items K6 yields
18 chunks with 2/38.5/215. Seed 30 selects edit positions. The two rename
plans use their own manifest generators. At 2,048 definitions the chain
changes pair 592 twice before restoring it. Scope starts with 104006,
then 124006, then 104206. At the largest sizes, remove and restore
pivot 2,369, or move key record 2,369 and restore it. Fresh recomputes
every node in dependency order. The demand is always the entire answer.

## Endpoint reader regression

Independent of all timing data, run the endpoint030 workflow with the
consensus plan at 47ac99197c00cd7beffeb0352b83b1e41c69abbc. Use the
24 integer coordinates, remove ID 0, restore ID 0. Each state gets exactly
one stabilization. The observer returns the entire clockwise hull followed
by the first ID via a watched variable and the first ID via a direct edge.
The watched variable starts empty (encoded as −1). Check every hull and
direct read against the independent monotone chain and leftmost input.
Check the deferred path against the previous state. This is an untimed
publication test. The original pivot trace and the scaling runs are unchanged.

To regenerate the replay, save the endpoint comparison job log as
`endpoint.log` and run these commands from this directory with the
consensus checkout above. The collector validates every printed ID,
hull length and observation before joining the results to the original
integer coordinates. The Core answers come from the oracle verified by
the [cross-port job](https://github.com/Adapton/adapton-consensus/actions/runs/51094159224).

```sh
PYTHONPATH=/path/to/adapton-consensus/tools python3 collect_endpoint.py endpoint.log
python3 build.py
```

## Large type-checking chains

Repeat only the Report 030 direct small-body chain with 10,000, 20,000
and 50,000 definitions (5,000 to 25,000 pairs). Retain the seeded sample
of 40 distinct edit sites and 120 demands after the initial answer.
Replace a literal by an integer sum, change it to a float and restore it.
Inputs are tags, references are direct and the root is a flat list of all
type and diagnostic codes. Fresh rebuilds all operations for each demand.
Use the same pinned drivers and 12-round protocol as the scaling run,
raising Incremental's height ceiling from 2,048 to 32,768 in both OCaml
builds and allowing additional stack space. All cases run in Timing mode
after independent checks of the complete answers. This study has no Loop
chunking or scope trie. The polished scope experiments use a separate
workload and demand contract in Report 026.

For the large chain extension, replay [chain030.yml](https://github.com/Adapton/adapton-reports/blob/9b579f501f90ed82a9ff363a94818d247cdef701/.github/workflows/chain030.yml)
or download both job logs from [the measured run](https://github.com/Adapton/adapton-reports/actions/runs/51097310822).
With the same standard tools on PYTHONPATH, run

```sh
python3 collect_scale.py --large rust-large.log ocaml-large.log
python3 build.py
```

The first two edits target pair 4416, 8832 or 17664 respectively.
The deepest plan has 25,017 edges. Both OCaml executables get the
same height setting. No samples from the original grid are pooled
with these jobs. Individual repair medians pool post-setup steps
across rounds. The cumulative plot sums each prefix within its own
round before taking the median.

## Same-demand publication comparison

Use the merged endpoint plan at 7d039f7a0b9af1db4b90ab4d57c7727d11c4d3a8.
The 24 integer points admit two precomputed QuickHull partitions. One
presence write removes point 0, then one restores it. Repeat that pair
60 times to test warm branch reuse. There is one external request per state.
The publisher writes the full clockwise list to a distinct cell. A reader
loads the cell and returns a singleton. Check the full list plus that
singleton against the independent oracle, including the first demand.
Deliberately stale single-pass watch is a negative control. Direct
forwarding fails the cell-read requirement and has no timing line here.

OCaml 5.2, Incremental v0.17.0, adapton-ml 3478627 in Timing mode.
Fresh traverses the selected partition, stores a list in a reference
and reads it back. Adapton uses named publication and a forced reader.
Incremental uses either an explicit ordering edge and Var.latest_value
or a watched variable and two stabilizations per external request. Both
passes count. Start a process per trace, rotate order over 24 rounds,
charge graph construction at zero, input write and root demand thereafter.
Exclude plan parsing, process startup and serialization. This is a tiny,
repeated two-state experiment with no general pivot search or chunk sweep.

Reproduce with the [semantic workflow](https://github.com/Adapton/adapton-reports/blob/a8b69fe0eb711ecc984fe88f8257ca536a86571b/.github/workflows/semantic030.yml).
Download the same-demand artifact from the run linked in the report,
save semantic.json in this directory and run `python3 build.py`.
The publication table uses linear interpolation for the middle half
of the 24 round totals and sums the two stabilization passes inside
the measured request.

## Scaling the endpoint publication test

Each size gets its own Linux runner. Run the 24-point trace first on
each runner, then 10,000, 20,000 or 50,000 points. Retain the same
OCaml binary, compiler settings, 24 rounds rotating four methods, 60
removal/restoration pairs and independent oracle. The original 24-point
measurements remain separate. Compare each ratio with the 24-point
control from that job. Between-job differences include machine noise.

Generate one seeded rotation-free sample of angles per size, one point
per equal angular interval with bounded jitter on a radius 10^13 circle.
Round coordinates to integers and check strict convexity via the oracle.
Label the first two points in lexicographic coordinate order 0 and 18.
Remove 0 and restore 0 at its original position. The expected first IDs
are 0, 18, 0. Every active vertex belongs to the answer. No chunking.
The consensus plan compiler specializes both endpoint states outside
timing. Check full ordered hulls and actual reads for all 121 demands.
Keep the one-pass watched variable as the deliberately failing control.

This extends the last publication table, not the general QuickHull
performance sweep. Deliberately repeat an endpoint edit to change the
reader's answer. The measurement includes flattening and appending the
reader ID. It excludes pivot selection, plan construction and printing.
