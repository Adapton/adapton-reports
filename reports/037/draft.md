# What should Hazel reuse when you edit a program?

**Adapton implementation notes · Report 037 · Work in progress · Updated 27 December 2026**

[Results](#results) · [DefStatics](#modular) · [Standing](#standing) · [Recommendation](#decision) · [Reproduction](#reproduction)

## Abstract

Hazel can reuse an earlier answer on undo, reuse unchanged definitions as you type, or change when it asks for diagnostics. These choices solve different problems. Our Chrome replays show a clear benefit from validated history reuse. Per-definition Adapton reduces checker work on late edits, but much of the wait is elsewhere. Adaptive scheduling shortens some waits and can make the browser busier. In a separate fixed-order replay, Standing reduced setup time, with mixed effects on later repairs. With the editor and timer held fixed, DefStatics retained a clear advantage in statics work. Mixed-session times were close across the incremental modes. Neither prefix reuse nor Standing materially improved them. We recommend testing each change independently.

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

@@PREFIX@@

@@MOD@@

## Does Standing demand help? {#standing}

[Hazel Report 098](https://matthewhammer.org/hazel/reports/098/) and [Adapton Report 017](https://adapton.github.io/adapton-reports/017/) studied generated programs before Standing. At 400 large definitions, Report 017 measured 12.21 ms for a typical DefStatics forward edit and under 1 ms for either Adapton prototype. The recorded chain told a different story. The optimized whole check took 144.58 ms, General 168.67 ms, Bespoke 92.02 ms and DefStatics 193.34 ms over the trace. The prototypes retained local maps while DefStatics maintained a merged answer. These are historical checker measurements, separate from Chrome.

@@STANDING@@

## Discussion and recommendation {#decision}

**For the Hazel team, the strongest near-term case is validated history reuse.** Keep a fallback for every uncertain hit. Keep the current typing delay by default. Evaluate a burst-aware alternative independently. The narrow case for Adapton today is reducing repeated analysis when the unchanged prefix is expensive. The value of a general dependency engine grows if other clients can share that work. We have yet to measure that benefit in the editor.

The costs include an OCaml dependency, retained maps and environments, equality decisions, invalidation rules and an additional lifetime to manage when documents close. A three-entry history bound does not bound the definition graph. A short post-collection heap measurement cannot rule out long-session growth. The next acceptance test should compare complete diagnostic identities and locations, types and elaborations after renames, shadowing, moved definitions, changes to module exports and probes. Include project switches and cold open, then measure time and retained memory through long sessions.

**Scope of the game examples.** The [Gnome Dig PR](https://github.com/hazelgrove/hazel/pull/3446) and [Gnome World PR](https://github.com/hazelgrove/hazel/pull/3202) depend on experimental language and editor features. Dry runs exposed differences in history handling, binding analysis and editor interfaces. A fair full-game test needs each branch’s own unmodified baseline and a verified instrumented build on that same revision. Timing error recovery on dev would answer a different question.

## Related work

[Adapton’s original demand-driven approach](https://adapton.org/) separates changing inputs from requesting results. [Report 036](../036/) studies fixed demand in hybrid graphs. Here the application also controls when diagnostics are requested. The [Modular Editors cell UI](https://github.com/hazelgrove/hazel/pull/3580) illustrates why the unit displayed on screen and the unit of analysis can differ. A closed definition can still determine an open definition’s error.

## Conclusion

Keep the history fast path and the checker experiment independently reviewable. Keep DefStatics as the leading checker for these workloads. For Adapton, identify which binding misses still consume the most time before investing further in scheduling. An editor adoption decision needs evidence that the same answers arrive sooner without unacceptable CPU or memory costs.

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

