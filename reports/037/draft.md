# What should Hazel reuse when you edit a program?

**Adapton implementation notes · Report 037 · Work in progress · Updated 27 December 2026**

[Results](#results) · [DefStatics](#modular) · [Larger chains](#can-an-early-edit-stop-at-the-first-binding) · [Focused parsing](#can-hazel-avoid-rebuilding-the-unchanged-syntax) · [Standing](#standing) · [Why the gap?](#why-does-focused-standing-check-an-early-edit-faster-wip) · [Recommendation](#decision) · [Reproduction](#reproduction)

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

@@SCOPE@@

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

@@STRESS@@

@@WORLD@@

## Modular Editors and DefStatics {#modular}

[Modular Editors #2469](https://github.com/hazelgrove/hazel/pull/2469) is a serious alternative. [DefStatics](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re) tracks which items use changed bindings, can analyze individual module members and maintains a merged editor result. Its specialized invalidation logic is valuable when an early edit leaves many later definitions independent. Adapton offers a reusable engine for dependency tracking, but the integration still has to choose safe names, inputs and output boundaries.

@@MISSES@@

@@PREFIX@@

@@MOD@@

## Does Standing demand help? {#standing}

[Hazel Report 098](https://matthewhammer.org/hazel/reports/098/) and [Adapton Report 017](https://adapton.github.io/adapton-reports/017/) studied generated programs before Standing. At 400 large definitions, Report 017 measured 12.21 ms for a typical DefStatics forward edit and under 1 ms for either Adapton prototype. The recorded chain told a different story. The optimized whole check took 144.58 ms, General 168.67 ms, Bespoke 92.02 ms and DefStatics 193.34 ms over the trace. The prototypes retained local maps while DefStatics maintained a merged answer. These are historical checker measurements, separate from Chrome.

@@STANDING@@

## Discussion and recommendation {#decision}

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

[Adapton’s original demand-driven approach](https://adapton.org/) separates changing inputs from requesting results. [Report 036](../036/) studies fixed demand in hybrid graphs. Here the application also controls when diagnostics are requested. The [Modular Editors cell UI](https://github.com/hazelgrove/hazel/pull/3580) illustrates why the unit displayed on screen and the unit of analysis can differ. A closed definition can still determine an open definition’s error.

## Conclusion

The editor and the scope benchmark answer different questions. In the editor, the most expensive operation on an early edit was comparing accumulated results. After removing that cost, we could reuse nearly all individual binding analyses by separating their writes from the incoming map. Replaying each write still left DefStatics ahead. Reusing the finished body made early checks faster across the completed chain sizes. The time to the visible frame was more variable, and a structural check can still traverse the unchanged body. Parsing the changed expression alone reduced the cost further. The cell swap suggests that the useful boundary for reuse lies inside the hidden wrapper. The two checkers agreed on diagnostic payloads and elaborations for those traces. Choosing a checker for Hazel still requires edits that change which definitions are visible and tests of the cost of opening large programs.

## Reproduction and implementation notes {#reproduction}

[Research PR #3633](https://github.com/hazelgrove/hazel/pull/3633) records the earlier experiments. The runs include [validated undo](https://github.com/hazelgrove/hazel/actions/runs/52036005792), [per-definition reuse](https://github.com/hazelgrove/hazel/actions/runs/52065007517) and [fixed timers](https://github.com/hazelgrove/hazel/actions/runs/52067369689). See the [checker integration](https://github.com/hazelgrove/hazel/blob/1a92ca45fac16da98bfac4821a867195f4e159c9/.browser17/definitions.py) and [adaptive policy](https://github.com/hazelgrove/hazel/blob/1a92ca45fac16da98bfac4821a867195f4e159c9/.browser17/measure.py).

@@REPRO@@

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

