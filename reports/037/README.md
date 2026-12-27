# What should Hazel reuse when you edit a program?

**Adapton implementation notes · Report 037 · Work in progress · Updated 27 December 2026**

[Results](#results) · [DefStatics](#modular-editors-and-defstatics) · [Larger chains](#can-an-early-edit-stop-at-the-first-binding) · [Focused parsing](#can-hazel-avoid-rebuilding-the-unchanged-syntax) · [Standing](#does-standing-demand-help) · [Why the gap?](#why-does-focused-standing-check-an-early-edit-faster-wip) · [Recommendation](#discussion-and-recommendation) · [Reproduction](#reproduction-and-implementation-notes)

## Abstract

How much of Hazel’s response time can a better repair schedule save? We test that question at two levels. A published scope benchmark lets us change the scheduler while keeping the checker and edit trace fixed. Chrome replays include Hazel’s hidden tests, diagnostics and rendering. Standing helped some scope workloads, with mixed results across runs. In Chrome, comparing accumulated results made both loop schedules slow on early edits. Dropping those comparisons removed the stall. DefStatics still led when Standing replayed every binding’s writes. Reusing the finished body gave Standing a checking advantage on early edits across the tested chains. The advantage did not always carry through to the frame. The diagnostic payloads and elaborated expressions agreed in both editor cells on the tested traces. Parsing just the edited expression also helped DefStatics. In a separate experiment, DefStatics handled the visible chain more cheaply while Standing saved work inside the hidden tests. This evidence concerns fixed binding order and short edit sequences.

## Introduction

Imagine finishing an example about algebraic data types. You type `response` into the final hole, erase it, and type `true`. Earlier type declarations still mean the same thing. Rechecking them takes time, but changing their checker cannot remove the pause before Hazel starts. Now undo the edit. Hazel may already have everything it needs to show the previous diagnostics.

What does reuse save inside the checker? How much reaches the editor? Does a faster response to the last key come at the expense of the keys before it? And when the editor keeps asking for the same result, is there a cheaper way to schedule repairs?

## Techniques and experimental setup

The browser studies use instrumented release builds of [Hazel dev cf00c94](https://github.com/hazelgrove/hazel/commit/cf00c94ecb05d662b7169ce8bd24511375e66fdf) and [Adapton-ML f9d9d54](https://github.com/Adapton/adapton-ml/tree/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0). Each comparison uses the same build for its arms.

- **dev** retains Hazel’s existing whole-program cache and 225 ms delay. Calling this a fresh checker would overstate the baseline cost.
- **History** saves up to three validated versions. The tutorial checks both the user program and a version stitched to hidden tests. A hit can bypass the delay. Reusing the hidden result requires matching both input snapshots, wrapper mode and result identities. Misses follow the normal path.
- **Adapton 225** adds named memoization of value and type definitions to History. Each tutorial cell has its own namespace. The key includes the syntax, ancestors, environment, incoming information map, probe IDs and filter state. Hazel still checks the body and completes the surrounding diagnostics. This favors late edits. Early changes can invalidate a suffix even if the binding is unused.
- **Adaptive** keeps those changes and chooses a delay from the recent scheduling interval and measured checker cost. The delay in milliseconds is `min(225, round(max(85, 1.4 × gap) + min(65, cost)))`. The smoothed interval resets on a pause of at least 225 ms. The most recent sample has weight 40% for gaps and 25% for cost.

Each scripted session starts in a fresh headless Chrome context. It includes a typing burst, a correction burst, an edit immediately undone, five spaced changes, undo beyond the cache, redo and edits that fork history. We compare source hashes and counts of errors and warnings in both cells at each of 18 checkpoints. Matching counts can hide different messages, locations, types or elaborations.

**Reading the measurements.** Whole-burst latency starts at the first keydown. Last-key latency starts at the last keydown. Both stop after two animation callbacks following the final forced tutorial refresh, a proxy for visible diagnostics. Active time sums these first-key intervals across actions, including typing gaps. It excludes app startup, paste, idle guards and explicit collection. CPU sums Chrome process CPU deltas through a 300 ms quiet guard after each action. Multiple cores can contribute. A refresh completed before the final key is counted as superseded, even when it gave useful intermediate feedback. A repeat is an extra completion after the last key. Neither counter proves an entire check was wasted.

## Results

### Does Standing improve a known polished type-checking workload?

**The published input is a sequence of bindings and variable uses.** [Report 026](https://adapton.github.io/adapton-reports/026/) established the Polished result for a fixed vocabulary and random shadowing edits. [Report 022](https://adapton.github.io/adapton-reports/022/) records native OCaml crossovers within three edits for both implementations at the sizes below. That evidence applies to the published driver. A new JavaScript build and the full Hazel checker each need their own measurements.

We reused the [pinned OCaml generator and checker](https://github.com/Adapton/adapton-ml/blob/7bcc1088bfa0c0fdfca3dd7dee7b0adeecf154b3/tools/report030/polished/scope.ml). Each slot binds an integer or Boolean, or uses the closest preceding binding of a name. The first eight slots bind integers. Each later slot has a one-in-eight chance to bind. The one-name control draws the same random numbers as the eight-name program. Seeds 17, 42 and 73 each select 64 binders with replacement, excluding the initial eight. We remove and restore each selected binder, checking the nearest binder identity and type at **every use** initially and after all 128 edits. The checker’s answer includes identity even if the newly visible binder has the same type.

| Slots | Binders 17 | Binders 42 | Binders 73 | Chunks |
|:---|---:|---:|---:|---:|
| 10,000 | 1,272 | 1,215 | 1,259 | 21 |
| 50,000 | 6,256 | 6,173 | 6,218 | 97 |
| 100,000 | 12,617 | 12,386 | 12,460 | 201 |

**One scheduling change.** At K = 9 the same symbol boundaries determine the chunks. General publishes the environment through a hash trie. Bespoke uses a cell per spelling. Ordinary demand forces a loop root. Standing registers the ordered steps once and drains signaled steps in source order. Both keep dynamic reads within each step. Registration counts toward opening. Fresh recomputes the scope answer each time.

**Standing can reduce opening cost without reducing repair cost.** The [CI trace](https://github.com/hazelgrove/hazel/actions/runs/52129208387) shows milliseconds for **full session / sum of repairs**, each a separate median across three seeds. Each client starts in its own process in fixed order. At 50k and 100k every incremental median beats Fresh over the session. At 10k with eight names even that crossover is uncertain. The native crossover does not transfer automatically to this build.

| Slots / names | Fresh | General | Standing G | Bespoke | Standing B |
|:---|---:|---:|---:|---:|---:|
| 10k / 1 | 26.3 / 24.8 | 22.3 / 14.1 | 20.6 / 13.5 | 16.9 / 10.2 | 17.1 / 10.1 |
| 10k / 8 | 27.2 / 25.9 | 27.9 / 18.5 | 28.2 / 18.7 | 28.3 / 19.7 | 27.4 / 19.3 |
| 50k / 1 | 123.3 / 118.5 | 34.2 / 15.7 | 36.3 / 15.0 | 30.6 / 13.3 | 30.3 / 11.7 |
| 50k / 8 | 128.7 / 121.4 | 46.5 / 21.6 | 38.7 / 20.4 | 47.7 / 24.1 | 43.3 / 22.1 |
| 100k / 1 | 241.6 / 237.2 | 40.5 / 14.7 | 37.8 / 14.0 | 36.3 / 12.0 | 32.0 / 11.2 |
| 100k / 8 | 245.3 / 240.8 | 54.3 / 22.3 | 47.2 / 19.1 | 56.5 / 20.8 | 53.7 / 21.9 |

**Did the difference repeat?** We ran the same compiled artifact separately on Node 24.24.0, rotating client order over three repetitions per seed. Each entry is the median of nine paired percentage changes from ordinary demand to Standing. Negative means faster. These processes ran on a different host, so the two experiments stay separate.



| Slots / names | General full | General repair | Bespoke full | Bespoke repair |
|:---|---:|---:|---:|---:|
| 10k / 1 | +10.4% | +0.7% | -9.7% | +3.7% |
| 10k / 8 | -6.7% | -2.0% | -23.7% | -5.8% |
| 50k / 1 | -3.0% | -11.6% | -18.7% | -9.8% |
| 50k / 8 | -20.7% | -6.7% | -1.3% | +13.4% |
| 100k / 1 | +4.6% | +0.4% | -7.0% | -11.4% |
| 100k / 8 | +5.8% | +4.7% | -15.1% | +2.1% |

At 100k with eight names, General’s apparent CI gain reversed in the repeated run. Only two of nine Standing runs were faster overall. Bespoke finished sooner in six of nine, while just four of nine repair sums improved. The 50k one-name condition is more promising, with lower median repair sums for both clients in both experiments. Keep both schedules in the polishing suite and require repeatable gains before switching defaults.

**What does DefStatics do on those inputs?** We translate binders into Hazel lets and uses into sequence expressions ending in a constant. We preserve the syntax IDs of unchanged nodes, share the suffix and construct the edited term before timing. DefStatics receives the previous result. We check its merged map at each use, including the ID from the local context and the type. A separate linear scan supplies the expected answers. Source generation, oracle checks and output are outside the timers. The checks between demands can still affect caching and collection.

The [DefStatics replay](https://github.com/hazelgrove/hazel/actions/runs/52128724061) measures the initial calculation, median repair and median item counter per seed, then takes medians across seeds. The counter tracks analysis calls, excluding work such as assembling the final map.

| Slots / names | Initial ms | Typical repair ms | Items analyzed per repair |
|:---|---:|---:|---:|
| 10k / 1 | 567.3 | 93.2 | 6.0 |
| 10k / 8 | 456.3 | 83.3 | 4.0 |
| 50k / 1 | 2,350.9 | 531.5 | 5.0 |
| 50k / 8 | 1,752.2 | 423.7 | 5.0 |
| 100k / 1 | 4,307.6 | 1,212.3 | 5.0 |
| 100k / 8 | 4,083.5 | 1,217.7 | 5.0 |

With eight names, the typical repair rose from 83 ms at 10k slots to 1.22 seconds at 100k, even though the median number of analyzed items grew only from four to five. All 2,322 DefStatics states passed the use-by-use checks. Measure the scan, context maintenance, merging and elaboration separately before attributing that time to dependency tracking.

These are Node measurements of OCaml compiled to JavaScript in Hazel’s test profile. They exclude Chrome, parsing, debounce and painting. DefStatics maintains the editor’s merged information and elaboration. The scope kernels publish compact arrays of answers. An identical edit trace and a shared correctness test let us compare the work each performs as inputs grow. **Dividing their times would misrepresent the gain available to Hazel.** A fair replacement test must preserve the editor outputs.

[DefStatics adapter](https://github.com/hazelgrove/hazel/blob/2dfc57f9846b0d2838dcc6b85eae9e5502b35b31/.browser17/defscope.re) · [Scheduling adapter](https://github.com/hazelgrove/hazel/blob/a66d06f4922ed47e0ae773be99af66064a72dda0/.browser17/defscope.py) · [CI data](ci-scope.json) · [DefStatics data](defscope.json) · [Rotated data](rotated.json). Run [scope.py](scope.py) on each root containing the unpacked scope logs, redirecting stdout to the corresponding JSON file. Run [repeat.py](repeat.py) beside the Standing binary and stub, then summarize each trial directory separately. Combine the three arrays in trial order, omitting duplicate binder counts. [Table generation](results.py) checks every omitted index across runs.


### What did Adapton itself save?

**About four milliseconds of checker work per forward action compared with History.** The fixed-delay experiment replayed an evaluator, dot product, grouping and algebraic data types. Four trials per program gave 144 forward actions per arm, excluding history navigation and immediate undo. These are means in milliseconds.

| Checker at 225 ms | Checker work | Last key to frame |
|---|---:|---:|
| dev | 30.19 | 337.23 |
| History | 30.64 | 338.21 |
| Adapton 225 | 26.51 | 335.54 |

Adapton reduced checker work by 13.5% versus History and 12.2% versus dev. The last-key difference against dev was only 1.69 ms. Including all typing gaps, forward time rose 0.4% against dev. Checker work sums calls throughout an action. It cannot be subtracted from the last-key interval to infer rendering cost.

### Why is undo so much faster?

**Most of the saving comes from bypassing the wait on a validated restore.** On a separate generated 400-definition chain, median undo in the repeat run took 280.2 ms on dev, 64.3 ms with immediate reuse of the user answer and 48.7 ms with both answers. Forward edits took 389.5, 398.9 and 393.4 ms respectively. This experiment used no per-definition Adapton memoization.

### Can we just shorten the timer?

**The shortest fixed timer made the complete burst slower.** The original four programs ran five rotated trials apiece at a 65 ms requested pause. Times are medians. CPU and completion counts cover 40 bursts per arm.

| Policy | Spaced edit ms | Whole burst ms | Last key ms | CPU s | Superseded | Repeats |
|---|---:|---:|---:|---:|---:|---:|
| dev | 323 | 730 | 335 | 59.16 | 0 | 10 |
| Adapton 225 | 316 | 714 | 330 | 59.02 | 0 | 10 |
| Adapton 100 | 206 | 637 | 213 | 90.99 | 102 | 15 |
| Adapton 50 | 153 | 806 | 162 | 117.95 | 317 | 35 |
| Adaptive | 188 | 612 | 220 | 59.39 | 4 | 10 |

At 50 ms, actual median key spacing grew from 68 to 133 ms. At 100 ms, the ADT program accounted for 97 of the 102 early completions. The lower median hid a rise in aggregate burst time from 36.4 to 43.9 seconds. Adaptive finished the mixed replay in 78.9 active seconds against 137.7 for dev, a 42.7% reduction for the combined changes. Forward actions alone saved 24.4%.

### What changes on bigger programs?

**History remains faster, but adaptive scheduling can cost more CPU.** We repeated the same end-of-program edit on the ADT, polymorphism and color configuration sources. The first two end in holes. The last gets a sequence and a hole. The driver types `response`, then erases it and types `true`. Canonical printed lengths are 7,968, 7,180 and 20,716 characters. Pasting can normalize source. We verified the same printed program across policies, not equivalence to loading each file in its native UI.

Four requested pauses, three rotated trials and three programs give 36 sessions, 648 checkpoints and 72 bursts per arm. Spaced and history columns are medians. History includes undo and redo. Forward and mixed columns sum active intervals. Heap is median final main-isolate JS heap after two explicit collections. It excludes workers, native allocations and backing stores.

| Policy | Spaced ms | History ms | Forward s | Mixed s | CPU s | Heap MiB |
|:---|---:|---:|---:|---:|---:|---:|
| Adapton 225 | 438.9 | 65.0 | 290.3 | 335.1 | 545.8 | 184.3 |
| Adaptive | 349.4 | 63.9 | 270.8 | 307.9 | 582.5 | 178.7 |
| dev | 435.2 | 302.4 | 293.4 | 400.6 | 581.3 | 169.5 |

Against dev, the combined policy changed forward time by -7.7%, mixed time by -23.1% and mixed CPU by +0.2%. It beat dev on mixed time in 35 of 36 paired sessions. Medians over different programs can obscure large individual differences.

| Policy | Whole ms | Last ms | p95 ms | CPU s | Early | Repeats | Calls |
|:---|---:|---:|---:|---:|---:|---:|---:|
| Adapton 225 | 2066.8 | 480.1 | 620.6 | 287.6 | 194 | 1 | 6504 |
| Adaptive | 2356.8 | 453.4 | 779.6 | 327.4 | 277 | 7 | 7053 |
| dev | 2326.9 | 477.1 | 647.7 | 295.0 | 198 | 1 | 6518 |

Whole and last are medians. The p95 is the nearest-rank last-key latency. Calls count all instrumented Statics.mk calls, including auxiliary work. The adaptive burst CPU change was +11.0%. At 140 ms the extra work is especially visible. The polymorphism program alone rose from 11.36 to 24.86 CPU seconds. At 260 ms, some intermediate feedback is likely desirable.



| Pause ms | Policy | Actual gap ms | Frame ms | Whole ms | Last ms | CPU s | Early |
|:---|---:|---:|---:|---:|---:|---:|---:|
| 25 | Adapton 225 | 84.7 | 118.8 | 1177.0 | 436.9 | 44.4 | 2 |
| 25 | Adaptive | 88.8 | 118.2 | 1140.7 | 386.8 | 49.3 | 6 |
| 25 | dev | 85.9 | 120.2 | 1163.3 | 444.6 | 47.5 | 4 |
| 65 | Adapton 225 | 121.8 | 132.0 | 1646.1 | 513.8 | 58.2 | 9 |
| 65 | Adaptive | 130.3 | 137.3 | 1665.3 | 492.9 | 67.7 | 19 |
| 65 | dev | 126.8 | 126.5 | 1615.2 | 528.8 | 57.3 | 9 |
| 140 | Adapton 225 | 142.9 | 104.0 | 2074.8 | 478.9 | 58.5 | 28 |
| 140 | Adaptive | 145.6 | 109.2 | 2362.0 | 431.4 | 80.6 | 77 |
| 140 | dev | 142.8 | 98.2 | 2327.1 | 477.4 | 61.0 | 26 |
| 260 | Adapton 225 | 382.5 | 106.8 | 4067.3 | 410.9 | 126.5 | 155 |
| 260 | Adaptive | 350.4 | 97.2 | 3728.3 | 336.9 | 129.9 | 175 |
| 260 | dev | 384.4 | 104.7 | 4200.5 | 431.4 | 129.1 | 159 |

Each row covers 18 bursts. The driver pauses after the browser accepts a key. Actual gap is median keydown spacing. Frame is median time to the edit’s double animation callback. A blocked main thread can stretch both. No Chrome processes exited during these bursts. One exited during another action, so mixed CPU can undercount.

The color example recorded **zero memo requests**. It tests scheduling and fallback behavior and supplies no evidence of definition reuse. The ADT example recorded reuse. Per-program calls and counts are available in [stress.json](stress.json).

### Does the checker enable the shorter delay?

**The timer alone explains most of the isolated-edit saving.** In a separate four-arm [control run](https://github.com/hazelgrove/hazel/actions/runs/52075762341) the same three programs ran at 65 and 140 ms, with four rotated trials. Each arm includes 24 sessions and 48 bursts. The timer-only arm keeps dev’s checker and history behavior. The combined arm adds both History and Adapton. This experiment cannot separate those two changes from each other.

| Policy | Spaced ms | Whole burst ms | Last key ms | Burst CPU s | Early | Mixed s | Mixed CPU s |
|---|---:|---:|---:|---:|---:|---:|---:|
| dev | 419 | 1547 | 458 | 118.78 | 14 | 224.92 | 287.66 |
| dev + timer | 322 | 1998 | 420 | 164.36 | 114 | 206.53 | 324.54 |
| Adapton 225 | 417 | 1572 | 450 | 118.59 | 16 | 183.07 | 272.67 |
| Adaptive | 323 | 1957 | 423 | 156.97 | 105 | 174.60 | 302.22 |

Compared with Adapton 225, Adaptive saved 4.6% of mixed active time and used 10.8% more mixed CPU. The burst CPU premium was 32.4%. The largest problem was the 140 ms pause, where the combined arm completed 77 early refreshes against 8 for Adapton 225. These runs argue for **keeping the fixed delay as a control and withholding the current adaptive policy from default use**. A useful follow-up would lengthen the delay during sustained bursts and test whether it preserves isolated-edit gains.

The median final post-collection heap was 122.3 MiB on dev, 150.2 with the timer alone, 116.8 for Adapton 225 and 147.4 for Adaptive. Different timings can leave different live editor state. These are snapshots, not a bound on retained graph memory. One process exited outside bursts in Adaptive. [Driver](https://github.com/hazelgrove/hazel/blob/da921fd9549694ef589e57910cbbe08717853d31/.browser17/debounce_sessions.py) · [Control measurements](control.json). The run reuses the instrumented dev release built for the standalone rule experiment. Apply `summarize.py` to the six control artifact folders.

### What happened when we tried Gnome World?

**The standalone files exposed a compatibility problem.** We pasted [Folk.hz](https://github.com/matthewhammer/hazeljs-examples/blob/dc4751e10b580e98f58d5226b8d3071190a434c1/world/rules/Folk.hz) and [Plan.hz](https://github.com/matthewhammer/hazeljs-examples/blob/dc4751e10b580e98f58d5226b8d3071190a434c1/world/rules/Plan.hz) into the same tutorial harness with a trailing sequence and hole. The source retained the hole marker before `true`. After correction, Folk still had 354 user errors and Plan had 121. Neither recorded any definition-memo requests. The source import, language version and missing application environment are potential contributors. We did not isolate their individual effects.

For completeness, these are **error-recovery timings only** for four requested pauses and four rotated trials per file, 64 bursts per policy. The observed median gaps exceed a second. The scripts could not sustain the target cadence on these inputs.

| Policy | Gap ms | Whole burst ms | Last key ms | Burst CPU s | Early | Repeats |
|---|---:|---:|---:|---:|---:|---:|
| dev | 1220 | 14455 | 2898 | 1987 | 516 | 26 |
| dev + timer | 1194 | 14491 | 4056 | 1961 | 505 | 40 |
| Adapton 225 | 1178 | 14381 | 4047 | 1979 | 509 | 40 |
| Adaptive | 1166 | 14296 | 3528 | 1953 | 472 | 33 |

The [Gnome World run](https://github.com/hazelgrove/hazel/actions/runs/52070993302) saved all 128 sessions. The Folk 25 ms job was cancelled after writing its 16 rows. We validated all eight artifacts locally with the same summary script. [Aggregates](gnome.json) · [Input driver](https://github.com/hazelgrove/hazel/blob/07385013575eff63f98fbc630c704646675f7931/.browser17/debounce_sessions.py). No game performance claim follows from these timings.


## Modular Editors and DefStatics

[Modular Editors #2469](https://github.com/hazelgrove/hazel/pull/2469) is a serious alternative. [DefStatics](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re) tracks which items use changed bindings, can analyze individual module members and maintains a merged editor result. Its specialized invalidation logic is valuable when an early edit leaves many later definitions independent. Adapton offers a reusable engine for dependency tracking, but the integration still has to choose safe names, inputs and output boundaries.

### Why did the hidden tests keep missing?

Hazel stitches the user program into `let answer = … in …` for the hidden tests. The wrapper received 18 different IDs in each 18-action session. A miss at that boundary could check the entire user program twice, once to probe recursion and again to check the definition. The original memo disabled nested reuse while processing the binding.

We tagged the actual wrapper by ID and timed executions by binding and tutorial cell. Across 54 forward actions on the evaluator, dot product and grouping examples, **the wrapper occupied 13.42 of 13.45 ms of measured top-level misses per action**. The probe alone took 7.16 ms. Two changes isolate that work.

- **Prune** skips the wrapper’s recursion probe only when the existing function-count test already rules out recursion.
- **Nested** keeps the synthetic IDs stable within a single tutorial context, rebuilds the wrapper with the current program and gives its probe and main pass distinct memo namespaces. The outer calculation still runs. This prototype assumes one tutorial per browser context.
- **Combined** does both. The 54 wrapper executions now took **1.04 ms per action** including any children. The probe ran zero times. On the 100-definition chain the same change reduced wrapper time from 7.92 to 3.41 ms. Nested times overlap the parent and must not be added to it.

### How much reached the editor?

The [Chrome replay](https://github.com/hazelgrove/hazel/actions/runs/52126101847) used the same Modular Editors base, debounce and history for all six timed modes. We rotated six trials per program, plus two separate profiling trials per instrumented mode. Each row below covers 162 forward actions and 18 mixed sessions on the three repository examples. The final column is mean forward statics time on the separate chain. Last key measures through the frame callbacks. CPU is approximate because one DefStatics process disappeared between samples. Heap is the median after collection.

| Mode | Statics ms | Last key ms | Mixed s | CPU s | Heap MiB | Chain ms |
|---|---:|---:|---:|---:|---:|---:|
| Whole | 25.72 | 330.86 | 6.280 | 5.36 | 75.59 | 20.69 |
| DefStatics | 15.71 | 319.62 | 6.116 | 4.93 | 75.32 | 11.83 |
| Binding memos | 20.66 | 326.61 | 6.193 | 5.08 | 76.78 | 18.84 |
| Prune | 14.82 | 320.46 | 6.116 | 4.90 | 76.74 | 16.41 |
| Nested | 8.42 | 311.34 | 5.992 | 4.63 | 71.37 | 17.62 |
| Combined | 7.96 | 311.56 | 5.990 | 4.60 | 71.09 | 15.64 |

Combined finished sooner than DefStatics in 18 of 18 paired repository sessions and two of six chain sessions. The examples saved about half the statics time and 2.1% of mixed time. No intermediate or repeated refresh was recorded during the repository bursts. Most of the improvement came from exposing the nested dependencies. The separate chain changes the ranking.

The programs are small. In the evaluator (1,016 characters) the final argument changes from `0` to `12345` to `12367`. Dot product (1,100) extends `result` to `resultvalue` and deletes the suffix. Grouping (1,488) changes `name` to `age` to `quiz1`. The chain (1,861) replaces the final `5` with the same digits as the evaluator. Each replay includes slower edits and branching history. At all 2,880 checkpoints in 160 sessions the source hashes, action kinds, keys and diagnostic counts matched the reference. Six additional mutation sessions checked an error from changing the middle definition to a Boolean, its correction, undo and redo. These checks cannot certify all type information or elaborations.

[Integration](https://github.com/hazelgrove/hazel/blob/52b24f014a367e2e94451d0491f24465d54d66d4/.browser17/misses.py) · [Browser driver](https://github.com/hazelgrove/hazel/blob/52b24f014a367e2e94451d0491f24465d54d66d4/.browser17/miss_sessions.py) · [Summary](misses.py) · [Results by program and binding](misses.json). Run `python3 misses.py rows > misses.json` on the five unpacked artifacts.

### What happens at the beginning of a longer chain?

The [size sweep](https://github.com/hazelgrove/hazel/actions/runs/52128363869) uses a 4 MiB V8 stack. In each position we append 2 and 3, undo, redo and append 4. The final expression comes first, then the initial `a0 = 1`. These edits preserve the type. Wide programs put six conditionals into each second definition. Each entry gives **mean statics / last-key milliseconds** for nine forward actions at that position, excluding history actions. These generated chains are a stress test separate from the published scope workload.

| Definitions | Position | DefStatics | Binding memos | Combined |
|---|---|---:|---:|---:|
| 100 | Final | 12.6 / 346 | 20.2 / 356 | 13.9 / 355 |
| 100 | First | 8.8 / 342 | 95.2 / 426 | 165.5 / 499 |
| 400 | Final | 39.4 / 413 | 65.3 / 494 | 45.6 / 420 |
| 400 | First | 31.9 / 382 | 3,419 / 3,802 | 6,804 / 7,194 |
| 100 wide | Final | 50.0 / 446 | 112.9 / 540 | 74.4 / 486 |
| 100 wide | First | 36.2 / 376 | 1,468 / 1,838 | 2,893 / 3,263 |

The first definition is a serious regression for the full-context memo design. A changed early input can affect the accumulated environment and map passed into later memos. To separate invalidation from comparison cost we need to time equality and count actually changed bindings. A timing difference alone cannot identify the cause.

The 1,000- and 2,500-definition chains timed out waiting for a refresh during the first binding-memo trial. The 400- and 1,000-definition wide programs completed the final-expression sequence, then timed out during the first-definition sequence in that same mode. The driver stops a case on failure. The other modes therefore have no paired result at those sizes. The 90-second wait limit is a harness setting, not a measured latency. [Driver](https://github.com/hazelgrove/hazel/blob/9093e1734e495f56104c5edbc8554885dd9d0ea4/.browser17/scale.py) · [Summary](scale.py) · [Data](scale.json). Run `python3 scale.py rows > scale.json` on the seven unpacked artifacts.

### Does Standing help once the wrapper exposes nested bindings?

**The early edit dominates in the original build.** On the 400-definition chain, Standing spent 54.6 ms checking an edit at the end and 30.5 seconds checking one at the beginning. Ordinary prefix repair took almost the same time in both positions. DefStatics needed 63.0 ms and 51.8 ms respectively. Even the small advantage in final-expression statics disappears by the time the frame arrives.

In this [matched build](https://github.com/hazelgrove/hazel/actions/runs/52132792769), Combined retains the two wrapper changes with ordinary binding memos. Prefix and Standing retain both changes and group consecutive value bindings in the user program and nested passes. The outer wrapper stays on the direct path. The comparison that isolates scheduling is **Prefix versus Standing**. Both use identical input cells, steps and accumulated maps. They differ in how they find the next step to execute. DefStatics uses the branch’s own compositional checker.

The three small examples contribute four rotated trials each, 108 forward actions per mode. The last column reports the 100-definition chain separately. As before, the table shows means except for median heap. One process disappeared during Prefix CPU sampling. Compare modes within this build because runner speeds differ across runs.

| Mode | Statics ms | Last key ms | Mixed s | CPU s | Heap MiB | Chain ms |
|---|---:|---:|---:|---:|---:|---:|
| DefStatics | 22.76 | 344.88 | 6.401 | 6.47 | 75.38 | 7.62 |
| Combined | 11.37 | 334.43 | 6.250 | 6.05 | 71.18 | 8.77 |
| Prefix | 10.64 | 334.67 | 6.247 | 6.03 | 71.27 | 7.64 |
| Standing | 10.90 | 335.94 | 6.261 | 6.14 | 71.30 | 7.67 |

All three Adapton modes executed 124 bindings across the repository forward actions and 36 on the chain. The 64 sessions matched at all 1,152 checkpoints, and the four additional mutation sessions passed the same error and history checks. The mixed-session difference between the two loop schedules was about 14 ms over six seconds on the repository examples.

The [edit-location replay](https://github.com/hazelgrove/hazel/actions/runs/52134721468) repeats the first and final edits above in four rotated trials per program. Each cell shows **mean statics / last-key milliseconds** over twelve forward actions. The 48 sessions agreed on sources, keys, action kinds and diagnostic counts at all 480 checkpoints, including undo and redo.

| Definitions | Position | DefStatics | Combined | Prefix | Standing |
|---|---:|---:|---:|---:|---:|
| 100 | Final | 11.6 / 344 | 14.4 / 341 | 10.5 / 328 | 10.6 / 338 |
| 100 | First | 7.8 / 330 | 153.3 / 477 | 408.4 / 729 | 407.9 / 729 |
| 400 | Final | 63.0 / 614 | 69.4 / 626 | 55.1 / 610 | 54.6 / 615 |
| 400 | First | 51.8 / 465 | 10352.0 / 10796 | 30587.7 / 31054 | 30469.1 / 30930 |
| 100 wide | Final | 79.0 / 650 | 105.7 / 716 | 102.3 / 720 | 104.5 / 714 |
| 100 wide | First | 59.1 / 553 | 4969.4 / 5506 | 11907.9 / 12444 | 11898.7 / 12436 |

[Integration](https://github.com/hazelgrove/hazel/blob/81084cc0e006f96624f411afa1b98a31e926cf62/.browser17/schedule.py) · [Early-edit driver](https://github.com/hazelgrove/hazel/blob/392ea8854ea679d90a2e69a0bd3c394d8d8fec62/.browser17/early.py) · [Validated replay](https://github.com/hazelgrove/hazel/actions/runs/52139483031) · [Session data](hybrid.json) · [Edit-location data](early.json). Run `python3 misses.py hybrid --standing` and `python3 scale.py early --standing` with the corresponding artifacts in separate directories.

### Where did the 30 seconds go?

**Both schedules spent about 99% of checking time testing equality.** The expensive comparisons all returned unequal. Standing changed how Hazel found the next step, while each step still passed on the growing context, information map and list of earlier results.

We [profiled the same Chrome build](https://github.com/hazelgrove/hazel/actions/runs/52143112123) on one first-definition edit per mode. After five actions at the end of the 400-definition chain, the driver changed `a0 = 1` to `a0 = 12`. The type stayed the same. All four modes agreed on the source hashes and diagnostic counts at all six checkpoints. These are individual observations with profiling enabled. The earlier table gives the repeated timings.

| Mode | Statics ms | Adapton equality ms | Expensive calls | Equal results among those calls | Key to frame ms |
|---|---:|---:|---:|---:|---:|
| DefStatics | 50.1 | — | — | — | 451.5 |
| Combined | 8,121.9 | 8,019.6 | 800 | 0 | 8,528.5 |
| Prefix | 25,072.3 | 24,834.8 | 2,396 | 0 | 25,545.5 |
| Standing | 24,356.9 | 24,092.8 | 2,396 | 0 | 24,809.0 |

The timer covers Adapton comparisons after the identity check. DefStatics bypasses that hook. The expensive group consists of ten-field arguments for Combined and two-field values for the loops. Standing spent 24,088.9 ms on the latter. Its 804 three-field comparisons took only 3.9 ms and found 798 matches. A blanket change to equality would discard useful input reuse. The profile groups values by arity, so it cannot separate time spent walking the map from time spent walking other fields.

All three Adapton modes ran 801 binding analyses. In the next replay we test the comparison cost separately by signaling a change whenever a loop step produces a fresh result. Then we can ask whether a binding needs the incoming map to compute its answer and whether Hazel can replace individual results without rebuilding the whole list. Reusing a binding requires preserving the current map and validating everything the binding read. Identical error counts alone cannot establish that property.

[Profiling driver](https://github.com/hazelgrove/hazel/blob/e3b2170ee3f27688f49db158296c9023ad8e7096/.browser17/cost37.py) · [Counters](profile37.json) · [Validation](profile37.py). Run `python3 profile37.py sessions-chain400-65` on the unpacked artifact. Each counter gives calls, elapsed milliseconds and equal results.

### Can we avoid comparing the accumulated result?

We changed the [compiled browser driver](https://github.com/hazelgrove/hazel/blob/376ec73e3b63741f44961065f6537901c6846a70/.browser17/cost37.py) for the [matched replay](https://github.com/hazelgrove/hazel/actions/runs/52144709428). Each loop signals every freshly produced step result as changed. The input cells keep structural equality. This can cause extra work if a recomputed step would have returned an equal answer. We tried two further changes independently and together under Standing.

- **Reuse** leaves the incoming information map out of the binding key. It still compares the entire context, syntax, ancestors, probes and filter state. A hit replays the previous binding’s recorded writes onto the current map. We retain a candidate only when those writes reach the returned map.
- **Slots** keeps a result list for the lifetime of the schedule and replaces each computed entry in place. It removes the reverse-list history from the step result. The editor still walks the list and finishes the enclosing expressions.

This is a probe for the generated chain of integer definitions. The write log cannot establish that an arbitrary binding never read the incoming map. The list assumes a single immediate consumer. Both assumptions need further tests before using these changes in an editor.

**Avoiding the deep comparison removed the multi-second delay. DefStatics still led on early edits.** The six Standing checks at the beginning ranged from 85.3 to 92.6 ms. The six DefStatics checks ranged from 41.2 to 61.6 ms. This comparison uses a different run from the 30-second measurement, so the times show the scale of the change across builds. The same-run comparison below measures what remains.

| Mode | First ms | Final ms | Undo or redo ms | Heap MiB |
|---|---:|---:|---:|---:|
| DefStatics | 48.1 / 475 | 59.0 / 613 | 50.0 / 394 | 101.66 |
| Prefix | 87.1 / 524 | 55.4 / 586 | 70.3 / 411 | 101.49 |
| Standing | 89.1 / 522 | 54.8 / 617 | 69.8 / 429 | 100.88 |
| Standing + Reuse | 89.4 / 534 | 55.3 / 618 | 70.3 / 429 | 100.91 |
| Standing + Slots | 86.4 / 529 | 55.3 / 605 | 69.6 / 408 | 100.85 |
| Standing + both | 88.5 / 520 | 55.9 / 586 | 67.5 / 405 | 100.84 |

Each timing cell gives mean statics / last-key-to-frame milliseconds. Two rotations per mode contributed six forward edits at each location and eight history actions across both locations. Heap is the median JavaScript heap after collection at session end. All 120 checkpoints matched on source hashes and diagnostic counts, with one refresh per action. The short sessions cannot establish a memory advantage or a sustained crossover.

**The first reuse attempt had zero hits.** Every loop variant still ran 801 binding analyses per early edit and one per final edit. Slots saved 2.7 ms of early checking on average relative to Standing, while the mean frame arrived 7.5 ms later. The trials give little evidence that list assembly alone matters to someone typing. At the end of the program, Standing also checked faster than DefStatics but painted slightly later.

[Paired measurements](repair37.json) · [Validation](repair37.py). Run `python3 repair37.py sessions-chain400-65` on this run’s unpacked artifact.

### Why did the first write log miss every binding?

**The log followed the wrong map.** A binding can extend the incoming map during a preliminary check and then build the returned answer from an earlier version. Following the first extension forward can lose the path to the returned map. The [revised driver](https://github.com/hazelgrove/hazel/blob/fac13fa781b3470b4e1cf9a575f15ddb1e290f1e/.browser17/cost37.py) records each output map’s predecessor and write. It starts at the returned map, follows predecessors back to the input and reverses that path for replay. It drops candidates with an incomplete path.

In the [follow-up run](https://github.com/hazelgrove/hazel/actions/runs/52145560888), Standing kept Slots and tried two keys. The first retained the full incoming context. The second used the root context in its place, relying on the fixed integer chain and type-preserving edits. Both retained the local syntax, ancestor identities, probes and filter state. The restricted shortcut bought no additional hits.

| Mode | First statics ms | First frame ms | Final statics ms | History statics ms | Heap MiB |
|---|---:|---:|---:|---:|---:|
| DefStatics | 35.88 | 412.35 | 41.45 | 37.25 | 101.89 |
| Standing with full context | 49.68 | 430.90 | 39.52 | 43.22 | 97.59 |
| Standing with root context | 50.88 | 436.97 | 40.43 | 44.70 | 97.67 |

**Each early edit reused 798 binding analyses and ran three.** In each Standing variant, the six early edits produced 4,788 hits and 18 evaluations. The edited definition in each of the two passes missed on the definition expression (field 9). The wrapper still ran. The other bindings still had to validate inputs and replay writes. Skipping analysis for nearly every binding did not make repair constant-time. Against Standing with the full context, DefStatics led by 13.8 ms in checking and 18.6 ms at the frame.

The same ten actions and two rotations per mode gave 60 matching source and diagnostic-count checkpoints. DefStatics itself ran faster here than in the preceding run, so compare times within each table. The previous trial with zero hits and this trial with 798 hits establish a change in reuse. A matched run with both log implementations would be needed to attribute a timing difference to that change alone.

[Follow-up measurements](chain37.json) · Run `python3 repair37.py sessions-chain400-65 --chain` on the follow-up artifact.

### Can an early edit stop at the first binding?

In the [400-definition pilot](https://github.com/hazelgrove/hazel/actions/runs/52147970540), Standing evaluated the edited binding twice, once per pass, and the hidden-test wrapper once. The earlier version also replayed 798 unchanged bindings. **The cutoff removed all 798 replays.** Both variants matched DefStatics on the diagnostics and elaboration of both cells after each of the ten actions.

The cutoff keeps the previous step output when the first binding still exports the same scope. It checks the incoming context, ancestors, probe and filter state, and binder as well. It replaces the old binding’s entries in the final information map with the new writes. This updates the editor’s answer while allowing the successor to keep its input. The optimization is specific to the fixed chain and first-literal edit. Intermediate prefix maps can still refer to the previous version. An arbitrary later edit would need a current prefix or a fallback.

The [scale experiment](https://github.com/hazelgrove/hazel/actions/runs/52148312998) compares DefStatics with two Standing variants. **Replay** is the corrected write log above. **Cutoff** also attempts to reuse the finished body of the first binding. If the parser preserves the body object, the driver can submit only the first binding. If the cutoff succeeds and the expected type also agrees, it can patch the finished body map and skip the recursive walk. A step cutoff and a finished-body hit are counted separately.

#### What we checked

The first pass runs Replay, Cutoff and DefStatics in separate Chrome contexts. After each timed frame in each Standing session, we also run DefStatics on the same parsed, stitched input with the same settings and probes. This avoids comparing unrelated syntax IDs across parses. For the user cell and hidden tests separately, we compare the ordered error and warning IDs, node kinds, error marks and warning payloads, and the entire elaborated expression including its IDs. A missing diagnostic, absent cell or difference in either tree fails the validation script. The independent DefStatics session checks that the browser received the same keys and source and reported the same counts.

The second pass reverses the order and omits the extra checker calls. Each session appends digits to the final expression, then to the first literal. Each location has three forward actions, one undo and one redo. The tables use the second pass only. Each elapsed time runs from the last key to the recorded frame, including the timer. These are small samples on separate runners per size. Compare modes within a size. Neither a whole information-map equality test nor a general proof about other edit sequences follows from these checks.

#### Removing the downstream write replay

Times are means in milliseconds, **checking / last key to frame**. History combines the four undos and redos. Heap is JavaScript heap after collection at session end. The 400-definition sessions also include an invalid edit and recovery before heap collection. Compare memory within each size only.

| Definitions | Mode | First ms | Final ms | History ms | Heap MiB |
|---:|---|---:|---:|---:|---:|
| 400 | DefStatics | 51.8 / 491 | 63.9 / 640 | 61.2 / 436 | 158.6 |
| 400 | Replay | 65.2 / 498 | 56.5 / 656 | 57.9 / 425 | 155.6 |
| 400 | Cutoff | 54.2 / 497 | 58.9 / 671 | 54.3 / 424 | 155.5 |
| 1,000 | DefStatics | 126.2 / 759 | 139.1 / 901 | 142.0 / 740 | 150.7 |
| 1,000 | Replay | 183.6 / 837 | 161.1 / 1043 | 160.4 / 781 | 140.5 |
| 1,000 | Cutoff | 145.6 / 826 | 152.5 / 987 | 145.8 / 794 | 140.1 |

At 1,000 definitions, a first-literal edit went from 1,998 downstream replays to zero. Both Standing modes still evaluated the changed binding in each pass and the wrapper once. The cutoff saved 38 ms of checking on average. DefStatics still reached the frame about 67 ms earlier. The parser supplied a different body object, so object identity alone never let us reuse the finished body on these edits.

#### Reusing the finished body

The [next replay](https://github.com/hazelgrove/hazel/actions/runs/52149037909) compares the body’s syntax and IDs structurally. It pays for that check on the timed path. This permits a hit even if the parser reconstructed an equivalent tree. On a hit, Standing skips collecting the remaining bindings, putting their inputs and recursively finishing the body. It replaces the changed binding’s entries in the saved body map and finishes the first expression again. We ran the [larger cases](https://github.com/hazelgrove/hazel/actions/runs/52149504208) separately.

| Definitions | Mode | First ms | Final ms | History ms | Heap MiB |
|---:|---|---:|---:|---:|---:|
| 400 | DefStatics | 45.2 / 447 | 48.8 / 565 | 45.4 / 361 | 158.6 |
| 400 | Structural | 32.0 / 438 | 50.4 / 490 | 39.4 / 344 | 153.7 |
| 1,000 | DefStatics | 126.6 / 766 | 142.0 / 921 | 133.9 / 777 | 150.7 |
| 1,000 | Structural | 90.0 / 738 | 136.5 / 890 | 111.2 / 725 | 133.1 |
| 1,500 | DefStatics | 468.8 / 1756 | 497.5 / 2067 | 463.2 / 1810 | 191.8 |
| 1,500 | Structural | 207.1 / 1537 | 382.6 / 1973 | 294.0 / 1650 | 165.4 |

At 1,500 definitions, the three early checks took 199–216 ms with Standing and 438–486 ms with DefStatics. The mean time to the frame decreased by 219 ms, but still exceeded a second and a half. At 1,000 definitions, Standing checked the early edit in 90.0 ms against 126.6 ms for DefStatics. The mean frame arrived 27.5 ms earlier. At 400 definitions the checking advantage was 13.3 ms and the frame advantage was 8.9 ms. These are comparisons within the same job. The two experiments used separate runners, so subtracting one experiment’s time from the other would mix the optimization with the runner change.

**The repair still has size-dependent costs.** A structural comparison can read the whole unchanged body. The wrapper, diagnostic collection and browser pipeline also remain. These timings do not establish constant-time editing. A stable identity for an unchanged subtree, maintained during parsing, could let the checker skip that comparison.

#### Equivalence on the replayed edits

All **152 cell comparisons** in the two scale tables agreed on the complete diagnostic lists and elaborated expressions. The 400-definition trace includes a deliberately invalid token. It raised the user error count from zero to one and the hidden error count from one to two. Undo restored the earlier diagnostics. Both actions forced all 801 binding analyses in the structural variant. The performance means above exclude those two actions. The traces contain no warnings, so they do not exercise a nonempty warning payload. Moves, shadowing, new bindings and general type changes remain open.

[Cutoff driver](https://github.com/hazelgrove/hazel/blob/9819acfe95db63ee264ccbaf634a9b36b9052081/.browser17/cost37.py) · [Structural driver](https://github.com/hazelgrove/hazel/blob/911d81e5ad3547af7e31591f60d6840a68fa496e/.browser17/cost37.py) · [Cutoff results](cutoff.json) · [Structural results](suffix.json) · [Validation](cutoff.py). Run `python3 cutoff.py` with the unpacked artifact directories from the first experiment as arguments. For the structural runs, add `--structural` and supply those directories separately. The checker requires each session, compares the full action sequence, and rejects any failed cell comparison.

#### Larger programs and the cost of opening them

The original 2,500- and 5,000-definition jobs hit the three-minute limit waiting for the pasted source in both experiments. Neither checker produced a timed edit there. With a [longer load window](https://github.com/hazelgrove/hazel/actions/runs/52151314443), the 2,500-definition Standing session loaded all 53,061 characters, then reported an editor exception. The driver stopped before starting DefStatics. The 5,000-definition retry timed out waiting for the source after 22.5 minutes in Standing. We have no paired result at that size. The explicit-stack experiment below stopped at 2,500 definitions.

The [recovery run](https://github.com/hazelgrove/hazel/actions/runs/52152346215) replaces the recursive descent through nested lets with an explicit stack. It saves each finishing operation and applies them from the innermost binding outward. This change to the compiled bundle is experimental. We did not isolate the cause of the earlier exception. The driver allows 22.5 minutes to load the paste and runs one session per mode, Standing first. We checked both cells after every Standing frame. The extra DefStatics calls fall outside each measured action but can affect subsequent actions and heap occupancy. These results use a different protocol from the two tables above.

| Definitions | Mode | First ms | Final ms | History ms | Heap MiB |
|---:|---|---:|---:|---:|---:|
| 2,000 | DefStatics | 370.2 / 1732 | 394.7 / 2004 | 367.7 / 1820 | 232.2 |
| 2,000 | Structural | 247.8 / 1705 | 368.3 / 1835 | 295.2 / 1829 | 214.4 |
| 2,500 | DefStatics | 530.9 / 2095 | 528.5 / 2497 | 529.0 / 2249 | 271.7 |
| 2,500 | Structural | 324.8 / 2273 | 516.9 / 2137 | 410.5 / 1871 | 250.7 |

At 2,000 definitions the early check saved 122 ms, while the frame arrived only 27 ms sooner. On the four history actions Standing checked faster on average and the frame arrived 9 ms later. Loading the pasted program took minutes in both modes. Even a faster repair leaves a large cost before editing starts.

**At 2,500 definitions, faster checking did not guarantee an earlier frame.** Standing took 325 ms to check the early edit against 531 ms for DefStatics. Standing’s three frames arrived after 1,923, 1,925 and 2,971 ms. DefStatics took 2,186, 1,990 and 2,109 ms. Standing had the lower median and DefStatics the lower mean. We retained all three observations. The traces do not explain the slow frame. Standing’s mean frame arrived sooner on final-expression edits and history actions.

The larger sessions added **40 matching cell comparisons**. [Driver](https://github.com/hazelgrove/hazel/blob/8a07f2533d2c34fe74b42716a19453d7edd27989/.browser17/cost37.py) · [Measurements and checks](stack.json). Use `python3 cutoff.py --audited-only` with the completed artifact directories.

### Can Hazel recognize the unchanged body by identity?

**Yes, for repeated edits at the same binding.** The useful pointer was in the editor’s zipper. It points to the source sequence after the enclosing let. The checker’s two copies of the parsed body still arrived as distinct objects.

We replayed the same actions in Chrome. [Looking at the cursor’s local sequence](https://github.com/hazelgrove/hazel/actions/runs/52176593693) found no shared suffix. The cursor was inside the right-hand side. [Looking one frame out](https://github.com/hazelgrove/hazel/actions/runs/52177115842) found the unchanged siblings. [Restoring the parsed body before stitching the cells](https://github.com/hazelgrove/hazel/actions/runs/52177737942) still left two structural comparisons at the checker.

The [final experiment](https://github.com/hazelgrove/hazel/actions/runs/52178421367) carries the source pointer to both passes. It checks that the first binder and syntax ID agree, its right-hand side changed, the enclosing frame is compatible and the remaining source is shared. It examines at most sixteen list positions looking for the shared suffix. The checker still requires equivalent scope, inputs and expected type to reuse the finished result. The experiment assumes a single edit to this fixed chain. A pointer to a suffix cannot certify arbitrary changes elsewhere.

The first edit after jumping from the end still needed structural comparison. The next digit, undo, redo and final digit each avoided both comparisons. That saved eight of ten body comparisons per early sequence. At 400 definitions the invalid edit and its recovery also shared the source suffix. Both correctly rejected reuse of the finished answer.

The table gives mean checking / last-key-to-frame milliseconds. **First** covers the three forward digits at the beginning. **Shared** covers the four actions eligible for the source key, including undo and redo. Those columns overlap. **Final** covers the three forward digits at the end. Structural and Identity both use Standing with the explicit stack. Each size has one checked pass and one timing pass, with the order reversed. Identity ran last in the timing pass.

| Definitions | Mode | First ms | Shared ms | Final ms |
|---:|---|---:|---:|---:|
| 400 | DefStatics | 45.0 / 453 | 43.9 / 404 | 50.0 / 569 |
| 400 | Structural | 34.9 / 460 | 33.0 / 395 | 51.9 / 609 |
| 400 | Identity | 32.4 / 455 | 30.9 / 396 | 50.2 / 563 |
| 1,000 | DefStatics | 114.7 / 721 | 117.0 / 743 | 129.1 / 937 |
| 1,000 | Structural | 98.5 / 799 | 93.6 / 765 | 149.1 / 1,010 |
| 1,000 | Identity | 90.5 / 830 | 90.5 / 796 | 159.3 / 936 |

**The source key avoided work, with no clear advantage at the frame.** On the four shared actions at 1,000 definitions, Identity saved about 3 ms of checking relative to Structural while the frame arrived 31 ms later. Even the first forward action, which fell back to structural comparison, ran faster in Identity. One short pass cannot separate the pointer check’s timing effect from run order and variation. Parsing still builds a fresh term before we restore the old body, and other editor work still grows with size.

All 88 cell comparisons in the final experiment matched DefStatics on diagnostic IDs, marks, warning lists and elaborated terms. In the checked pass the driver also compared each restored term to its fresh parse and verified the skipped body comparisons structurally after the frame. There were no nonempty warnings. These checks cover the generated chain and its particular edits.

[Driver](https://github.com/hazelgrove/hazel/blob/51f448601f770b7b4b0ad4f7792117d9f3efa50a/.browser17/cost37.py) · [Results](identity.json) · [Validation](identity.py). Run `python3 identity.py sessions-chain400-65 sessions-chain1000-65` on the unpacked artifacts from the final experiment.

### Can Hazel avoid rebuilding the unchanged syntax?

**Parse the expression under the cursor and keep the rest of the first let.** In the preceding experiment, Hazel built a new syntax tree before we restored the old body. The focused parser moves the decision earlier. It inspects the zipper frame surrounding the edited expression. If it is the outermost let, its left side is empty, the frame agrees with the saved frame and the right siblings are physically shared, the driver detaches the parent, parses the focused expression and checks its constructor. It keeps the old binder, IDs and body. Otherwise it requests the ordinary parse.

The editor also asks for a completion snapshot. The prototype still computes the semantic source and completion segment for that request. It supplies the focused term directly instead of translating the segment to a full expression again. Both the visible program and the hidden-test wrapper receive the term. This is a change to the compiled research bundle for a fixed chain with a single edited literal. It has no general invalidation rule for arbitrary edits.

#### Compare early and late edits

**Identity** is Standing with the previous source key and a full parse. **Focused** is the same checker with the parser change. **DefStatics** uses the original parsing path. Each cell reports mean checking / last key to frame in milliseconds, except for heap after collection at session end. A lower frame time means the answer became visible sooner. The statics timer excludes tutorial term preparation and includes work inside the editor’s checker call. The two measurements overlap.

The [pilot](https://github.com/hazelgrove/hazel/actions/runs/52181300515) and [larger runs](https://github.com/hazelgrove/hazel/actions/runs/52181905681) first check outputs, then reverse the order and time separate sessions without the extra checks. Each location has three forward digits. History combines four undos and redos. The invalid token and recovery at 400 definitions are separate from these means. Each size ran on its own machine. Within a machine the timing pass always ran DefStatics first and Focused last. These are short traces, with no uncertainty estimate.

| Definitions | Mode | First ms | Final ms | History ms | Heap MiB |
|---:|---|---:|---:|---:|---:|
| 400 | DefStatics | 38.8 / 424 | 44.6 / 516 | 41.0 / 345 | 158.7 |
| 400 | Identity | 28.2 / 426 | 44.7 / 496 | 34.9 / 344 | 154.1 |
| 400 | Focused | 18.7 / 350 | 46.2 / 505 | 30.9 / 328 | 152.5 |
| 1,000 | DefStatics | 93.6 / 564 | 108.8 / 692 | 98.8 / 576 | 150.9 |
| 1,000 | Identity | 69.8 / 573 | 114.7 / 710 | 84.8 / 544 | 134.1 |
| 1,000 | Focused | 42.7 / 423 | 107.5 / 706 | 70.8 / 477 | 131.2 |
| 1,500 | DefStatics | 210.0 / 1177 | 237.9 / 1510 | 209.2 / 1243 | 191.7 |
| 1,500 | Identity | 138.3 / 1034 | 207.9 / 1222 | 171.9 / 1040 | 166.8 |
| 1,500 | Focused | 83.0 / 690 | 206.7 / 1204 | 139.6 / 803 | 162.6 |
| 2,000 | DefStatics | 451.8 / 1945 | 473.4 / 2294 | 458.4 / 2045 | 232.2 |
| 2,000 | Identity | 272.4 / 1794 | 459.4 / 2286 | 365.1 / 1971 | 199.3 |
| 2,000 | Focused | 178.6 / 1249 | 462.1 / 2303 | 306.1 / 1635 | 193.7 |
| 2,500 | DefStatics | 508.5 / 2058 | 525.0 / 2484 | 521.5 / 2251 | 273.2 |
| 2,500 | Identity | 303.2 / 1854 | 499.1 / 2539 | 405.5 / 2130 | 231.8 |
| 2,500 | Focused | 185.0 / 1295 | 498.1 / 2464 | 335.4 / 1712 | 224.5 |

Moving the cursor to the first literal can trigger preparation before typing. The comparison concerns editing at that position. It excludes the move and initial paste. At the end of the program, the focused parser falls back to the full path, providing a control for changes in runner speed and other variation.

At 2,500 definitions the three early digits each triggered eight large expression translations in Identity and zero in Focused. Each action made seven focused requests and one editor completion request. The counter covers calls to the expression translator with more than 30 source pieces during the action window, which includes settling after the frame. It does not count every constructor in the editor. The pilot did not have this counter. The timed early frame fell from 1,854 to 1,295 ms. On the first digit after the cursor jump, the checker still compared the body structurally. For the next four actions, including undo and redo, both passes recognized the previous body by pointer equality.

The focused parser still prepares a completion segment and the editor still processes the result. At 2,500 definitions the focused checker alone spent about 185 ms on an early edit and the visible frame still took over a second. These measurements do not show constant-time repair.

#### Let DefStatics use the same parser

The [matched control](https://github.com/hazelgrove/hazel/actions/runs/52182191836) changes the user term prepared for both checkers. Each checker keeps its own internal editor and completion path. The ordinary DefStatics row measures the end-to-end effect of changing that shared preparation. Compare the two focused rows to ask which checker reaches the screen first with the change in place.

| Definitions | Mode | First ms | Final ms | History ms | Heap MiB |
|---:|---|---:|---:|---:|---:|
| 1,500 | DefStatics | 279.6 / 1485 | 293.0 / 1820 | 280.6 / 1552 | 191.5 |
| 1,500 | DefStatics focused | 280.0 / 1200 | 307.7 / 1866 | 286.8 / 1390 | 185.9 |
| 1,500 | Focused | 112.2 / 1064 | 301.3 / 1867 | 204.4 / 1274 | 162.6 |
| 2,000 | DefStatics | 495.6 / 1984 | 493.6 / 2317 | 475.6 / 2090 | 231.3 |
| 2,000 | DefStatics focused | 476.3 / 1493 | 668.5 / 2976 | 479.9 / 1607 | 223.7 |
| 2,000 | Focused | 182.8 / 1305 | 473.2 / 2425 | 321.2 / 1726 | 192.5 |

At 2,000 definitions, switching DefStatics to focused preparation reduced mean frame time by 491 ms. Switching to Standing with the same preparation saved a further 188 ms. These differences describe this runner and action sequence. The 2,000-definition control had two refreshes on three final-expression actions, both DefStatics variants’ checked undos and the focused DefStatics timing pass’s second digit. Counts agreed across duplicate refreshes. We retained the full delay and all checks, so the final-expression mean for focused DefStatics includes the extra work. No early action in this control had a repeated refresh.

#### Beyond 2,500 definitions

The [extended run](https://github.com/hazelgrove/hazel/actions/runs/52181976444) allows 30 minutes for the initial paste and runs one audited session per mode, focused Standing first and ordinary DefStatics second. Audit work occurs after the frame but can affect the next action and retained memory. This table compares the complete configurations. It cannot separate the parser contribution from the checker contribution.

| Definitions | Mode | First ms | Final ms | History ms | Heap MiB |
|---:|---|---:|---:|---:|---:|
| 3,000 | DefStatics | 1007.8 / 2836 | 1062.1 / 3820 | 1058.4 / 3417 | 312.7 |
| 3,000 | Focused | 339.3 / 1691 | 868.0 / 2738 | 609.1 / 1996 | 282.1 |

At 3,000 definitions, the focused early check took 339 ms against 1,008 ms. The frame arrived about 1.15 seconds sooner. Opening the program took minutes in both modes. The timings exclude that cost. The 5,000-definition comparison is still running.

#### How we checked the answers

The checked pass compares every focused term to a fresh whole parse after the frame, including syntax IDs. For the editor completion path, it also compares the source and completed segment whenever the focused snapshot was used. The checker validation compares both user and hidden-test cells to DefStatics on the same stitched term. It checks ordered error and warning IDs, node kinds, complete mark and warning payloads and the elaborated expression trees. Each independent session must match the source hashes, keystrokes, action kinds and diagnostic counts. We record any extra refreshes and require their counts to agree.

Across the main, extended and matched runs, **268 cell comparisons and 258 focused syntax checks passed**. The syntax count includes repeated requests in one action. Both the invalid edit and its recovery at 400 definitions matched. These programs produced no warnings. Nonempty warnings, binding insertion, arbitrary subsequent edits and changes in shadowing still need coverage. The mixed cell and phase experiments in the discussion are separate.

[Pilot driver](https://github.com/hazelgrove/hazel/blob/5864394269b44f0fa28bc23e4a778fd5b84ff749/.browser17/cost37.py) · [Extended driver](https://github.com/hazelgrove/hazel/blob/a0e9ac696ddd6b58eee2e81fe3ff298980205a19/.browser17/cost37.py) · [Focused driver](https://github.com/hazelgrove/hazel/blob/8c6cd82f91a147a3745b8bff45bb2c813a0c83e3/.browser17/cost37.py) · [Matched driver](https://github.com/hazelgrove/hazel/blob/7b0ec5322af4ab3e17db50fe6895b830bc0606a4/.browser17/cost37.py) · [Main measurements](focused.json) · [Matched measurements](matched.json) · [Validation](focused.py). Give `python3 focused.py` the unpacked artifact directories for each comparison separately. The JSON includes individual timing samples, counters, source hashes and cell checks.



### How close did prefix reuse and Standing get?

**On the three repository programs, Adapton finished a mixed session within 2.1% of DefStatics in all three configurations. The statics calculation itself took 31–33% longer.** Holding the editor and delay fixed makes both observations possible. The browser spends much of each action outside statics. A small end-to-end difference does not establish checker parity.

We reran all modes in one [Chrome release build](https://github.com/hazelgrove/hazel/actions/runs/52121591489) of [Modular Editors 6103a92](https://github.com/hazelgrove/hazel/tree/6103a927accab1f916c0cec6c743e875be6dda06) with [Adapton-ML f9d9d54](https://github.com/Adapton/adapton-ml/tree/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0). Each program ran on one runner. We rotated five modes over five trials, with fresh Chrome contexts, the branch’s unchanged debounce and history, and a requested 65 ms pause between keys. The two extra profiling sessions per program are excluded from timing comparisons. The source hashes, keys and diagnostic counts match the earlier same-editor replay on all four programs.

- **Whole** and **DefStatics** use the branch’s whole-program and compositional paths.
- **Binding memos** uses ordinary Adapton memoization of each value or type binding. It is the previous Adapton control.
- **Prefix** groups consecutive value bindings into a loop in source order. The initial environment, ancestors, probe IDs, filter mode and map enter through a cell. Each step reads a definition and the preceding result. The editor retains the ordered binding answers and intermediate maps. Changing the final expression can reuse the entire prefix. Type declarations retain the per-binding path.
- **Standing** uses the same cells and steps with `Standing.loop` instead of `Loop.make`. The observer runs at registration. Subsequent demands settle signaled steps. Both versions still scan the input and walk the body to complete scopes. Reuse stops at the binding answers because the body can change warnings, types and elaboration.

The evaluator, dot product and grouping contribute 135 forward actions and 15 mixed sessions per mode. Statics and last-key columns are means per forward action. Mixed active time and CPU are means per session. The last column is median post-collection JS heap. The script measures all instrumented editor statics calls, including auxiliary checks. Loading the program and registering the initial graph happen before timed edits. This comparison cannot establish cold-open cost.

| Mode | Statics ms | Last key ms | Mixed s | CPU s | Heap MiB |
|---|---:|---:|---:|---:|---:|
| Whole | 33.67 | 350.14 | 6.596 | 6.542 | 75.67 |
| DefStatics | 20.97 | 336.13 | 6.337 | 6.079 | 75.39 |
| Binding memos | 27.52 | 344.87 | 6.449 | 6.247 | 76.84 |
| Prefix | 27.68 | 344.08 | 6.449 | 6.349 | 77.08 |
| Standing | 27.81 | 345.46 | 6.464 | 6.304 | 77.07 |



DefStatics had lower mean forward statics time in every paired program and trial. Prefix finished mixed sessions about 112 ms behind it on average. The gap was 127 ms for Standing. These differences between Adapton variants are small relative to the sample. One process exited in each of DefStatics, Binding memos and Standing during the repository runs, so their CPU totals can undercount.

Across 30 bursts per mode, Prefix had the lowest median first-key-to-frame time at 637 ms, compared with 649 for DefStatics, 659 for Standing, 658 for Whole and 678 for Binding memos. No intermediate or repeat completions were observed. That burst result alone would give a different impression from the complete sessions.

### Where did the time go?

**The expensive part was executing bindings that still ran.** We timed the ordinary binding-memo path separately. Each row is a mean in milliseconds per forward action, with 54 actions for the three repository examples combined and 18 for the generated chain.

| Work inside editor statics | Repository examples | Chain |
|---|---:|---:|
| Enter a value let and prepare its binder | 0.03 | 0.13 |
| Memo dispatch and lookup, excluding analysis | 0.46 | 1.32 |
| Execute a value binding on a miss | 18.19 | 6.23 |
| Complete the scope and add its result | 0.33 | 1.08 |
| Remaining measured work | 8.20 | 6.89 |
| Total | 27.21 | 15.66 |

Entry timing covers traversal into the value-let rule. Lookup is the request interval minus the nested analysis interval. Completion starts when the body returns and includes binder information and construction of the enclosing result. The remainder includes other traversal, type aliases, auxiliary checks and instrumentation. Individual intervals are short relative to clock precision. These are aggregate estimates, and the residual cannot be assigned to any single cause.

Even removing every measured memo-dispatch cost could save only a fraction of the roughly 6.5 ms gap on the repository examples. That observation prompted the wrapper measurements above.

### Does the long prefix change the answer?

The generated chain has 100 definitions. As before, edits change the final literal in `b49 + 5`. The table shows mean forward statics milliseconds per action. The last column counts evaluated bindings over requests at forced refreshes. All three Adapton variants gave the same counts.

| Program | DefStatics | Binding memos | Prefix | Standing | Evaluated / requested |
|---|---:|---:|---:|---:|---:|
| Evaluator | 20.60 | 25.35 | 25.57 | 24.83 | 45 / 360 |
| Dot product | 14.12 | 20.02 | 19.83 | 20.38 | 45 / 315 |
| Grouping | 28.19 | 37.20 | 37.66 | 38.23 | 65 / 560 |
| Chain | 9.73 | 15.65 | 14.60 | 15.06 | 45 / 4,545 |

Prefix reduced chain statics time by 6.7% against Binding memos. It remained 50.1% above DefStatics, even though its 6.093 s mixed session was only 0.7% above DefStatics’ 6.048 s. Standing took 6.095 s. For the chain, 4,500 avoided binding executions did not eliminate the remaining 45. The graph also retains intermediate answers for each distinct cell, first binding ID and length. Production use needs explicit retirement when programs or shapes change.

### Did a changed definition invalidate the prefix?

A [separate Chrome check](https://github.com/hazelgrove/hazel/actions/runs/52123241656) exercised a middle edit in `let a = 1 in let b = 2 in let c = a + b in c`. Changing `b` to `true` produced a user error. Replacing it with `3` cleared the error. Undo restored a hole and redo restored `3`. All five modes agreed on the source and diagnostic counts at each checkpoint. Both schedules recorded three evaluations out of four requests at every change across the tutorial cells. This exercises invalidation on a fixed shape. Insertions, moves and complete type and diagnostic equivalence remain open.

All 108 benchmark sessions, including the profiling passes, matched their per-program reference on the source, action kind, keys and both cells’ diagnostic counts at all 1,944 checkpoints. [Integration](https://github.com/hazelgrove/hazel/blob/afebdbdb72eddeb41da9f2798f55a34b8cc3d5ea/.browser17/prefix.py) · [Driver](https://github.com/hazelgrove/hazel/blob/afebdbdb72eddeb41da9f2798f55a34b8cc3d5ea/.browser17/spines.py) · [Mutation test](https://github.com/hazelgrove/hazel/blob/2ea6ad4a33dc8b6ad6e089f8de8ca1b2eb1ff06c/.browser17/mutation.py) · [Summary code](spines.py) · [Per-trial data](spines.json). Unpack the four timing artifacts into separate folders under `rows` and run `python3 spines.py rows > spines.json`. The next section preserves the earlier three-mode control run.


### Earlier control with the same editor and timer

**DefStatics finished all 12 paired mixed sessions sooner than either alternative.** On the three repository examples, Adapton reduced measured statics work by 20% relative to the whole checker. DefStatics reduced it by 40%. The difference between DefStatics and Adapton was 6.7 ms of statics work and 7.2 ms from last key to diagnostics per forward action.

This comparison uses one release of [Modular Editors 6103a92](https://github.com/hazelgrove/hazel/tree/6103a927accab1f916c0cec6c743e875be6dda06), with three modes selected in fresh Chrome contexts. Each program ran on one runner, rotating the modes over three trials with a requested 65 ms pause. The timer and history implementation are identical. No adaptive delay or validated undo shortcut is active. The Adapton arm uses ordinary named memos around the branch’s value and type binding rules in the whole checker. It leaves body checking and scope completion in Hazel. The DefStatics arm selects the compositional path for both tutorial cells. Auxiliary editor checks remain enabled.

The evaluator, dot product and grouping programs contribute 81 forward actions and nine mixed sessions per arm. The statics column sums intervals around the editor’s statics calculation, including auxiliary calls, then averages over forward actions. This is broader than the earlier Statics.mk timer. Last key is a mean across those same actions. Mixed and CPU are per-session means. Heap is median final JS heap after collection.

| Mode | Statics ms | Last key ms | Mixed s | CPU s | Heap MiB |
|---|---:|---:|---:|---:|---:|
| Whole | 33.17 | 345.81 | 6.50 | 6.28 | 75.66 |
| DefStatics | 19.86 | 330.66 | 6.25 | 5.73 | 75.41 |
| Adapton | 26.55 | 337.82 | 6.37 | 5.88 | 76.84 |

The statics gap was consistent across the three programs. The mixed-session advantage over Adapton was about 2%. The sample is small. One Chrome process exited during an Adapton dot-product action, so CPU can undercount. All arms completed one refresh per burst without intermediate or repeat completions. Across 18 bursts per arm, median first-key to final frame was 687 ms for Whole, 664 ms for DefStatics and 706 ms for Adapton.

| Forward statics by program | Whole ms | DefStatics ms | Adapton ms | Adapton hits / requests |
|---|---:|---:|---:|---:|
| Evaluator | 31.80 | 20.03 | 25.27 | 189 / 216 |
| Dot product | 30.03 | 17.45 | 25.87 | 162 / 189 |
| Grouping | 37.69 | 22.10 | 28.51 | 297 / 336 |
| Generated chain | 15.21 | 9.29 | 14.33 | 2,700 / 2,727 |

**Why can nearly every request hit and still lose?** The separate chain contains 100 definitions. We change the final literal in `b49 + 5`, leaving the definitions untouched. At forced refreshes the Adapton counters recorded 2,700 avoided evaluations out of 2,727 requests. Hazel still walks the enclosing lets, requests the answers and completes each scope. This result motivated the profiling and prefix experiments above.

All 648 recorded actions matched the reference for each program on keystrokes, source hash and both cells’ diagnostic counts. We also checked the compositional path markers and memo counters. This is evidence for these end-of-program edits. It does not validate arbitrary edits or equivalence of the full type maps.

[Chrome jobs and artifacts](https://github.com/hazelgrove/hazel/actions/runs/52116280306) · [Integration](https://github.com/hazelgrove/hazel/blob/092b5393cafc52901b1cc8fec584c6c876a2638b/.browser17/equal.py) · [Driver](https://github.com/hazelgrove/hazel/blob/092b5393cafc52901b1cc8fec584c6c876a2638b/.browser17/matched.py) · [Analysis](compare.py) · [Results by program](equal.json). Unzip each job into its own folder under `rows`, then run `python3 compare.py rows > equal.json`.

### Earlier comparison across branches

**DefStatics improved its own branch’s mean forward time by 3.8% and mixed-session CPU by 8.6%.** For the evaluator, dot product and grouping programs we confirmed identical starting source, keys, source hashes and diagnostic counts across branches at every checkpoint. We explicitly enabled compositional checking for both tutorial cells on #2469 and checked that the instrumented path ran. Other auxiliary calls may still use whole checking.

The requested pause was 65 ms. Forward is mean active time per forward action. Mixed and CPU are mean seconds per complete session. The last two columns are median milliseconds per burst. Each dev-based row covers 15 sessions and each Modular Editors row covers 12.

| Build and mode | Forward ms | Mixed s | CPU s | Whole burst ms | Last key ms |
|---|---:|---:|---:|---:|---:|
| dev | 392 | 6.03 | 9.36 | 633 | 325 |
| dev with Adapton 225 | 387 | 4.37 | 8.49 | 631 | 327 |
| dev with Adaptive | 267 | 3.04 | 8.21 | 509 | 210 |
| Modular Editors whole | 427 | 6.59 | 6.48 | 706 | 357 |
| Modular Editors DefStatics | 411 | 6.31 | 5.93 | 664 | 348 |

Adaptive had the shortest waits. DefStatics had the lowest measured CPU per session. **The cross-branch ranking is descriptive.** Builds, runners, instrumentation, parser, editor and scheduler differ. One Chrome process exited during a dev sample and one during Adaptive. Within a branch the controls are more informative. Neither the history shortcut nor adaptive timing requires a change to DefStatics. The matched comparison above addresses this confound.

### Why the larger inputs are separate

The [larger Modular Editors run](https://github.com/hazelgrove/hazel/actions/runs/52075693449) illustrates the risk of counting unlike work. After correction, the branch reported 170 user errors on ADTs, 108 on polymorphism and 28 on colors, compared with 5, 0 and 0 on dev. The first two even retained a literal question mark before the correction. Within that branch the same input and diagnostic counts matched between policies. DefStatics reduced aggregate active time on the color case from 157.3 to 123.1 seconds across four sessions. This is an error-recovery observation. We exclude these three cases from the cross-branch table.

[Branch build](https://github.com/hazelgrove/hazel/actions/runs/52071310777) · [Successful replay](https://github.com/hazelgrove/hazel/actions/runs/52076383519) · [Driver](https://github.com/hazelgrove/hazel/blob/c21205e500761b268ee180d1ac8f0052ddad2fff/.browser17/modular_sessions.py) · [Cross-check script](matched.py) · [Matched measurements](matched.json) · [Branch measurements](modular.json) · [Larger inputs](modular-stress.json). The initial build produced a usable bundle but its original browser driver failed. The replay fixed instrumentation, editor focus and data collection. Run `python3 matched.py original-rows modular-rows > matched.json` with the original fixed timer run and successful replay. The branch records broader statics intervals than dev. In its JSON, unused delay and definition counters are placeholders. Do not compare those fields across branches.


## Does Standing demand help?

[Hazel Report 098](https://matthewhammer.org/hazel/reports/098/) and [Adapton Report 017](https://adapton.github.io/adapton-reports/017/) studied generated programs before Standing. At 400 large definitions, Report 017 measured 12.21 ms for a typical DefStatics forward edit and under 1 ms for either Adapton prototype. The recorded chain told a different story. The optimized whole check took 144.58 ms, General 168.67 ms, Bespoke 92.02 ms and DefStatics 193.34 ms over the trace. The prototypes retained local maps while DefStatics maintained a merged answer. These are historical checker measurements, separate from Chrome.

The [new replay](https://github.com/hazelgrove/hazel/actions/runs/52071575279) holds the binding analysis fixed. Both schedules read a cell per input. General uses an incremental hash trie at K0 B1. Direct uses a slot for each distinct variable name and assumes fixed scope. Ordinary demand traverses the loop tree. Standing registers the steps in source order, then visits signaled steps on demand. Registration belongs in setup. The editor must rebuild or fall back when the order changes.

The generated cases have 400 definitions. Small sums and larger conditional sums keep an operand error local. A chain lets a type change propagate. At the beginning, middle and end we replace an integer with another integer, restore, replace with a float and restore. This fixed-order workload tests scheduling in isolation. It does not install Standing in the browser.

**Standing helped more at opening than during repair.** On the same engine across six paired comparisons, median setup fell 4.1–10.8% and median full-trace time fell 2.3–9.9%. Only the small General case had a lower median repair total. Its repairs fell from 3.25 to 2.60 ms and won seven of eight paired passes. For large Direct they rose from 3.93 to 5.83 ms, a 48% increase on a small base. That case still opened quickly enough to win all eight full traces. Repeated editing could change the ranking.

These are Node timings for Hazel compiled to JavaScript, in milliseconds. Setup includes the initial check and demand. Repairs sum six changes and six restores. Full includes both. Each column takes its own median across eight timed passes after one validation pass. The last column counts paired repair wins for Standing against ordinary demand with the same representation.

| Program | Checker | Setup | Repairs | Full | Repair wins |
|---|---|---:|---:|---:|---:|
| small | DefStatics | 36.70 | 46.00 | 83.27 | — |
| small | ordinary General | 62.58 | 3.25 | 66.59 | — |
| small | standing General | 57.46 | 2.60 | 60.02 | 7 |
| small | ordinary Direct | 31.55 | 1.25 | 32.78 | — |
| small | standing Direct | 28.15 | 1.28 | 29.83 | 3 |
| large | DefStatics | 243.95 | 97.98 | 344.29 | — |
| large | ordinary General | 160.52 | 6.52 | 169.71 | — |
| large | standing General | 153.95 | 7.70 | 160.06 | 4 |
| large | ordinary Direct | 129.57 | 3.93 | 133.80 | — |
| large | standing Direct | 118.34 | 5.83 | 122.48 | 2 |
| chain | DefStatics | 43.57 | 159.87 | 205.03 | — |
| chain | ordinary General | 66.57 | 76.38 | 143.73 | — |
| chain | standing General | 63.09 | 77.26 | 140.35 | 3 |
| chain | ordinary Direct | 36.47 | 35.23 | 71.77 | — |
| chain | standing Direct | 33.48 | 36.04 | 69.38 | 2 |

The schedules reran identical numbers of analyses at each step. General and Direct each performed 18 analyses over the local repairs and 416 on the chain. Standing can avoid traversal bookkeeping, but cannot eliminate the cascade. In this sample, the choice of binding representation had a larger effect on the chain than the choice of schedule.

**The DefStatics row measures a different output contract.** It maintains a merged map and checks global facts. The Adapton driver validates each local map against whole-program analysis for node types, error status and stale reads, excluding the enclosing let and synthetic hole. DefStatics runs its separate divergence check. Each method passed its checks on the first pass. The Adapton prototypes also get the edited definition index. The times do not establish how fast an editor maintaining all those global facts would be.

The [schedule driver](https://github.com/hazelgrove/hazel/tree/c551775ba924852fc735107f4ed9f7335658ce32/.browser17) adapts [Report 098’s source](https://github.com/hazelgrove/hazel/blob/003843e50c773cb4115891fb9c432ce5127b15d5/test/Test_StaticsAdapton.re) in a disposable [Report 017 checkout](https://github.com/hazelgrove/hazel/tree/47b795d0bcce1444548b96c45b125623852b95eb). It uses Adapton-ML f9d9d54 and DefStatics 6103a92 in separate builds on the same runner. The file named dev.log17 holds the historical harness with the new engine. It is **not** a measurement of today’s dev. Method order rotates within the Adapton build. The sample is small and sensitive to JIT compilation and garbage collection.

Run `python3 schedules.py schedules > schedules.json` on the unzipped schedules artifact. [Per-pass timings](schedules.json) · [Summary code](schedules.py).


## Discussion and recommendation

### Why does focused Standing check an early edit faster? (WIP)

**The same program appears twice, and the two checkers do best in different places.** The user sees a sequence of definitions. The hidden tests see that sequence inside the definition of `answer`. DefStatics can reuse individual top-level items in the visible program. In the hidden cell, changing the first literal changes the definition of `answer`, even though almost everything inside it stays the same. Our Standing integration opens that binding and keeps a second schedule for the nested definitions. A type-preserving edit can therefore stop after the first nested binding.

This explanation makes a prediction. Keep the parser and wrapper fixed. Changing just the hidden cell from DefStatics to Standing should make checking faster. Switching just the visible cell the same way may make it slower. We tested both changes.

#### Where DefStatics spends its time

In the [phase measurements](https://github.com/hazelgrove/hazel/actions/runs/52185891384), both checkers receive the focused user term. We measured the two calls to [DefStatics](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re) in execution order, hidden tests first. The chain columns time item processing inside `calc_chain`. Visits count loop iterations with an item left to process. The analyzed count comes from the checker itself. A visit can reuse an item.

| Definitions | Visits | Analyzed | Hidden chain ms | User chain ms | Total checking ms |
|---:|---:|---:|---:|---:|---:|
| 400 | 404 | 4 | 46.7 | 1.7 | 51.7 |
| 1,000 | 1,004 | 4 | 194.6 | 5.1 | 206.7 |
| 1,500 | 1,504 | 4 | 430.3 | 8.6 | 459.1 |

At 1,000 definitions the visible pass visited 1,001 items and reanalyzed just one. Its chain took about 5 ms. The hidden pass visited only three items and reanalyzed three, yet it spent about 195 ms in the chain. One of those items contains the user program. **Counting reanalyzed items alone misses the size of the work inside each item.** Standing rechecked the changed binding once per pass and the wrapper once, with two hits on the finished body.

We tested a second explanation. DefStatics makes a semantic parse request inside its editor call even after the tutorial has prepared the term. At 1,000 definitions these requests took about 5 ms in total. Reusing the prepared user term while retaining the completion segment changed mean checking from 207 to 214 ms. We verified the segment and stitched term against the ordinary path after the frame. Skipping that request did not close the gap. The shared parser optimization earlier in the pipeline remains valuable to both systems.

#### Swap one cell at a time

The [cell experiment](https://github.com/hazelgrove/hazel/actions/runs/52186320229) uses focused parsing and stable wrapper IDs for all four combinations. Each row gives means over three first-literal edits. User and hidden times cover complete cell updates during forced refresh, including editor work. Checking is the narrower statics timer across both cells. These columns overlap. The frame includes the timer delay and work elsewhere in the browser. Each experiment has its own runner, so compare rows within the same size and table.

| Definitions | User checker | Hidden checker | User ms | Hidden ms | Checking ms | Frame ms |
|---:|---|---|---:|---:|---:|---:|
| 400 | DefStatics | DefStatics | 5.5 | 55.4 | 50.5 | 378 |
| 400 | DefStatics | Standing | 6.1 | 14.9 | 8.9 | 342 |
| 400 | Standing | DefStatics | 26.1 | 53.2 | 57.3 | 402 |
| 400 | Standing | Standing | 28.3 | 12.5 | 23.2 | 361 |
| 1,000 | DefStatics | DefStatics | 11.4 | 117.4 | 107.9 | 558 |
| 1,000 | DefStatics | Standing | 13.8 | 33.5 | 18.5 | 565 |
| 1,000 | Standing | DefStatics | 74.9 | 149.2 | 173.9 | 680 |
| 1,000 | Standing | Standing | 73.1 | 29.1 | 55.2 | 590 |
| 1,500 | DefStatics | DefStatics | 18.4 | 204.9 | 193.8 | 805 |
| 1,500 | DefStatics | Standing | 18.4 | 36.8 | 24.0 | 655 |
| 1,500 | Standing | DefStatics | 105.5 | 213.1 | 262.0 | 920 |
| 1,500 | Standing | Standing | 97.5 | 34.2 | 80.7 | 814 |

**DefStatics for the visible program and Standing for the hidden tests had the lowest mean checking time at all three sizes.** At 1,500 definitions the visible cell took 18 ms with DefStatics. Replacing only the hidden checker cut that cell’s time from 205 to 37 ms. Total checking fell from 194 to 24 ms. Reversing the assignment took 262 ms. The mixed configuration reached the frame first at 400 and 1,500 definitions.

At 1,000 definitions, keeping DefStatics in the user cell and changing the hidden cell to Standing reduced checking from 107.9 to 18.5 ms. Changing the visible cell to Standing as well raised it to 55.2 ms. With DefStatics in both cells, stabilizing the wrapper ID reduced the number of hidden items reanalyzed from three to two but changed checking only from 110.1 to 107.9 ms. The expensive nested work remained.

**The fastest checker combination need not paint first.** At 1,000 definitions, DefStatics in both cells reached the frame in 558 ms against 565 ms for the mixed checker. With three edits and one run per combination we cannot resolve a small frame difference. The size of the checking advantage also varied across machines.

The evidence supports a claim about which definitions the integration can reuse. It does not isolate an advantage of Standing’s scheduling algorithm. The earlier ordinary-prefix comparison found similar costs with the same dependency structure. A useful next test is to give DefStatics the same nested boundary and repeat the swap with ordinary repair. Include edits that change exported types, so the finished body sometimes has to be recomputed.

[Phase driver](https://github.com/hazelgrove/hazel/blob/865f515029f198c3878fff85a40f261aa8510d92/.browser17/cost37.py) · [Phase data](phases.json) · [Cell driver](https://github.com/hazelgrove/hazel/blob/bec24fe26f2838c3482a51f7fcac3802726fa101/.browser17/cost37.py) · [Cell data](cells.json). Run [phases.py](phases.py) and [cells.py](cells.py) with each run’s unpacked artifact directories. These are single audited sessions. The drivers check syntax, sources and diagnostic counts, and compare the cells running Standing to DefStatics on the same term after each frame.

### Recommendations

**Change the comparison first.** Keep equality on the small syntax inputs. For this chain, it was cheaper to propagate a fresh step than to walk its accumulated result to discover that it had changed. The same policy can waste work where equality often stops propagation. Measure that tradeoff before changing the library default.

**Keep the finished answer when its inputs agree.** The structural check paid off on early edits even though it can scan the unchanged body. The editor can also identify an unchanged body from the shared source sequence after the first binding. A more general implementation needs to track the edited region across cursor moves and test later edits against current prefix maps. This experiment holds Standing fixed across the two reuse strategies. It cannot attribute their difference to the scheduler.

**Keep validated history reuse independently reviewable.** Retain a fallback for uncertain hits and test timer changes separately. For forward editing, require a comparison on large inputs with the same editor outputs before choosing a checker. A faster scope lookup is useful only to the extent that it reduces work on the path to a visible answer.

The costs include an OCaml dependency, retained maps and environments, equality decisions, invalidation rules and an additional lifetime to manage when documents close. A three-entry history bound does not bound the definition graph. A short post-collection heap measurement cannot rule out long-session growth. The next acceptance test should compare complete diagnostic identities and locations, types and elaborations after renames, shadowing, moved definitions, changes to module exports and probes. Include project switches and cold open, then measure time and retained memory through long sessions.

**Scope of the game examples.** The [Gnome Dig PR](https://github.com/hazelgrove/hazel/pull/3446) and [Gnome World PR](https://github.com/hazelgrove/hazel/pull/3202) depend on experimental language and editor features. Dry runs exposed differences in history handling, binding analysis and editor interfaces. A fair full-game test needs each branch’s own unmodified baseline and a verified instrumented build on that same revision. Timing error recovery on dev would answer a different question.

## Related work

[Adapton’s original demand-driven approach](https://adapton.org/) separates changing inputs from requesting results. [Report 036](https://adapton.github.io/adapton-reports/036/) studies fixed demand in hybrid graphs. Here the application also controls when diagnostics are requested. The [Modular Editors cell UI](https://github.com/hazelgrove/hazel/pull/3580) illustrates why the unit displayed on screen and the unit of analysis can differ. A closed definition can still determine an open definition’s error.

## Conclusion

The editor and the scope benchmark answer different questions. In the editor, the most expensive operation on an early edit was comparing accumulated results. After removing that cost, we could reuse nearly all individual binding analyses by separating their writes from the incoming map. Replaying each write still left DefStatics ahead. Reusing the finished body made early checks faster across the completed chain sizes. The time to the visible frame was more variable, and a structural check can still traverse the unchanged body. Parsing the changed expression alone reduced the cost further. The cell swap suggests that the useful boundary for reuse lies inside the hidden wrapper. The two checkers agreed on diagnostic payloads and elaborations for those traces. Choosing a checker for Hazel still requires edits that change which definitions are visible and tests of the cost of opening large programs.

## Reproduction and implementation notes

[Research PR #3633](https://github.com/hazelgrove/hazel/pull/3633) records the earlier experiments. The runs include [validated undo](https://github.com/hazelgrove/hazel/actions/runs/52036005792), [per-definition reuse](https://github.com/hazelgrove/hazel/actions/runs/52065007517) and [fixed timers](https://github.com/hazelgrove/hazel/actions/runs/52067369689). See the [checker integration](https://github.com/hazelgrove/hazel/blob/1a92ca45fac16da98bfac4821a867195f4e159c9/.browser17/definitions.py) and [adaptive policy](https://github.com/hazelgrove/hazel/blob/1a92ca45fac16da98bfac4821a867195f4e159c9/.browser17/measure.py).

The [stress driver](https://github.com/hazelgrove/hazel/blob/d40a7069e3397dd858e18b5783447bc4d1d59d24/.browser17/debounce_sessions.py) and [workflow](https://github.com/hazelgrove/hazel/blob/d40a7069e3397dd858e18b5783447bc4d1d59d24/.github/workflows/measure-undo.yml) pin the inputs. The [stress run](https://github.com/hazelgrove/hazel/actions/runs/52069956287) saved nine sessions per included job. Its CI summary erroneously expected five trials instead of three. We corrected the trial count and recomputed from the saved rows. The red summary jobs are not passing CI. We excluded the probes example because the paste yielded a malformed ending and 978 user errors that persisted through the correction. This post-run exclusion limits generalization.

Unpack one artifact per folder. Put the twelve ADT, polymorphism and color folders under `stress-rows` and run `python3 summarize.py stress-rows > stress.json`. The script checks paired sources, keys, diagnostic counts and refresh totals before aggregation. See [summarize.py](summarize.py). Run `python3 render.py` with Pandoc installed to rebuild the page. Historical summaries can be checked against their linked jobs. CI artifacts have limited retention.


### What a definition memo receives

```ocaml
Adapton.memo(name, analyze_definition,
  (p, def, ancestors_inclusive, ctx, probe_ids, is_in_filter, m))
```

> The changed body is absent. The environment and incoming map remain, which can invalidate reuse downstream. The name includes the tutorial cell and syntax identity.

### What a repair changes

```ocaml
Adapton.put(r.inputs[j], (let_e.annotation, p, def, r.ids[j]))
```

> The same cell write precedes both demands. The standing loop keeps its observer live between edits. Its schedule assumes a stable order and forward writes. An insertion or move needs a new schedule or a fallback.

