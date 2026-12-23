# Scope and sorting after JavaScript compilation

The unit is a complete binding and type answer for 50,000 slots. This is
the isolated scope client from Report 030. The experiment excludes editor
integration, DOM work, the renderer, network loading and worker messaging.

The generator draws uses and integer or Boolean binders from seed 17, 42
or 73. The one-name program starts with a binder. The eight-name program
binds all eight names first. Symbol levels cut the input at K9. A direct
handle omits a binder in its chunk, a demand reads the whole answer, and
the next edit restores that binder and demands again. Repeat 64 pairs.
The driver checks all slots against an independent scan at every demand
in an untimed run. It compares the complete programs, chunk starts and
edit schedules across backends before timing them.

General uses a hash trie. Bespoke uses direct cells. Both poke one
chunk and force the loop root. Incremental sets a watched input and
stabilizes its observed answer. Fresh checks all chunks. All four use
the original polished checker for each width.

Each timed trial uses a new Chrome page or native process. The clock
starts after preparing the inputs and before constructing the checker.
The last cumulative reading includes construction and all 129 demands.
Each method occupies each of four run positions once per seed. Alternate
backend order across rotations. At each edit take the median of four
rotations for each seed and then the median of the three seeds. The
independent seed totals determine pairwise wins. Chrome's performance.now
clock may quantize short intervals, so prefer session totals to individual
edit differences. These are fresh JavaScript contexts with JIT and GC costs
during the measured work. A warm editor could behave differently.

Use the release profile and standard JavaScript flags, as in the
[Hazel web build](https://github.com/hazelgrove/hazel/blob/f34c736acd68491ce9a9a29f0116c8f2d3aa582b/src/web/dune).
The [Hazel package](https://github.com/hazelgrove/hazel/blob/f34c736acd68491ce9a9a29f0116c8f2d3aa582b/hazel.opam)
sets lower bounds on OCaml and js_of_ocaml. We use the Report 030
Incremental dependency. The complete Hazel dependency graph is outside
this test. The separate native build uses a monotonic clock on the same
runner. These timing runs omit allocation and live
heap counters. The [fixed graph study](fixed.md) measures space separately.

## Full sorting as a separate control

Run the polished full-output algorithms for 100,000 keys, K9, 128
distinct replacements and a complete demand at every step. The control
uses seeds 12345–12347 and three rotations of Adapton, Incremental with
physical identity, and Incremental with structural equality. The separate
Fresh driver is absent. Keep the two fields of a stable key separate
during verification because packing them into an OCaml int can overflow
on the JavaScript backend. The generator computes the same 32-bit wrap
using Int64 before timing. Both backends omit the always-true packed
rank guard at full demand. Compare values, symbol levels and edits
exactly across targets. At every demand, verify length, strict order by
value and original slot, and agreement of every slot with the current
source. These conditions imply a complete stable permutation.

This check uses fewer seeds and a different driver around the same
sorts than the main native suite. Compare backends within this control.

## Partial sorting

The [partial sorting jobs](https://github.com/Adapton/adapton-ml/actions/runs/51361513726)
use the same three seeds, three rotations and 128 replacements as the full
sort. Each demand has its own runner with both builds. Compare systems
within each job. These trials measure elapsed time only.

* [First chunk](browser-prefix-first.json) uses K10 and asks for the first
  nonempty chunk.
* [10%](browser-prefix-10.json), [25%](browser-prefix-25.json) and
  [50%](browser-prefix-50.json) use K9. Return through the chunk containing
  the requested rank, including any work to recover from a short result.

Incremental · physical uses the default identity cutoff. Incremental · structural
sets a content comparison at every mapped leaf and merge. Both use the same
watched input, filter and observed result. The filter bound is independent of
the propagation cutoff. On both targets the fractional filter encodes a key and
slot as an exact integer in binary64. The largest value is below 2^53. A
JavaScript backend OCaml int could overflow here. The original native suite
uses machine integers, so its timings are a separate comparison.

Before timing, compare the input, symbol levels and edit schedule between
builds. At each demand check strict order by value and slot, source agreement
and coverage of the requested rank. Find the next original chunk boundary
after that rank. Count every source slot below it and check that the returned
prefix has exactly this length and contains only eligible slots.

## Repeatability

The table in the report uses the complete four-demand workflow above.
An [earlier workflow](https://github.com/Adapton/adapton-ml/actions/runs/51357910501)
stalled during OCaml setup for 10%. We added a setup timeout and repeated
all four demands without changing the driver. Here are the earlier medians
through edit 128 in ms. Each link points to the separate traces. Each
demand used a different hosted runner, so compare columns within a row.

| Demand | Target | Adapton | Incremental · physical | Incremental · structural |
|---|---|---:|---:|---:|
| [First chunk](browser-prefix-first-initial.json) | Chrome | 18.6 | 19.4 | 13.5 |
| First chunk | Native | 2.732 | 5.382 | 2.282 |
| [25%](browser-prefix-25-initial.json) | Chrome | 141.8 | 213.2 | 126.7 |
| 25% | Native | 40.041 | 162.416 | 78.484 |
| [50%](browser-prefix-50-initial.json) | Chrome | 541.2 | 711.1 | 638.7 |
| 50% | Native | 169.254 | 544.934 | 432.633 |

Use the same reducer for either workflow. Subtract the first sample from
the last within each rotation before taking medians of repair totals.

## Reproduction

Use OCaml 5.4.1, js_of_ocaml 6.4.1, Incremental v0.17.0, Mtime 2.2.0,
Playwright 1.55.0 and headless Google Chrome. From the root of
[adapton-ml](https://github.com/Adapton/adapton-ml/tree/6f9fbff2afa403518dd725aec672c2a60c67b637/tools/report030),
run each script sequentially in a clean checkout. Both generate build files
in tools/report030/browser_build. The workflows install the dependencies.

```sh
opam exec -- python3 -u tools/report030/browser.py >scope.log
opam exec -- python3 -u tools/report030/browser_sort.py >sort.log
```

For partial sorting with Chrome 159.0.8154.58 use the [prefix driver](https://github.com/Adapton/adapton-ml/tree/7b23de628dddff6c4864fed97e66ac830e7f4870/tools/report030)
and the same dependencies. Run each demand in a clean build directory.

```sh
for demand in first 10 25 50
do
  opam exec -- python3 -u tools/report030/browser_prefix.py "$demand" >"prefix-$demand.log"
done
```

From reports/030 run the following commands.

```sh
python3 study/browser_scope.py /path/to/scope.log /path/to/sort.log
for demand in first 10 25 50
do
  python3 study/browser_scope.py --prefix "$demand" "/path/to/prefix-$demand.log"
done
python3 study/build.py
```

Rows contain the scope width (scope only), seed, rotation, backend,
method and cumulative microseconds. The importer requires all check
markers and rejects incomplete rotations and nonmonotone traces.
The clock resolution in Chrome makes submillisecond differences
uncertain. Do not interpret an interval recorded as zero as free work.

The main curves use [scope](https://github.com/Adapton/adapton-ml/actions/runs/51354517652)
and [sorting](https://github.com/Adapton/adapton-ml/actions/runs/51354517322)
from the same source revision in separate jobs, both using Chrome
159.0.8154.58. An [earlier sorting replay](https://github.com/Adapton/adapton-ml/actions/runs/51353285647)
used the identical sort script before a correction to the native scope
executable path. Its [samples](browser-sort-first.json) stay separate.
For late repairs, subtract the reading at edit 96 from edit 128 in each
rotation, then take the median within each seed and across seeds.
