# Incremental Type-Checking in Hazel

**Report 037 · Work in progress · 28 December 2026 · Component measurements**

[Edits](#introduction) · [Setup](#techniques-and-experimental-setup) · [Results](#results) · [Demand audit](#demand-audit) · [Discussion](#discussion) · [Replay](#reproduction-and-implementation-notes) · [Loop API](#which-calls-repeat)

## Abstract

When a programmer changes a literal, the interesting part of type checking may be a distant use. Adapton can reach that use cheaply in our [fixed-name experiment](cost-pair-type.svg). Ordinary DefStatics has a stronger result when a [rename changes which binder is visible](cost-last.svg). The difference depends on what each implementation carries from one definition to the next. Our [demand audit](#demand-audit) found traversals that prevent the browser client from qualifying as a polished Adapton benchmark.

## Introduction

Consider a sequence of lets. Change the first integer to another integer and the following definitions can usually keep their types. Change it to a float and a distant integer addition may need a diagnostic. Now rename an inner binding so that it shadows an outer float. The spelling at the addition stays the same, but the use now refers to a different definition. Finally, change only the last expression. The definitions may all survive while their enclosing expressions need new answers.

<!-- EDIT-TOUR -->

The illustrations link to the [earlier instrumented experiment](technical.html). The current [fixed-name plots](cost-pair-mixed.svg), [scope experiment](cost-middle.svg) and [final-expression experiment](cost-finish.svg) separate these questions.

## Techniques and experimental setup

Fresh checks from scratch. Ordinary DefStatics reuses per-definition answers. Prefix schedules chunks through a tree. Standing registers dependencies and schedules affected work. We use one definition per loop chunk (K0) and a separate name index with nine hash bits, one bit per hop (D9, w1). The graph variants use WebAssembly for symbol hashing. The [instrumented controls](technical.html#results) use different builds. Keep the series separate.

![Hazel timing boundaries](timers.svg)

The **checker** timer starts after shared term preparation. It includes graph construction on the initial paste and ends when the visible checker returns its static answer. Hidden checking uses Fresh. The **visible cell** timer also includes evaluator request preparation. It ends before worker execution and paint. We hold the whole-request policy fixed for the checker comparison and test evaluator policies separately. Fresh validation runs outside both ranked samples.

We ran Chromium 140.0.7339.16 on AC power with the balanced profile, one warm page per arm, forward and reverse orders, and a separate audit. The [kit](browser-037.tar.gz) includes the pinned Hazel browser bundle, generated inputs, source guards and raw rows. See the [protocol](MEASUREMENT.md) for timing and exclusions. Nested DefStatics* remains in the [reference plots](technical.html#results) only. It can miss warnings.

**How to read a plot.** Cumulative milliseconds are modeled as **B + A × edits**. B is the median initial run across the two orders. A is the median over the selected repairs from both. Move the slider to zero to see startup. The legend gives the first whole edit where a line strictly beats the baseline and continues to do so under the model. DS means ordinary DefStatics. Where a follow-up lacks a matched Fresh timing we compare with DS directly. Projections beyond the trace are hypotheses. Actual key order can change the crossing.

## Results

### A distant reader with two inputs

Start with `a0 = 1`, `b0 = a0` and a distant `a199 = b0 + b198`. The intervening chain restarts at `b1 = a1`. Type three digits, paste `.5`, undo, redo and undo. The type panel groups the paste and history transitions. All panels share the same initial paste of 400 definitions.

![pair-mixed](cost-pair-mixed.svg)

![pair-digits](cost-pair-digits.svg)

![pair-type](cost-pair-type.svg)

At [zero](cost-pair-mixed.svg), DefStatics costs 30.85 ms, Fresh 31.30, Standing 33.70 and Prefix 35.85. At [edit two](cost-pair-mixed.svg), Standing reaches 36.80 and Prefix 39.25 against 39.65 for DefStatics. The [measured sequences](comparisons.html#two400-mixed) sustain a lead over DefStatics from edit 4 in both orders for Standing and edits 5 and 4 for Prefix. The median model smooths over the order of cheap and expensive keys.

The gap widens from [same-type edits](cost-pair-digits.svg) (1.50 ms Standing, 2.00 DefStatics) to [type changes](cost-pair-type.svg) (1.55 and 4.65). Compare the [near reader](comparisons.html#near400-mixed), [one operand](comparisons.html#one400-mixed), [shadowing](comparisons.html#shadow400-mixed) and [later use](comparisons.html#later400-mixed). The last case failed the warning check. The [full gallery](comparisons.html) also includes smaller and larger inputs and the earlier failed rename controls.

### Why did Adapton look slower?

A checker can finish quickly and still leave Hazel with a large evaluator request. We tested ordinary DefStatics with its usual pieces, Standing with a whole request, and Standing with pieces derived from the graph. The next plot includes the surrounding visible cell.

![pieces](cost-pieces.svg)

At [startup](cost-pieces.svg) the three costs are 41.90, 47.20 and 55.95 ms. Across seven keys the respective medians are 8.15, 9.95 and 5.35 ms. The pieces prototype reused 399 of 401 pieces on each of the four new requests. Median preparation on those keys was 1.05, 7.15 and 1.75 ms. History actions sent no new request. Across 14 timed edits per arm no visible cell exceeded 16.7 ms. Frame latency also includes other work.

At [seven edits](cost-pieces.svg) the model favors Standing with pieces. Actual totals were 90.5 and 92.7 ms for DefStatics, 105.0 and 109.2 for whole requests, and 95.9 and 92.1 for graph pieces. The winner changed with order. In a separate worker audit all five decoded requests agreed with whole-request elaboration, targets and 1,201 projected entries. Full source-key coverage, modules and changing probes still need tests.

### Renaming a binder

With outer `a = 1.5` and inner `a0 = 1`, delete the zero, undo, redo, add an x, undo and redo. The use `a + 1` moves between binders. The scoped prototype tracks referenced bindings and updates use counts. It normalizes a singleton unused warning on a top-level pattern to match the ordinary representation and retains the binder ID. Audit diagnostics and elaboration agreed on these traces.

![middle](cost-middle.svg)

![last](cost-last.svg)

With the use in [let 199](cost-middle.svg), median repair is 3.40 ms for ordinary DefStatics, 14.65 for Prefix and 14.40 for Standing. In [let 399](cost-last.svg) the corresponding costs are 4.60, 13.85 and 14.25. Both graph schedules reuse 397 of 399 steps after they wake. The step reads the preceding scope and accumulated answer together. A changed predecessor propagates before the local lookup can establish reuse.

### Finishing a final expression

![finish](cost-finish.svg)

Changing the final literal leaves the definitions alone. Reusing the finishing result at each enclosing let reduced Standing's median from 7.65 to 3.20 ms against 3.70 for DefStatics. [At five edits](cost-finish.svg), startup still matters. The two observed totals were 51.5 and 54.6 ms with caching and 53.3 and 47.0 for DefStatics. All 400 frames were still visited. Removing the final use invalidated all 400 cached results in the negative control.

### More definitions and more readers

In the short trace we paste `.5` and undo. The sparse program has one distant sum using `b0`. The fan-out program distributes 50 such sums through the chain.

![sparse](cost-sparse.svg)

At [1,600 definitions](cost-sparse.svg), initial costs are 189.00 ms Fresh, 195.05 DefStatics and 203.80 Standing. Median repair is 190.30, 22.20 and 9.00 ms. The [model at one edit](cost-sparse.svg) puts Standing ahead of DefStatics, but the first order took 212.0 versus 211.0 ms through paste. Through undo Standing led in both orders, 219.1 versus 234.2 and 224.2 versus 242.9. After collection, the two final JavaScript heap samples were 136.2 and 136.9 MiB for Standing, 133.9 and 134.4 for DefStatics. These are whole-page measurements.

![many](cost-many.svg)

![large](cost-large.svg)

The [400-definition case](cost-many.svg) and the [1,600-definition case](cost-large.svg) produced 50 visible diagnostics on each side but the first differed at field `.0.2` on paste. Elaboration agreed and undo passed. We exclude Standing until we distinguish ordering from a different diagnostic identity. In a separate sparse audit at 1,600 definitions, the graph submitted one input and ran three step callbacks on the type change. DefStatics visited 1,601 entries. These counts describe different operations.

The [6,400-definition browser attempt](large-paste.txt) timed out waiting for the first refresh after the initial paste in the ordinary arm at 300 seconds. We have no paired browser result at that size. The native counts below come from a separate workload.

## Demand audit

[Report 22](../022/#classification) and the [design guide](../design-patterns/#linear-redemand) require direct access to the edit and to one cached result. A single call can hide a linear walk. The browser results are **component measurements** regardless of crossover.

The [independent audit](https://github.com/Adapton/adapton-reports/issues/88#issuecomment-8164013160) identified work after the graph returns. We [counted callback invocations](https://github.com/hazelgrove/hazel/blob/34430111bf82cffef3acc7558a6c6754e7bd4c12/.browser17/report037/next/folds.py) within the visible checker timer in separate Standing runs. Paste and undo gave identical counts at each size.

| Definitions | Input submissions | Step bodies | Enclosing frames | Error entries visited | Warning entries visited |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 400 | 1 | 3 | 0 | 1,601 | 1,601 |
| 1,600 | 1 | 3 | 0 | 6,401 | 6,401 |

The wrapper rebuilt diagnostic lists from the info map twice per edit, once for errors and once for warnings. A successful graph cutoff still leaves those scans inside the plotted cost. Neither probe callback executed on these inputs. The [raw summaries](followup.json) use keys `400-wrapper` and `1600-wrapper`.

Other paths have additional costs.

* The fixed-name first-binding shortcut can submit a single input. General edits can rediscover and submit the let sequence.
* Renames propagate a bundled answer down the suffix. A cache hit after that propagation still costs work.
* Cached finishing visits the enclosing lets. Evaluator pieces scan statics to decide which pieces to reuse.

The intended path is **indexed write → one cached root → persistent answer**. Branches demand at most two children. Only a separate validator may enumerate the result. A real change to many readers may require proportional work. An unconditional walk to find them fails this protocol.

A [native dependency test](root.ml) limits candidates to two possible binders. It checks the full persistent result against a separate left-to-right oracle after each change, including shadowing, missing names, restoration and a repeated write. With one distant reader at 400, 1,600 and 6,400 positions the first rename ran two leaves and 17, 21 and 25 joins. With 50 readers it ran 51 leaves and 202, 304 and 406 joins. An unchanged write ran zero bodies. The [counts](root.csv) include forces and readers scanned. This isolates dependency structure and omits Hazel type checking.

## Discussion

The [distant use](cost-pair-type.svg) benefits from a direct binding edge. The [rename](cost-last.svg) exposes an additional predecessor edge. Removing it safely requires a way to invalidate lookups when a name becomes visible, disappears or acquires a nearer binder. An index of existing successful uses alone misses previously unbound uses. The [finishing experiment](cost-finish.svg) shows why making every visit cheaper still leaves a traversal.

For the [Hazel draft](https://github.com/hazelgrove/hazel/pull/3633), keep the experiment opt-in. First maintain scoped lookup and warning summaries independently of the accumulated answer. Then return persistent elaboration, diagnostics and evaluator pieces through one bounded-degree root. Test probe changes and exact diagnostic identities. Count clean requests, visited frames, direct dependencies and worst repairs before revisiting chunk sizes. The [review thread](https://github.com/Adapton/adapton-reports/issues/88) tracks these checks.

## Conclusion

The [fixed-name result](cost-pair-mixed.svg) makes selective dependency tracking worth pursuing. The [rename](cost-middle.svg) and [demand audit](#demand-audit) show where the current adapter still pays for unrelated definitions.

## Reproduction and implementation notes

[Download the browser kit](browser-037.tar.gz) · [Replay instructions](REPRODUCE.md) · [Follow-up samples](followup.json) · [Original timer controls](technical.html) · [Code under review](https://github.com/hazelgrove/hazel/tree/71ab8b91813044a560db0c0a91ace3f2131703b5/.browser17/report037)

## Appendix · Adapton calls in the definition loop

### Which calls repeat?

Setup derives names with `Symbol.text`, `Symbol.tag` and `Symbol.call`. The loop prepares handles and thunks. A step reads the input and relevant binding cells with `get` and publishes changed destinations with `put`. A cached root should be the only client demand. See the [call-by-call implementation notes](technical.html#which-calls-repeat) for the original API mapping and symbol allocation experiments.
