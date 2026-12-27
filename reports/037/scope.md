### Does Standing improve a known polished type-checking workload?

**The published input is a sequence of bindings and variable uses.** [Report 026](https://adapton.github.io/adapton-reports/026/) established the Polished result for a fixed vocabulary and random shadowing edits. [Report 022](https://adapton.github.io/adapton-reports/022/) records native OCaml crossovers within three edits for both implementations at the sizes below. That evidence applies to the published driver. A new JavaScript build and the full Hazel checker each need their own measurements.

We reused the [pinned OCaml generator and checker](https://github.com/Adapton/adapton-ml/blob/7bcc1088bfa0c0fdfca3dd7dee7b0adeecf154b3/tools/report030/polished/scope.ml). Each slot binds an integer or Boolean, or uses the closest preceding binding of a name. The first eight slots bind integers. Each later slot has a one-in-eight chance to bind. The one-name control draws the same random numbers as the eight-name program. Seeds 17, 42 and 73 each select 64 binders with replacement, excluding the initial eight. We remove and restore each selected binder, checking the nearest binder identity and type at **every use** initially and after all 128 edits. The checker’s answer includes identity even if the newly visible binder has the same type.

@@SIZES@@

**One scheduling change.** At K = 9 the same symbol boundaries determine the chunks. General publishes the environment through a hash trie. Bespoke uses a cell per spelling. Ordinary demand forces a loop root. Standing registers the ordered steps once and drains signaled steps in source order. Both keep dynamic reads within each step. Registration counts toward opening. Fresh recomputes the scope answer each time.

**Standing can reduce opening cost without reducing repair cost.** The [CI trace](https://github.com/hazelgrove/hazel/actions/runs/52129208387) shows milliseconds for **full session / sum of repairs**, each a separate median across three seeds. Each client starts in its own process in fixed order. At 50k and 100k every incremental median beats Fresh over the session. At 10k with eight names even that crossover is uncertain. The native crossover does not transfer automatically to this build.

@@COSTS@@

**Did the difference repeat?** We ran the same compiled artifact separately on Node 24.24.0, rotating client order over three repetitions per seed. Each entry is the median of nine paired percentage changes from ordinary demand to Standing. Negative means faster. These processes ran on a different host, so the two experiments stay separate.

@@CHARTS@@

*Each bar shows a paired median change. Teal shows full sessions and orange shows repairs. Left of zero is faster. The panels have independent scales.*

@@EFFECTS@@

At 100k with eight names, General’s apparent CI gain reversed in the repeated run. Only two of nine Standing runs were faster overall. Bespoke finished sooner in six of nine, while just four of nine repair sums improved. The 50k one-name condition is more promising, with lower median repair sums for both clients in both experiments. Keep both schedules in the polishing suite and require repeatable gains before switching defaults.

**What does DefStatics do on those inputs?** We translate binders into Hazel lets and uses into sequence expressions ending in a constant. We preserve the syntax IDs of unchanged nodes, share the suffix and construct the edited term before timing. DefStatics receives the previous result. We check its merged map at each use, including the ID from the local context and the type. A separate linear scan supplies the expected answers. Source generation, oracle checks and output are outside the timers. The checks between demands can still affect caching and collection.

The [DefStatics replay](https://github.com/hazelgrove/hazel/actions/runs/52128724061) measures the initial calculation, median repair and median item counter per seed, then takes medians across seeds. The counter tracks analysis calls, excluding work such as assembling the final map.

@@DEFTABLE@@

With eight names, the typical repair rose from 83 ms at 10k slots to 1.22 seconds at 100k, even though the median number of analyzed items grew only from four to five. All 2,322 DefStatics states passed the use-by-use checks. Measure the scan, context maintenance, merging and elaboration separately before attributing that time to dependency tracking.

These are Node measurements of OCaml compiled to JavaScript in Hazel’s test profile. They exclude Chrome, parsing, debounce and painting. DefStatics maintains the editor’s merged information and elaboration. The scope kernels publish compact arrays of answers. An identical edit trace and a shared correctness test let us compare the work each performs as inputs grow. **Dividing their times would misrepresent the gain available to Hazel.** A fair replacement test must preserve the editor outputs.

[DefStatics adapter](https://github.com/hazelgrove/hazel/blob/2dfc57f9846b0d2838dcc6b85eae9e5502b35b31/.browser17/defscope.re) · [Scheduling adapter](https://github.com/hazelgrove/hazel/blob/a66d06f4922ed47e0ae773be99af66064a72dda0/.browser17/defscope.py) · [CI data](ci-scope.json) · [DefStatics data](defscope.json) · [Rotated data](rotated.json). Run [scope.py](scope.py) on each root containing the unpacked scope logs, redirecting stdout to the corresponding JSON file. Run [repeat.py](repeat.py) beside the Standing binary and stub, then summarize each trial directory separately. Combine the three arrays in trial order, omitting duplicate binder counts. [Table generation](results.py) checks every omitted index across runs.
