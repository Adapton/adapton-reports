# Fixed demand and the cost of retaining a graph

This is a separate experiment on Report 030’s 100,000-key partial sort.
The original [browser protocol](browser.md) and native scorecard are unchanged.
The new client has no independent polish rating or Fresh crossover claim.

## What stays fixed

Use the [OCaml driver](https://github.com/Adapton/adapton-ml/tree/dd06c5feb18bea6c8d5a8df963532a1f51f3bf21/tools/report030)
and its K9 balanced tree. Generate 100,000 integers modulo 13,700,000 from
seeds 12345, 12346 and 12347. Slots break ties. Seed 12345 replaces slot
32736 with 11970492, then slot 93632 with 2334852. Each of 128 replacements
uses a different original position, without undo. The caller asks once before
any edit and once per edit. It requests the stable prefix through the chunk
containing rank 10,000 or 25,000. A short result triggers the fallback in
the same request. Tree shape, rank and the original chunk boundaries stay
fixed. No export or traversal of the result is charged.

For every client and seed, verify all 129 answers outside measurement.
Compare the complete input, levels and edits across builds. Check every
returned key and slot, strict order, requested rank and the number of
source items below the first original cut above that rank. The unique
ordered entries and exact count rule out omissions and duplicates.

## Which clients run

* [Adapton · stream](https://github.com/Adapton/adapton-ml/blob/dd06c5feb18bea6c8d5a8df963532a1f51f3bf21/tools/report030/demand/sorts.ml)
  repairs lazy merges and publishes a tree of named output chunks.
* [Adapton · fixed](https://github.com/Adapton/adapton-ml/blob/dd06c5feb18bea6c8d5a8df963532a1f51f3bf21/tools/report030/prefix_variants.ml)
  builds permanent leaf and join thunks. It filters leaf contents,
  retains arrays of sorted runs and publishes the prefix in one named
  leaf. An equal leaf result can stop work before the first parent merge.
  The caller loses the stream’s index into individual output chunks.
* [Incremental · structural](https://github.com/Adapton/adapton-ml/blob/dd06c5feb18bea6c8d5a8df963532a1f51f3bf21/tools/report030/demand/demand.ml)
  watches leaves, compares contents at leaves and merges, stabilizes
  and reads a trimmed array.
* [Adapton · fixed + bulk and Incremental · structural + bulk](https://github.com/Adapton/adapton-ml/blob/dd06c5feb18bea6c8d5a8df963532a1f51f3bf21/tools/report030/browser_variants.py)
  replace the array initializer in both fixed graphs with the same
  merge loop and a bulk copy of the remaining tail. Filtering, leaf
  sorting, input representation and publication can still differ.

## Timing and counts

[Two independent Linux jobs per demand](https://github.com/Adapton/adapton-ml/actions/runs/51370661504)
use OCaml 5.4.1, Incremental v0.17.0, js_of_ocaml 6.4.1, Mtime 2.2.0,
Playwright 1.55.0 and headless Chrome 159.0.8154.58. Each method runs
once in each of five positions per seed in a fresh page or process.
Alternate backend order. Charge setup after input generation, then
each edit and demand. Compare clients within the same job. Each time
is the median across rotations within a seed, then across seeds.
Take differences within each rotation before reducing repair totals.
The typical edit pools single-edit durations. Each plot treats one
Adapton method as the focus. Select a different one for pairwise leads.

Files [10% run 1](fixed-10-1.json), [10% run 2](fixed-10-2.json),
[25% run 1](fixed-25-1.json) and [25% run 2](fixed-25-2.json) store
`runs` as seed, rotation, build, method, cumulative microseconds.
`merged` records seed, method, opening items and repair items.
The counts cover entries written by merges, excluding aliased arrays,
publication, comparisons and graph operations. Read them in untimed
checks. The importer verifies equal counts across builds and between
the fixed clients for every seed. The separate
[symbol caching jobs](https://github.com/Adapton/adapton-ml/actions/runs/51370661868)
use their own controls. No timed client here uses a symbol cache.

## Space

The [space driver](https://github.com/Adapton/adapton-ml/blob/be7e9d46f7722063d527135fe8d287fab66eebce/tools/report030/prefix_space.py)
reuses the matched clients after [#49](https://github.com/Adapton/adapton-ml/pull/49)
merged. [Space jobs](https://github.com/Adapton/adapton-ml/actions/runs/51377444517)
check the answers again. Do not compare elapsed time from these passes.
MB is decimal. Live heap includes prepared inputs and runtime roots.
The reference before construction is recorded separately. The client
retains the current answer and the closures needed to edit and demand
again. The final snapshot measures a continuing session. Neither heap
measure captures peak memory or whole-process RSS.

Chrome uses fresh pages. Return to the event loop, collect garbage with
the DevTools protocol and read Runtime.getHeapUsage usedSize before
construction, after opening and after edit 128. In separate pages start
HeapProfiler allocation sampling after preparing inputs. Request a
4,096-byte sampling interval and include objects collected by minor and
major GC. Sum reported sample sizes over construction and all repairs.
Treat these as estimates. Sampling, runtime activity and JIT behavior
limit precision. Use the median of three pages per seed for each
quantity, then the median across seeds. Compare within Chrome only.
Preconstruction readings varied between about 16.66 and 19.55 MB even
with the same input. We report total post-GC heap at opening and at the
end. Subtracting a noisy baseline could swamp the difference between
systems. The small difference in final heap is relative to the entire
measured heap, including common data.

Native OCaml uses a fresh process per seed and method. Take live words
after a major collection, converted using the native word size. Subtract
the prepared-input reading of Gc.allocated_bytes from each cumulative
reading. The final allocation counter includes the opening snapshot’s
small measurement overhead. Use the median across seeds.

[10%](fixed-space-10.json) and [25%](fixed-space-25.json) store demand,
seed, method, native bytes, three Chrome heap triples and three Chrome
allocation estimates. Native fields are baseline, opening live, final live,
opening allocation and cumulative allocation. Browser heap triples give
baseline, opening and final used bytes.

## Replay

From the OCaml checkout use the dependencies in each linked workflow.
Run the timing command twice per demand on separate runners and retain
both logs. Run the space command once per demand at the space revision.

```sh
opam exec -- python3 -u tools/report030/browser_variants.py 10 --matched >time-10-1.log
opam exec -- python3 -u tools/report030/prefix_space.py 10 >space-10.log
```

From reports/030 import the corresponding logs.

```sh
for demand in 10 25
do
  for rep in 1 2
  do
    python3 study/fixed.py "/path/to/time-$demand-$rep.log" "$demand" "$rep"
  done
  python3 study/fixed.py "/path/to/space-$demand.log" "$demand"
done
python3 study/build.py
```
