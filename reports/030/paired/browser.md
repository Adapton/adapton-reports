# Scope after JavaScript compilation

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
runner. Neither build supplies comparable browser allocation or live
heap counters.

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

From reports/030 run the following commands.

```sh
python3 study/browser_scope.py /path/to/scope.log /path/to/sort.log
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
