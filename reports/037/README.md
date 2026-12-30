# Incremental Type-Checking in Hazel

**Report 037 · Work in progress · 29 December 2026 · Prepared checker experiment**

[The edit](#the-edit) · [Design](#what-the-graph-replaces) · [Setup](#experimental-setup) · [Counts](#which-items-ran) · [Correctness](#what-the-checks-caught) · [Crossover plots](#what-reuse-costs) · [Inner bindings](#inside-one-helper) · [Point queries](#what-does-the-editor-ask-for) · [Discussion](#discussion) · [Artwork](#artwork) · [Reproduction](#reproduction)

## Abstract

When a binding changes, Hazel must find the expressions that depend on it. Can we simplify that search by recording what the checker reads? We replace the reader-selection rule in Hazel’s DefStatics checker with an Adapton graph. Both policies revisit [the same bodies](#which-items-ran). The graph costs more to build and often less to repair on [flat chains](#what-reuse-costs). With [nested definitions](#nested-bodies), that advantage nearly disappears. Inside a [large helper](#inside-one-helper), tracking reads helps when a type changes. For a digit edit, most of the saving comes from indexing the result. Which work the checker can skip also depends on [what the editor requests](#what-does-the-editor-ask-for). Both policies return [stale scope information](#what-the-checks-caught) in one test. A simpler rule for finding readers still leaves the checker responsible for every answer the editor can request.

## The edit

A programmer changes the value of a0. The next definition copies that value into b0. Far down the file, a sum uses b0. Which of these definitions should Hazel check again?

```ocaml
let a0 = 12 in
let b0 = a0 in
let a1 = 1 in
let b1 = a1 in
(* independent definitions continue here *)
let a799 = b0 + b798 in
let b799 = a799 + b798 in
b799 + 5
```

Change `1` to `12`. The value changes, but the type that a0 exports stays the same. Now paste `.5` after `12`. The new type travels through the copy to the sum, where integer addition now needs a diagnostic. Why should this second edit cost more than checking those three sites?

![A type change travels forward to a distant use. The summary of that use travels back through the intervening definitions.](item-path.svg)

The type travels forward to its readers. The diagnostic travels back. Each let encloses the rest of the program, so its summary includes the answer for that body. A diagnostic near the end can therefore change summaries all the way back to the start. We vary how the checker finds readers and keep the summary algorithm fixed.

## What the graph replaces

### The shared item

[DefStatics](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re#L15-L57) splits a top-level let chain into items. For each binding, [the checker](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re#L1517-L1555) temporarily replaces the remaining body with a hole. It can then analyze that definition independently given the incoming context. The final expression is an item too.

| Item field | What it records |
| --- | --- |
| `d_ctx_in`, `d_ctx_out` | Bindings in scope before and after this item |
| `d_map` | Information attached to individual syntax nodes |
| `d_exports` | Bindings made available to later items |
| `d_free`, `d_tfree` | Free value and type names used to decide reuse |
| `d_elab`, diagnostic IDs | Elaborated syntax and the identities of reported problems |

### Finding readers

Ordinary DefStatics compares old and new exports. It carries the names that may have changed along the chain and checks them against each item’s free names. Shadowing can remove a name from that set. An unchanged item can still need a new incoming context.

The [Adapton variant](https://github.com/hazelgrove/hazel/blob/1522a83e073fa9c38620bd54b763d331d17617f5/.browser17/report037/shared37/chain.js) gives each item an input cell and a memoized computation. A lookup reads a version counter for the spelling, even when the lookup fails. The ordinary context still determines which binding is visible. If DefStatics’s [export comparison](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re#L394-L418) reports a change, the graph advances the affected counters. A reader can then run again without consulting its free-name list.

For example, delete the zero in `let a0 = 1` so it becomes `let a = 1`. If an outer `a` was a float, a later `a + 1` changes which binder it sees. If there was no outer `a`, the edit resolves an error. In the second case there was no successful binding to record. The failed lookup itself supplies the dependency.

### Deciding which summaries survive

[DefStatics’s summary pass](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re#L767-L850) walks back from the end. It uses `sums_still` to keep the unaffected suffix, then rebuilds summaries toward the start. Both incremental arms use this pass. Adapton’s binary tree schedules item checks. It does **not** combine the summaries. A tree of composable summaries would be a separate experiment.

### Returning Hazel’s answer

Both arms use DefStatics’s map updates and overlays to reconstruct enclosing expressions, combine diagnostics and account for binders whose uses appear later. A future graph might retain separate outputs per subtree. That would still need to preserve diagnostic order, warning payloads, scope and elaboration. DefStatics’s nested module memo remains outside this experiment. Nested right-hand sides here are checked inside their enclosing item.

## Experimental setup

### Three lines on identical inputs

* **[Fresh](https://github.com/hazelgrove/hazel/blob/1522a83e073fa9c38620bd54b763d331d17617f5/.browser17/report037/replay37/replay.js)** clears DefStatics history before every call. This is a from-scratch calculation with the same item decomposition.
* **[DefStatics](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re#L2212-L2416)** retains the previous item list, maps and summaries. It runs the ordinary chain repair.
* **[Adapton](https://github.com/hazelgrove/hazel/tree/1522a83e073fa9c38620bd54b763d331d17617f5/.browser17/report037/shared37)** retains the graph, item slots and ordinary aggregate state. It replaces the flat item-selection loop. Each repair scans incoming nodes, submits the changed input, demands one root, rethreads contexts and materializes the list DefStatics consumes.

### From a key to a sample

1. In Chromium, paste a generated program and apply each edit. Check the complete source after every key. Save the visible cell’s settings, probes and prepared term for each state.
2. Replay that same sequence through all three policies. In a separate audit, record the exact body and summary positions. Compare ordered diagnostic records, elaboration and sampled context lookups with another history-cleared calculation.
3. Replay all six orders of the three policies. Start each trace with empty checker history and charge graph construction to its first call. Time only the common DefStatics entry point through return of its answer. Parsing, worker requests, rendering and validation sit outside the clock. This measures checker startup on a warm page. The Wasm symbol helper is already loaded.
4. Report medians across these orders. The repetitions share one captured trace and browser session per fixture. Small differences may reflect run order, allocation or garbage collection. [Individual samples and site lists](shared-items.json.gz) are available for inspection.

### The programs

Our primary size is **1,600 let bindings**. We use 400 as a small control and attempt 6,400 as a stress test. Each flat chain adds a final expression. A [source survey of Gnome World](https://github.com/Adapton/adapton-reports/issues/88#issuecomment-8165518792) found roughly 74 top-level let lines out of 550 across 16 rule modules and a preamble. We use this ratio to generate a second shape with unevenly sized nested right-hand sides. At 1,600 lets it has 215 top-level bindings. This is a synthetic test of granularity. It does not recreate the modules, signatures or behavior of Gnome World.

| Trace | Edit sequence | Dependency being exercised |
| --- | --- | --- |
| Sparse | Append `2`, paste `.5`, undo, redo, undo | Same type first, then a changed type reaching one distant sum through a copy |
| 50 readers | Same keys with 50 sums reading the copy | One export reaches many bodies |
| Nested bodies | Same keys with a use inside the last right-hand side | One item can contain many local bindings |
| Final expression | Append `2`, append `3`, undo, redo, append `4` | Only the last item changes |
| Shadowing | Delete the zero, undo, redo, type `x`, undo, redo | The distant sum using `a` switches between an inner integer and an outer float |
| Missing name | Same rename sequence with no outer `a` | An unbound use at binding 199 becomes bound and unbound again |

## Which items ran?

The two incremental policies visited exactly the same positions at every audited step. Fresh visited every body and rebuilt every summary. The figure shows the first edit of each class. The digit and type rows share a sparse program. The 50-reader and nested rows show the first type change. “Graph reads” counts lookup calls, including repeated queries. The last column counts expression records where at least one lookup differed.

![The flat chain in source order. Each pair shows the sites both incremental policies visited for analysis and for summary rebuilding. Nearby marks can overlap. The counts at right are exact.](item-sites.svg)

| Edit | Items | Bodies each | Sums each | Graph reads | Stale contexts each |
| --- | --- | --- | --- | --- | --- |
| [Digit](cost-item-1600-digit.svg) | 1601 | 1 | 1 | 1 | 0 / 4,801 |
| [Type change](cost-item-1600-type.svg) | 1601 | 3 | 1599 | 9 | 4,793 / 4,801 |
| [50 readers](cost-item-1600-fan.svg) | 1601 | 52 | 1599 | 254 | 4,695 / 4,899 |
| [Nested bodies](cost-item-1600-bodies.svg) | 216 | 2 | 215 | 34 | 3,402 / 3,419 |
| [Final expression](cost-item-1600-end.svg) | 1601 | 1 | 1601 | 1 | 0 / 4,801 |
| [Shadowing](cost-item-1600-rename.svg) | 1601 | 2 | 1599 | 4 | 4,793 / 4,801 |
| [Missing name](cost-item-1600-missing.svg) | 1601 | 2 | 199 | 4 | 4,793 / 4,801 |

The sparse type change reaches positions 0, 1 and 1,598, counting from zero. Moving from one distant sum to 50 changes the body count from 3 to 52. Both traces still rebuild 1,599 summaries. Changing the final literal checks just the last body and rebuilds all 1,601 summaries. A count of executed bodies alone conceals the main difference between the digit edit and the final edit.

## What the checks caught

### Ordinary DefStatics and Adapton both retain stale expression contexts

The policies agreed about which items to visit. Did they also agree with Fresh about which names were in scope? We queried `a`, `a0`, `ax`, `b0`, `a1` and `absent`. Every sampled lookup at an item’s entrance matched Fresh. Ordered diagnostics and elaboration also matched. Inside expressions, the sparse type change exposed a discrepancy. In each incremental result, **4,793 of 4,801 expression records** disagreed with Fresh on at least one sampled name. Undo restored agreement.

The [6,400-let nested trace](cost-item-6400-bodies.svg) shows the same discrepancy in **13,648 of 13,665** records in each incremental arm. This finding applies to the pinned modular-editors checker. The audit does not test a shipping editor or show that a user received a stale completion.

A clean item can receive a current `d_ctx_in` while keeping its previous `d_map`. A lookup through a stored expression context can therefore find an old type or binder. This measures a real difference in answers. It does not establish how often an editor user sees it. A completion query at an otherwise unchanged expression is a useful next test. We report timings for the diagnostic and elaboration comparison only. No full-context parity claim follows from these plots.

### Deliberately remove one dependency

In a separate [400-binding negative control](https://github.com/hazelgrove/hazel/blob/1522a83e073fa9c38620bd54b763d331d17617f5/.browser17/report037/replay37/mutate.py), we removed `b0` from the ordinary free-name test. In a second run we suppressed the graph read for `b0` while allowing the lookup to return its value. Each modified checker ran two bodies instead of three and missed the error on paste and redo. All three original arms reported it. This control tests a single missing edge. It does not replay historical module bugs.

## What reuse costs

If we keep making the same kind of edit, when does cheaper repair pay for startup? Each plot models cumulative milliseconds as **B + A × edits**. B is the median initial cost. A is the median repair cost for that edit class across all orders, including history actions in the class. The digit and type lines start at the same B. Each line repeats its own class from edit zero. The legend gives the first whole edit where the line pulls ahead of Fresh and stays ahead. The table compares Adapton with ordinary DefStatics. “Never” means the fitted lines show no sustained lead.

| Edit | Fresh B / A | DefStatics B / A | Adapton B / A | Projected edits until Adapton beats DefStatics |
| --- | --- | --- | --- | --- |
| [Digit](cost-item-1600-digit.svg) | 178.95 / 180.80 | 180.20 / 5.95 | 192.75 / 3.70 | 6 |
| [Type change](cost-item-1600-type.svg) | 178.95 / 178.40 | 180.20 / 17.45 | 192.75 / 13.10 | 3 |
| [50 readers](cost-item-1600-fan.svg) | 178.40 / 178.95 | 180.15 / 25.45 | 193.05 / 21.85 | 4 |
| [Nested bodies](cost-item-1600-bodies.svg) | 89.85 / 90.70 | 89.65 / 3.80 | 97.65 / 3.90 | Never |
| [Final expression](cost-item-1600-end.svg) | 183.95 / 181.45 | 176.45 / 14.05 | 194.00 / 11.65 | 8 |
| [Shadowing](cost-item-1600-rename.svg) | 174.80 / 178.05 | 174.70 / 16.45 | 193.35 / 13.10 | 6 |
| [Missing name](cost-item-1600-missing.svg) | 177.90 / 176.30 | 173.80 / 7.75 | 185.05 / 4.25 | 4 |

Clear **Show Fresh on all plots** beneath any interactive chart to zoom in on the incremental engines throughout the page. The vertical scale tightens and the legend switches to the first edit that beats DefStatics. Select the checkbox again to restore Fresh. Your edit positions stay in place.

### A digit and a type change

![item-1600-digit](cost-item-1600-digit.svg)

![item-1600-type](cost-item-1600-type.svg)

At [edit zero](cost-item-1600-type.svg), Adapton starts 12.55 ms behind DefStatics. After each modeled type change it recovers 4.35 ms. At [edit two](cost-item-1600-type.svg) the cumulative estimates are 218.95 and 215.10 ms. At [edit three](cost-item-1600-type.svg) they are 232.05 and 232.55 ms. A digit saves less each time, so its [modeled crossing is at six edits](cost-item-1600-digit.svg). We typed a single digit per trace. The six-digit projection extrapolates beyond that observation.

### One reader or many

![item-1600-fan](cost-item-1600-fan.svg)

With 50 readers the median repair costs rise to 25.45 ms for DefStatics and 21.85 ms for Adapton. At [four edits](cost-item-1600-fan.svg) Adapton’s modeled lead is 1.50 ms. Both policies recheck the same readers. The observed [whole traces](#whole-traces) differ by less than a millisecond at the median.

### Two ways to change a name

![item-1600-rename](cost-item-1600-rename.svg)

![item-1600-missing](cost-item-1600-missing.svg)

In [shadowing at edit six](cost-item-1600-rename.svg), the fitted lines put Adapton slightly ahead. In the actual six-edit trace DefStatics still has the lower median total. In the [missing-name case](cost-item-1600-missing.svg) Adapton crosses earlier. Both cases recheck two bodies, but the readers are at different positions. The earlier use needs only 199 summaries. This experiment cannot isolate a successful lookup from a failed one at the same distance.

### The final expression

![item-1600-end](cost-item-1600-end.svg)

[After five edits](cost-item-1600-end.svg) the modeled totals are 246.70 ms for DefStatics and 252.25 ms for Adapton. Both the model and the trace favor DefStatics at that point. Adapton’s lower repair median produces a [projected lead at eight](cost-item-1600-end.svg). The actual trace ends before that crossing.

### Nested bodies

![item-1600-bodies](cost-item-1600-bodies.svg)

[At startup](cost-item-1600-bodies.svg), the gap is 8.00 ms. The repair medians are 3.80 ms for DefStatics and 3.90 ms for Adapton. There is [no modeled recovery](cost-item-1600-bodies.svg). A tenth of a millisecond is too little to conclude that one policy consistently repairs faster. Both recheck the enclosing item that reads the changed name. Neither maintains a separate dependency graph for every inner let.

### Whole traces

These are observed sums of checker calls, including startup, in milliseconds. Each entry gives the median and range over the six orders. The type, 50-reader and nested traces each include a digit followed by four type-changing actions. Taking the median of a sum can give a different ordering than adding the medians.

| Trace | Fresh | DefStatics | Adapton |
| --- | --- | --- | --- |
| [Type change](cost-item-1600-type.svg) | 1076.40 (974.40–1113.30) | 254.85 (224.60–374.40) | 252.15 (227.30–262.50) |
| [50 readers](cost-item-1600-fan.svg) | 1077.50 (1039.40–1109.90) | 287.15 (275.80–457.20) | 286.20 (276.90–290.60) |
| [Nested bodies](cost-item-1600-bodies.svg) | 544.10 (532.90–648.30) | 108.65 (106.90–111.00) | 114.95 (110.90–140.20) |
| [Final expression](cost-item-1600-end.svg) | 1097.30 (1040.20–1233.10) | 248.15 (236.80–258.70) | 253.85 (242.80–271.80) |
| [Shadowing](cost-item-1600-rename.svg) | 1256.10 (1236.00–1281.50) | 274.55 (271.10–293.60) | 276.60 (265.60–301.20) |
| [Missing name](cost-item-1600-missing.svg) | 1237.40 (1141.30–1446.30) | 222.50 (202.60–238.10) | 211.70 (198.60–225.20) |

### Small control

At 400 lets, the [50-reader graph](cost-item-400-fan.svg) saves about a millisecond per repair, but the modeled lead begins at edit 12, beyond the slider. The [nested repair medians](cost-item-400-bodies.svg) coincide. The small and large flat programs differ in how far the final reader sits from the edit. Two sizes cannot establish a growth law.

| Edit | Items | Bodies each | Sums each | Graph reads | Stale contexts each |
| --- | --- | --- | --- | --- | --- |
| [Digit](cost-item-400-digit.svg) | 401 | 1 | 1 | 1 | 0 / 1,201 |
| [Type change](cost-item-400-type.svg) | 401 | 3 | 399 | 9 | 1,193 / 1,201 |
| [50 readers](cost-item-400-fan.svg) | 401 | 52 | 399 | 254 | 1,095 / 1,299 |
| [Nested bodies](cost-item-400-bodies.svg) | 55 | 2 | 54 | 34 | 841 / 858 |
| [Final expression](cost-item-400-end.svg) | 401 | 1 | 401 | 1 | 0 / 1,201 |
| [Shadowing](cost-item-400-rename.svg) | 401 | 2 | 399 | 4 | 1,193 / 1,201 |
| [Missing name](cost-item-400-missing.svg) | 401 | 2 | 199 | 4 | 1,193 / 1,201 |

| Edit | Fresh B / A | DefStatics B / A | Adapton B / A | Projected edits until Adapton beats DefStatics |
| --- | --- | --- | --- | --- |
| [Digit](cost-item-400-digit.svg) | 22.45 / 23.15 | 22.15 / 1.35 | 25.70 / 0.80 | 7 |
| [Type change](cost-item-400-type.svg) | 22.45 / 23.25 | 22.15 / 4.15 | 25.70 / 3.55 | 6 |
| [50 readers](cost-item-400-fan.svg) | 33.30 / 33.65 | 33.30 / 10.45 | 44.40 / 9.45 | 12 |
| [Nested bodies](cost-item-400-bodies.svg) | 18.80 / 19.50 | 18.70 / 1.10 | 21.20 / 1.10 | Never |
| [Final expression](cost-item-400-end.svg) | 22.80 / 21.70 | 21.45 / 2.80 | 23.95 / 2.35 | 6 |
| [Shadowing](cost-item-400-rename.svg) | 21.05 / 21.35 | 21.60 / 3.20 | 28.70 / 2.60 | 12 |
| [Missing name](cost-item-400-missing.svg) | 21.65 / 21.80 | 22.10 / 2.20 | 24.50 / 1.60 | 4 |

![item-400-digit](cost-item-400-digit.svg)

![item-400-type](cost-item-400-type.svg)

![item-400-fan](cost-item-400-fan.svg)

![item-400-bodies](cost-item-400-bodies.svg)

![item-400-end](cost-item-400-end.svg)

![item-400-rename](cost-item-400-rename.svg)

![item-400-missing](cost-item-400-missing.svg)

### Stress test

Hazel’s editor [timed out](stress.txt) loading the flat 6,400-let program. Its first refresh had yet to finish after 300 seconds. No prepared trace was available, so we cannot draw a flat 6,400-let comparison. The nested program completed. Its 861 outer bindings plus the final expression give 862 items. The digit rechecked one body. The type change rechecked two and rebuilt 861 summaries.

| Edit | Fresh B / A | DefStatics B / A | Adapton B / A | Projected edits until Adapton beats DefStatics |
| --- | --- | --- | --- | --- |
| [Nested bodies](cost-item-6400-bodies.svg) | 596.40 / 594.85 | 596.80 / 17.60 | 655.60 / 15.85 | 34 |

![item-6400-bodies](cost-item-6400-bodies.svg)

At [edit zero](cost-item-6400-bodies.svg), the graph pays 58.80 ms more than DefStatics. Its repair median is 1.75 ms lower. Even [ten modeled changes](cost-item-6400-bodies.svg) leave a gap of 41.30 ms. The projected crossing at edit 34 goes far beyond the four type-changing actions we measured. Median observed totals including the digit were 680.45 ms for DefStatics and 727.30 ms for Adapton. Both incremental results had stale lookups at 13,648 of 13,665 expression records after the type change.

## Inside one helper

The [nested experiment](#nested-bodies) changes a top-level literal. What happens when the edit itself is deep inside a definition? In this [pilot for issue 97](https://github.com/Adapton/adapton-reports/issues/97), we hold the outer program at 216 sites. Only the first helper grows. The other 213 helpers each contain five local lets. The other two sites are a control literal and the final expression.

### A digit and its reader

Here is the middle of the 200-let helper. The first edit appends a digit. The second pastes a fractional part, making the left operand of integer addition a float.

```ocaml
let u99 = u98 in
let focus = 1 in              (* 1 → 12 → 12.5 *)
let u101 = focus + u99 in
let u102 = u101 in
```

The plots separate two questions. Which bindings does the checker revisit? How much of the result must it rebuild?

| Line | What happens inside the edited helper |
| --- | --- |
| Fresh | Clear history and check the whole program. |
| DefStatics | Use ordinary item reuse. Check the changed helper again. |
| Adapton | Use the item graph to select helpers. Check the changed helper again. |
| Context | Give each local binding a computation that reads the entire preceding scope. |
| Reads | Track the local variables each binding actually reads. Finish the enclosing expressions normally. |
| Binding | Use the same reads and also index the literal’s occurrences in the result for the first digit edit. |

The inner graphs keep separate results for Hazel’s two passes because their scopes differ. One demand inside the selected item covers both passes. For each size we captured the same input twice, first in ascending size order and then descending. Each session rotates six engines through twelve orders. Each engine occupies each position twice. The [visible checker clock](#from-a-key-to-a-sample) includes setup for the initial result. The lines use 24 starts, 24 digit repairs and 96 type repairs per engine and size. Each trace contains one digit insertion. Repeating its median cost projects a crossover.

### Where the extra startup pays back

Hide Fresh and compare **Reads** with **Binding** at [zero edits](cost-local-200-digit.svg). On 200 lets the index raises startup from 98.95 to 105.30 ms. It cuts digit repair from 13.05 to 4.00 ms, saving more than its setup cost on the first digit. DefStatics starts at 89.10 ms, so Binding needs [two modeled digits](cost-local-200-digit.svg) to lead it, 113.30 versus 123.40 ms.

On a type change, Reads and Binding cost 12.35 and 12.10 ms. The index offers little here. Reads leads DefStatics at [edit 3](cost-local-200-type.svg), 136.00 versus 138.90 ms. Binding first leads at [edit 4](cost-local-200-type.svg), 153.70 versus 155.50 ms. Context costs 25.50 ms per repair, more than DefStatics at 16.60 ms. What each binding depends on matters.

![local-200-digit](cost-local-200-digit.svg)

![local-200-type](cost-local-200-type.svg)

At 50 lets Binding first leads DefStatics at [digit 3](cost-local-50-digit.svg) and [type edit 5](cost-local-50-type.svg). At five lets the extra 7.75 ms at startup buys only 0.50 ms per digit and 0.20 ms per type action. Neither projection crosses in the [first ten edits](cost-local-5-digit.svg). Small timing differences dominate these estimates.

![local-50-digit](cost-local-50-digit.svg)

![local-50-type](cost-local-50-type.svg)

![local-5-digit](cost-local-5-digit.svg)

![local-5-type](cost-local-5-type.svg)

### Does the measured trace agree?

Each entry is the median **total milliseconds** for one start, a digit insertion, a type change, undo, redo and undo. We sum within each trace before taking the median. These are observed totals. The lines above ask what would happen if a single class of edit repeated.

| Lets | Fresh | DefStatics | Adapton | Reads | Context | Binding |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 496.50 | 89.75 | 94.05 | 96.30 | 94.05 | 96.90 |
| 50 | 539.80 | 119.60 | 122.65 | 117.25 | 121.65 | 116.40 |
| 200 | 544.05 | 171.85 | 178.15 | 162.50 | 209.90 | 159.45 |

DefStatics wins the short helper. Binding leads on the two larger helpers, but the margin over Reads is small. At 200 lets it saves 12.40 ms over DefStatics across this trace and 3.05 ms over Reads.

We checked for regressions by repeating the five-engine harness without the Reads line on the same captured edits. The [control records](pilot/refresh97/README.md) agree on which of Binding and DefStatics wins the mixed trace at all three sizes. At five lets, Binding’s digit median was 2.35 ms in the control and 2.20 ms with six engines. At 200 lets the order reverses, 3.55 versus 4.00 ms. In both six-engine sessions, Binding first led on the 200-let digit at modeled edit 2. The corresponding type lead moved from edit 3 to edit 5. The experiment supports the larger repair savings more strongly than the precise crossing.

### Should the graph wait for the first edit?

A separate 50-let helper includes an annotated function. We supply the edit location in advance and try two positions. **Eager** constructs the binding graph and result index at startup. **Deferred** waits until the first edit to this helper. We time two digit insertions followed by four type actions, including undo and redo. Each column is a median over ten balanced trials in milliseconds.

| Position | Policy | Start | First digit | Second digit | Start and six edits |
| --- | --- | --- | --- | --- | --- |
| 11 | Eager | 90.60 | 2.40 | 2.20 | 111.20 |
| 11 | Deferred | 86.95 | 7.85 | 2.30 | 117.35 |
| 41 | Eager | 92.35 | 2.50 | 2.50 | 114.15 |
| 41 | Deferred | 90.25 | 8.15 | 2.50 | 117.80 |

Deferring construction reduces startup in both trials. At both tested positions the first edit more than consumes the startup saving. This [position test](pilot/ablate97/adaptive.py) supplies the location and cannot tell us how to predict it.

### What still grows with depth?

The [200-let count run](pilot/recorded97/chain1480-97-deep-1-fine/rows.jsonl) separates right-hand-side checks from finishing the enclosing expressions. Each number below counts work across both passes.

| Edit | Context checks | Binding checks | Binding enclosing visits |
| --- | --- | --- | --- |
| Digit | 2 | 2 | 0 |
| Type change | 200 | 4 | 400 |

All three inner policies check one binding per pass on the digit. Binding saves additional time by using the result index. It still follows the input prefix, copies 622 arrays along shared paths and updates 104 map entries. On the type edit the reader’s output stabilizes, so later copies can reuse their checks. The enclosing checker still finishes the body and reconnects 196 cached results to changed scopes. Both paths retain the outer item scan. **Neither qualifies as a repair free of linear walks.**

The stronger audit caught an early bug. The elaborated program showed `12`, but the expression map still showed `1`. The index now retains every reference to the shared literal. In the corrected 200-let run, all 404 audited expression entries agreed with Fresh on source, elaboration, context and type after each action. The audit excludes the artificial outer root. This result leaves the [original stale contexts](#what-the-checks-caught) unresolved.

We also tried growing just the edited helper to 6,400 inner lets. The editor [timed out after 300 seconds](pilot/stress.txt) waiting for the first refresh. No replay started. This is a separate workload from the [flat stress test](#stress-test), and neither timeout measures repair speed.

The [pilot implementation](pilot/fine97/fine.js) assumes a known midpoint, a first digit insertion and unique local names. The [reproduction notes](pilot/refresh97/README.md) cover the workload, controls and raw calls.

### What does the editor ask for?

A cursor query can ask for the changed literal and one name in scope. A consumer that requests every local expression and the elaborated helper needs much more. We isolated those requests after the editor capture timed out. **These times cover one generated helper, outside the editor clock.** They cannot replace an editor crossover.

A direct handle identifies the midpoint literal. Each integer substitution preserves its type. A single demand checks the binding in both scopes and returns a new view. Reading one expression copies two arrays in the adapter. Requesting the map and elaboration at 6,400 lets copies 19,222. The two retained snapshots, with literals `12` and `123`, passed comparison against fresh item checks, including 12,804 expression entries at the largest size.

![One integer substitution followed by different requests. The upper plot shows local result costs in milliseconds. The lower plot shows the effect of caching scope searches in microseconds.](binding-demand.svg)

At 6,400 lets the point request took 0.4045 ms. Reading the outermost local let took 2.53 ms. Asking for the map and elaboration took 7.975 ms. The first three time columns show medians of eight batch means after a warmup. The [driver and batch sizes](pilot/refresh97/README.md) keep this single-setup study separate from the two cache sessions.

| Lets | Point ms | Outer let ms | Map and elaboration ms | Scope search µs | Cached search µs |
| --- | --- | --- | --- | --- | --- |
| 50 | 0.0460 | 0.0500 | 0.0750 | 38.00 / 44.00 | 19.25 / 22.00 |
| 200 | 0.0445 | 0.0700 | 0.1600 | 40.00 / 52.50 | 18.00 / 21.25 |
| 800 | 0.0650 | 0.2800 | 0.8000 | 66.50 / 75.00 | 24.75 / 19.50 |
| 1,600 | 0.0910 | 0.4400 | 1.4500 | 100.50 / 104.00 | 29.50 / 19.75 |
| 6,400 | 0.4045 | 2.5300 | 7.9750 | 380.25 / 472.75 | 16.25 / 19.25 |

### Why did the point query grow?

The result view copied the same two arrays at every size. In a separate instrumented run at 6,400 lets, the two binding checks occupied 364.75 µs out of 385.50 µs. Reading the point result took 1.75 µs. The [CPU samples](pilot/recorded97/chain1285-cpu-6400-a/cpu-False.json) led to a scope search inside Hazel’s checker, `Ctx.newest_tvar_or_var`. A fast result lookup still leaves that search to do.

We tried a [cache](pilot/profile97/cache.py) keyed by the immutable scope object and requested name. It remembers misses as well as hits. Fresh validation bypasses it. Each pair in the last two columns gives two sessions in the same order, with internal timers off. The plot shows the midpoint of each pair. We ran the uncached version first in one session and the cached version first in the other. Each session contributes eight batches of 200 edits after warmup.

At 6,400 lets the search cache reduced the median point cost from 380.25 to 16.25 µs in one session and from 472.75 to 19.25 µs in the other. Initial item setup also varied, from 3.73 and 4.26 seconds without the cache to 1.70 and 1.67 seconds with it. Two starts per mode give little precision. This code patches the experimental browser bundle. Repeated edits reuse one location and unchanged scopes. A rename, a type change or a new scope may require fresh work.

## Discussion

### What did the graph actually simplify?

The graph changes what a language implementer must remember. Ordinary DefStatics compares the names an item might use with the names whose exports changed. Adapton records each lookup as it happens. A new expression form inherits that tracking when it uses the instrumented lookup. If the feature consults another environment, its author must arrange to track those reads too. The [missing-edge experiment](#deliberately-remove-one-dependency) shows what happens when a read escapes tracking.

We kept the split into items, scratch analysis, export equality, scope construction, summary reuse, map overlays and the public result. Our prototype removed the ordinary dirty-name decision for these value lookups. It added a name-indexed set of signals, graph allocation, input comparison and the scheduling tree. It still scans every incoming item and emits a complete list after one demand. Under [Report 22’s reuse test](https://github.com/Adapton/adapton-reports/blob/main/reports/022/study/README.md) this is a component experiment. A low crossover by itself cannot qualify the client as polished.

### From Hazel to Adapton consensus v10

The [inner-binding experiment](#inside-one-helper) inspired the type-checking benchmark for [Adapton consensus v10](https://github.com/Adapton/adapton-consensus/pull/60). Where can repair stop after an edit changes which definition a name refers to?

Consider two successive definitions of `x`, both integers, followed by `z = x + x`. Rename the second `x` to `y`. Both uses in `z` now refer to the first definition. The type and error count stay the same, but an editor that jumps to the second definition gives the wrong answer. The [toy checker](https://github.com/Adapton/adapton-consensus/tree/9c6610bb0e1de876ef4d776e1021910b018c7808/experiments/binding-views) makes the binding identity observable. A later definition of `x` can restore the same visible binding downstream while the answer at `z` still changes.

The benchmark gives the editor a direct handle to the edited definition and one root to ask for the program’s error count, the final binding of `x` and a watched result. [OCaml #90](https://github.com/Adapton/adapton-ml/pull/90), [Rust #29](https://github.com/Adapton/adapton-rs/pull/29) and [Lean 4 #18](https://github.com/Adapton/adapton-lean/pull/18) check the answers and the graph histories that produced them. The separate [OCaml and Rust timing study](https://github.com/Adapton/adapton-consensus/blob/b9ef46865fb046cac368aec48fb1efb7d947e764/experiments/binding-views/results.md) measures repair after a type change whose effects stop at a nearby shadow. Its crossover points apply to that smaller demand. Hazel still has to discover the edit and deliver a complete editor result.

### How much special code remains?

The pinned [ordinary chain repair](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re#L2212-L2416) occupies 205 physical lines including comments and blanks. The experimental [chain implementation](https://github.com/hazelgrove/hazel/blob/1522a83e073fa9c38620bd54b763d331d17617f5/.browser17/report037/shared37/chain.js) occupies 77, plus [five patch lines](https://github.com/hazelgrove/hazel/blob/1522a83e073fa9c38620bd54b763d331d17617f5/.browser17/report037/shared37/patch) that also include instrumentation. These source boundaries differ in scope. The ordinary version supports structural edits, type names, probes and module cases. The JavaScript prototype depends on a graph runtime and assumes stable positions, settings and probes. The rest of DefStatics remains in both builds.

A fair simplicity test would give both policies the same feature and acceptance tests. Count production changes for dependency discovery, invalidation, identity, summary composition and consumer access separately. Keep the common checker, reusable library and test harness in their own columns.

### Where generality might pay

DefStatics’s [parity gate](https://github.com/hazelgrove/hazel/commit/04c55b2db8) makes the maintenance problem concrete. A [lowercase module alias](https://github.com/hazelgrove/hazel/commit/14b2a908b3) can carry type dependencies through a value name. A [constructor and a type](https://github.com/hazelgrove/hazel/commit/394a5912a0) can share a spelling without shadowing each other. A [signature change](https://github.com/hazelgrove/hazel/commit/3283b2e4744f4de33704e106e11c618c29d05366) can affect a module whose body did not change. These are documented fixes. Their history cannot tell us how many defects remain or whether the graph would have prevented them.

Start with the signature case. Its fix touched DefStatics by 50 additions and two deletions, with 26 test lines. Replay the original example against an implementation that records signature reads. Count the code needed to support the feature and require agreement on both errors and elaboration. The current graph tracks value lookups only, so its cost for this extension is unknown. A missing summary pass, such as [unused bindings inside a module](https://github.com/hazelgrove/hazel/commit/f005a065e9), needs a correct decomposition in either design.

The same question arises across stages. A digit may preserve the type but change a value displayed by a livelit. An evaluator needs the changed expression. A type-only consumer may reuse its answer. Sharing a graph could let each consumer observe the part it needs. That proposal needs a separate evaluation experiment with an oracle for values, probes and displayed results.

### What grows when the edit stays small?

Changing one digit checks **one body and one summary** at both sizes. Four times as many bindings still costs about four times as much to repair. In the [audit records](shared-items.json.gz), the graph receives one changed input but visits the entire input and builds a full output list.

| Sparse edit | Graph input visits / output items | Bodies / summaries in either arm | DefStatics repair (ms) | Adapton repair (ms) |
| --- | --- | --- | --- | --- |
| [400 digit](cost-item-400-digit.svg) | 401 / 401 | 1 / 1 | 1.35 | 0.80 |
| [1,600 digit](cost-item-1600-digit.svg) | 1,601 / 1,601 | 1 / 1 | 5.95 | 3.70 |
| [400 type](cost-item-400-type.svg) | 401 / 401 | 3 / 399 | 4.15 | 3.55 |
| [1,600 type](cost-item-1600-type.svg) | 1,601 / 1,601 | 3 / 1,599 | 17.45 | 13.10 |

Digit repair grows 4.41× and 4.63× respectively. Type repair grows 4.20× and 3.69×. Two sizes suggest a linear component. They cannot tell us how much time goes into traversal, summaries or map overlays. The digit edit isolates a cost that persists even when summary work stays constant.

Fresh startup grows **7.97×** from [22.45 ms](cost-item-400-digit.svg) to [178.95 ms](cost-item-1600-digit.svg) over the same 4× increase in bindings. This faster-than-proportional increase can make a crossover against Fresh look better even when incremental repair grows. The source of the increase remains open.

### What explains the cost differences?

On the [flat sparse trace](cost-item-1600-type.svg), Adapton spends more at startup to allocate symbols, cells and memoized computations. During repair it skips the ordinary dirty-name selection logic. The [body and summary counts](#which-items-ran) match, so fewer analyzed items cannot explain the measured advantage. The experiment changes several bookkeeping operations together. It does not isolate the cost of any one of them.

The [nested trace](cost-item-1600-bodies.svg) has fewer item boundaries at which a different selection strategy can help. It also has a different use pattern. Varying the number of top-level items while holding the dependency positions fixed would test this explanation. The [inner pilot](#inside-one-helper) instead fixes the number of items and moves the edit inside a helper. There, the extra work at startup buys reuse of individual binding checks. The difference between [digit and type repair](#what-still-grows-with-depth) also exposes a tradeoff. An index can deliver a quick answer for a known edit, but making an index for every possible edit could consume that saving in time and space.

### What should change next?

The [index comparison](#where-the-extra-startup-pays-back) and [first-edit test](#should-the-graph-wait-for-the-first-edit) suggest choosing what to index by how often the editor asks for it. Next, move the cursor between helpers, rename a shadowing binder and ask for completions in retained snapshots. Charge the first miss, retained memory and any eventual full export to the policy that incurred them.

For the original study, count the ordinary chain walk, graph input scan, output list construction, overlay operations and summary visits separately on both sparse edits at 400 and 1,600. Use a separate instrumentation run so the extra counters stay outside the timing comparison.

Then compare the chain with a balanced summary tree. Count the path to the root separately from materializing any list an editor consumer requests. A logarithmic summary path would still leave the input scan, context updates and output costs to address.

In parallel, give editor consumers a way to resolve a context for the current program version and position. Check completions on an unchanged expression after a rename, including undo and queries against the retained old version. The [canopy analogy](#artwork) suggests measuring how much independent reuse each extra fork buys. Vary summary branching separately from name-index branching and count bytes copied at each join. Then separate the summary and map questions. Try a balanced tree of ordered output fragments, charge any materialization a consumer requests, and retain the ordinary overlay path as a control. A tree whose join copies an entire list can still cost linear time.

Keep the [Hazel experiment](https://github.com/hazelgrove/hazel/pull/3633) opt-in. A smaller integration change could first expose the shared item checker and parity fixtures on the modular-editors branch. That would let reviewers assess the dependency mechanism separately from changes to the editor’s data structures.

## Conclusion

Finding the right readers solves only the forward half of the opening example. Even [a digit](#what-grows-when-the-edit-stays-small) still incurs a pass over the list. A [sparse type edit](cost-item-1600-type.svg) and a [final-expression edit](cost-item-1600-end.svg) both send summary work back through nearly the whole chain. That chain is the next structure to change and measure.

The graph found the same readers as the hand-written rule. On [flat chains](#what-reuse-costs), cheaper repairs often paid for building the graph. With [nested bodies](#nested-bodies), that advantage nearly vanished. Inside a helper, [tracking reads](#where-the-extra-startup-pays-back) helped on type changes, while indexing the literal helped on digit edits. A consumer that can use a [point answer](#what-does-the-editor-ask-for) can leave most of the result shared. To test whether the graph also simplifies the next feature, start with the [scope discrepancy](#what-the-checks-caught). Can the editor show the right bindings at an unchanged expression without adding another special repair rule?

## Reproduction

[Study kit](shared-037.tar.gz) · [Inner-binding and cache replay](pilot/refresh97/README.md) · [Commands and environment](SHARED.md) · [Raw measured calls](shared-items.json.gz) · [Validation script](item_models.py) · [Implementation](https://github.com/hazelgrove/hazel/tree/1522a83e073fa9c38620bd54b763d331d17617f5/.browser17/report037/replay37) · [Discussion thread](https://github.com/Adapton/adapton-reports/issues/88)

## Appendix · What runs in the item loop?

| Operation | Call in the [pinned bundle overlay](https://github.com/hazelgrove/hazel/blob/1522a83e073fa9c38620bd54b763d331d17617f5/.browser17/report037/shared37/chain.js) | When it runs |
| --- | --- | --- |
| Construct symbols | `aRa`, `awU` | During setup or the first lookup of a spelling |
| Allocate an input | `bRd` | For each source item and each observed name |
| Change an input | `bRe` | On a changed source node or export |
| Observe a cell | `a$f` | When a body reads its source or looks up a value name |
| Create a memoized computation | `bRf` | Once per item and binary join |
| Demand a computation | `aw0` | Once at the root, recursively at joins during evaluation |
| Analyze one item | `c_B` | The shared DefStatics plain-item checker |
| Assemble the answer | `bZ7` | The shared summary and overlay pass |

The short names come from the compiled build. The scheduling tree returns unit. Its leaves update item slots. A clean join can validate a dirty child without executing the join body again. The site lists in the raw file count actual checker and summary executions.

### Slowest measured repairs

Milliseconds per call. These maxima include all six orders and the actions in the selected class. They describe this sample only.

| Lets | Edit | Fresh | DefStatics | Adapton |
| --- | --- | --- | --- | --- |
| 1,600 | [Digit](cost-item-1600-digit.svg) | 184.00 | 10.60 | 6.60 |
| 1,600 | [Type change](cost-item-1600-type.svg) | 191.80 | 92.90 | 18.20 |
| 1,600 | [50 readers](cost-item-1600-fan.svg) | 185.90 | 34.50 | 24.90 |
| 1,600 | [Nested bodies](cost-item-1600-bodies.svg) | 168.20 | 5.90 | 6.40 |
| 1,600 | [Final expression](cost-item-1600-end.svg) | 231.60 | 18.40 | 15.90 |
| 1,600 | [Shadowing](cost-item-1600-rename.svg) | 232.50 | 23.80 | 16.80 |
| 1,600 | [Missing name](cost-item-1600-missing.svg) | 329.80 | 11.50 | 8.40 |
| 400 | [Digit](cost-item-400-digit.svg) | 24.20 | 1.60 | 2.00 |
| 400 | [Type change](cost-item-400-type.svg) | 30.60 | 6.90 | 8.10 |
| 400 | [50 readers](cost-item-400-fan.svg) | 70.10 | 17.20 | 13.60 |
| 400 | [Nested bodies](cost-item-400-bodies.svg) | 48.60 | 1.30 | 3.10 |
| 400 | [Final expression](cost-item-400-end.svg) | 24.60 | 5.50 | 5.30 |
| 400 | [Shadowing](cost-item-400-rename.svg) | 25.90 | 15.80 | 5.10 |
| 400 | [Missing name](cost-item-400-missing.svg) | 25.40 | 5.60 | 4.80 |
| 6,400 | [Nested bodies](cost-item-6400-bodies.svg) | 718.10 | 89.60 | 21.30 |

## Artwork

### A hazel tree at four scales

Matthew noticed a resemblance between a loop’s dependency graph and the structure of a leaf. A branch spends wood to put leaves in the light. Another fork is worthwhile if it reaches a patch of sky that the other leaves miss. In the checker, we can ask a similar question. How much work can we reuse independently for the cost of one more branch?

The four AI-generated prints below follow that idea from the crown to the roots. The third is based on a view from this report’s original interactive graph. Select a print to see it at full resolution.

[![A ladybird on a sunlit hazel leaf beneath a canopy of branching twigs and a golden sun.](art-canopy.webp)](art-canopy.webp)

**I · A place in the sun**<br>
Follow the dark bough at the lower left. By the time it reaches the sun, a single heavy line has become a lace of twigs.

[![A mosaic of green leaf cells with blue centers, a gold vein and one red path to a cell.](art-leaf.webp)](art-leaf.webp)

**II · One cell changes**<br>
The same fork appears again, this time inside the leaf. The blue dots and green compartments borrow their colors from the loop in [Report 26](../026/). Imagine the moving edge of an edit in red.

[![Two floating slices of turquoise tissue with an intricate branching lattice above each row of cells. A golden filament lights up the lower band.](art-sections.webp)](art-sections.webp)

**III · A loop under the microscope**<br>
The two bands came from a [recorded 3D view](graphs.html#nametrie-0-0) of Hazel’s demanded computation graph. Seen edge-on, the repeated steps resemble a thin sheet of tissue. The demand trees above them look like a second canopy. Find the gold line in the lower band, then compare it with the path to the distant reader in the replay.

### Inside the demanded computation graph

This **archival replay** follows an earlier 400-definition experiment. The points and edges come from that run. The timing plots above use the new DefStatics implementation. Choose **Trie**, drag to turn the graph, and step through the edit with the arrow keys.

[Open the original 3D replay](graphs.html#nametrie-0-0)

<!-- REPLAY37 -->

[![Moonlit roots fork through dark soil beside a sleeping mouse. A single red thread runs from a drop of water to the trunk.](art-roots.webp)](art-roots.webp)

**IV · Let the mouse sleep**<br>
One drop reaches the trunk. How much of the tree has to wake up?
