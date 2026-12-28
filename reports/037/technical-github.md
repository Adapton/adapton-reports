# Report 037 · Reference measurements and implementation notes

[Return to Incremental Type-Checking in Hazel](index.html) · These are the earlier instrumented controls. See the [current study](index.html) for the stripped timers, WebAssembly, scoped lookups and graph pieces.

[Edit examples](#introduction) · [Setup](#techniques-and-experimental-setup) · [Checker comparison](#results) · [Evaluator costs](#why-did-adapton-look-slower) · [Repair by class](#which-edits-favor-adapton) · [Discussion](#discussion) · [Draft PR](#a-draft-pr-for-hazel) · [Reproduce](#reproduction-and-implementation-notes) · [Loop API](#which-calls-repeat)

## Abstract

A Hazel programmer changes one character. How much of the type checker’s previous answer can the editor keep? We compare ordinary DefStatics, which remembers an answer for each definition, with two ways to run Adapton, which records dependencies as the checker works. We vary what the edit changes, how far away its readers are, and how much work the editor does before asking for a new answer.

On the [two-input program](cost-controlmatched-mixed.svg), both Adapton schedules return a new static answer faster after an edit. Ordinary DefStatics costs less [at startup](cost-controlmatched-mixed.svg) and through all seven measured edits. When we include the surrounding editor, [preparing the evaluator request](#why-did-adapton-look-slower) reverses the repair ranking on [digit edits](cost-facetwo-digits.svg). We trace that reversal on one program and compare [whole-cell costs](#how-does-ordinary-defstatics-do) across eight.

A checker can also be fast because it leaves something out. We [check the warnings as well as the types](#which-answers-agree) and identify the runs that cannot support a speed claim.

## Introduction

Consider a chain of definitions. The student changes `1` to `12`. The values of all the sums below it may change. Their types can stay the same. Now the student writes `1234.5`. A copy becomes a float. An integer addition that reads the copy needs a new diagnostic. The next addition can still expect an integer.

**Follow the type, then follow the name.** In the examples below an arrow points from a definition to the expression that reads it. Changing the spelling of a binder can redirect that arrow without changing either definition’s type.

<!-- EDIT-TOUR -->

| Edit | Small example | What should change? |
| --- | --- | --- |
| Same type | `a0 = 1` → `a0 = 12` | The edited literal. Its readers still see an integer. [Digit, X = 1](cost-facenear-digits.svg) |
| Different type | `a0 = 1234` → `a0 = 1234.5` | The copy `b0 = a0` and the error at `a1 + b0`. [Nearby sum, X = 1](cost-facenear-type.svg) |
| Extra use | `b5 = a5 + a0` | A second reader can report an error. The displaced `b4` is unused. [Second use, X = 1](cost-facelater-type.svg) |
| Distant use | `a199 = b0 + 1` | A single read crosses hundreds of unrelated definitions. [One input, X = 1](cost-faceone-type.svg) |
| Two inputs | `a199 = b0 + b198` | Keep the right operand’s binding while refreshing the left. [Two inputs, X = 1](cost-facetwo-type.svg) |
| Shadowing | `a199 = b0 + a0` | The copy reads the first `a0`. The sum’s right operand reads the second. [Shadowing, X = 1](cost-faceshadow-type.svg) |
| Rename | `let a0 = 1` → `let a = 1` | The name `a` in `a + 1` switches from a float to an integer. [Reader 199](cost-facerename99-rename.svg) · [Reader 399](cost-facerename199-rename.svg) |
| Last expression | `b199 + 5` → `b199 + 52` | The result changes after the final definition. [Result, X = 1](cost-faceend-end.svg) |

There are two questions to keep separate. If the editor is already open, **which method repairs the next edit fastest?** If a student opens an exercise, types a few characters and moves on, **which method spends the least time from the first answer through the last?** A fast repair can take many edits to pay for its initial work.

## Techniques and experimental setup

### Which clock answers which question?

**To compare the checkers**, start with the same prepared term. **To compare what Hazel does today**, include how the editor consumes the answer. We use the same seven edits on the two-input program to connect the measurements.

![The earlier hidden timer and today's two visible timers](timers.svg)

1. **Static answer.** Start after Hazel has prepared completion information and stitched the term. Call ordinary DefStatics, Fresh or a shared Adapton schedule. Stop when the answer and probe IDs are available. Include the checker entry, dependency maintenance, diagnostic collection and elaboration. This is the [direct comparison](cost-controlmatched-mixed.svg). A graph propagation alone would leave out work needed to produce the answer.
2. **Visible cell.** Time the surrounding [cell update](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/web/app/editors/cell/CellEditor.re#L235-L265), including preparation, the static answer, syntax updates and synchronous work to request evaluation. The [eight-program comparison](#how-does-ordinary-defstatics-do) uses Hazel’s normal request policy. The [whole-program control](#what-if-both-send-the-whole-program) deliberately changes it.
3. **Earlier hidden checks.** The hidden timer measures two checks inside a binding. It starts from a prepared term and stops inside the enclosing checker. The hidden adapter and the visible checker have different callers and return different results. Even identical source edits do not make these timers interchangeable.

![How Hazel chooses the evaluator request](requests.svg)

[EvalSplit](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/web/util/EvalSplit.re#L797-L810) looks for a cached DefStatics analysis whose merged type information and elaboration are the same objects as the returned answer. A matching analysis lets Hazel reuse encoded pieces. If the match fails, Hazel [falls back to a whole program](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/web/util/EvalSplit.re#L879-L889). Equal types alone do not satisfy this identity check.

[Startup experiments](#why-does-the-graph-cost-more-to-start) use the matched answer clock and vary the loop partition or the construction of graph names. They add 42 sessions in six batches. Each batch runs its settings in forward and reverse order plus one separate validation per setting. We reuse the reference Fresh and DefStatics results. The tag experiment includes new interleaved controls for both schedules.

The phase study adds two replays. First we trace the usual request path for Standing shared, ordinary DefStatics and Prefix shared. Then we force the existing whole-program fallback for the visible cell, running Fresh, ordinary DefStatics, Prefix shared and Standing shared. This second replay records the direct answer timer **before** the request, as well as the surrounding cell timer. We reverse each order and validate each method separately against Fresh. These 21 sessions use one 400-definition input. The other seven inputs have whole-cell measurements only. Timing calls can perturb small differences.

### What is the same in each run?

We open a fresh Chromium editor on a generated program with 400 definitions. Each method gets the same text, cursor movement and edits. In the eight-program study we time the **whole visible cell** from entry to return, including preparation of the editor’s completion data, checking, diagnostic collection and the elaborated program. Elaboration adds the information needed to interpret the code. The timer excludes the hidden cell, typing delay and paint.

The visible experiment keeps hidden checking fixed. Each method must produce a result for the visible program on its own. This differs from checking the same definitions inside `let answer = (student program) in …`.

### What does each line do?

| Line | Work it keeps |
| --- | --- |
| **Fresh** | Run the ordinary visible checker with its item history cleared before each call. This gives the cost of starting over. |
| **DefStatics** | Keep each definition’s previous analysis. Walk the items and reanalyze those whose inputs changed. This is the ordinary checker on the Modular Editors branch. |
| **Prefix** | Record the graph of reads and writes. Repair the graph when the editor requests the answer. |
| **Standing** | Keep the demand active across edits. Process affected steps in dependency order. |
| **Prefix shared** and **Standing shared** | Keep the graph schedule but take the same prepared term and completion snapshot as DefStatics. Return the answer through the same visible-cell wrapper. |

A variable lookup on the fixed-name inputs reads a cell for the visible binding. Each definition has its own loop chunk (K0). The name index uses nine hash bits (D9), one per branch (w1). Renames can change which binder a use denotes, so the visible graph versions walk the bindings on those inputs. They do not use the fixed-name shortcut.

### What do we change?

For each of five first-literal cases we append 2, 3 and 4, paste `.5`, undo, redo and undo. The three digit edits preserve the type. The last four actions switch it. For the last expression we append 2 and 3, undo, redo and append 4. For each of two rename distances we erase the zero in `a0`, undo, redo, append `x`, undo and redo. That makes **eight cases and 52 edits** in one pass through the inputs.

We run Fresh, DefStatics, Prefix and Standing, then reverse that order. We run the two shared variants as a separate pair in both orders, using the original baselines. We collected the shared cases in batches and reran one interrupted nearby validation in a fresh browser. Read small differences between campaigns cautiously. Each method also gets a separate validation session per case. That makes 96 timing sessions and 48 validation sessions. The [reproduction guide](REPRODUCE.md) describes the pinned Hazel build, drivers and machine checks.

### How to read a crossover

At **X = 0**, each line begins at the cost of a real first answer, **B**, the median over the two timing orders. The slope **A** is the median repair cost across the selected edits and both orders. At edit X the line predicts **Y = B + A × X** cumulative milliseconds. The digit and type tabs ask what happens if the student keeps making just that kind of edit. The mixed tab uses all seven. Every line shows its own B and A.

**Beat Fresh** is the first whole edit with a strictly lower modeled cost that stays lower. A tie waits for the next edit. If the repair is as expensive as Fresh and starts higher, there is no crossover. Use the slider to compare the lines at one edit. “Link to this edit” saves that tab and coordinate.

The tables under the plots sum the actions in the order they actually occurred, including every refresh. A pair means forward / reverse order. **Held vs Fresh** is the first measured lead that lasts through the final action. **Model vs DefStatics** compares the two straight lines. A “never” in that column is a statement about those slopes and initial costs. It does not extrapolate to other programs.

**Try it on the two-input example.** Here are the first four lines before we add the shared variants. Move from [X = 0](cost-primer-two.svg) to [X = 1](cost-primer-two.svg) to see the cost of one typical repair, then to [X = 7](cost-primer-two.svg) to compare the modeled totals. The [full results](#visible-two-inputs) show the actual seven-edit totals and both shared lines.

![Reading a crossover on the two-input program](cost-primer-two.svg)

## Results

### Which checker returns the static answer sooner?

**Ordinary DefStatics starts faster. Both shared Adapton schedules repair faster on this program.** We change the first literal in a chain of 400 definitions. Its copy feeds a two-input sum at definition 399. The timer runs from the same prepared term to the returned static answer, before Hazel asks the evaluator for a result.

| Checker | [Initial](cost-controlmatched-mixed.svg) | [Digit](cost-controlmatched-digits.svg) | [Type change](cost-controlmatched-type.svg) | [Mixed repair](cost-controlmatched-mixed.svg) | Actual total through seven edits, by order |
| --- | ---: | ---: | ---: | ---: | ---: |
| DefStatics | 29.55 | 2.10 | 4.80 | 4.15 | 53.5 / 56.3 |
| Prefix shared | 66.80 | 1.50 | 1.75 | 1.65 | 79.6 / 78.1 |
| Standing shared | 57.05 | 1.45 | 1.85 | 1.75 | 69.8 / 69.1 |

All costs are in ms. Each repair column gives a median. Each graph schedule was faster than ordinary DefStatics on **all eight individual type changes** across both orders, including both first pastes. The smaller digit advantage merits more repetitions. The plots include Fresh as a reference.

![Direct answer for digits](cost-controlmatched-digits.svg)

![Direct answer for type changes](cost-controlmatched-type.svg)

![Direct answer for the mixed sequence](cost-controlmatched-mixed.svg)

**When would the initial investment pay off against DefStatics?** On the mixed model, Standing first leads at [edit 12](cost-controlmatched-mixed.svg) with 78.05 versus 79.35 ms. Prefix first leads at [edit 15](cost-controlmatched-mixed.svg) with 91.55 versus 91.80 ms. We measured seven edits per order. These are projections, and the small slope difference between the two graph schedules is uncertain. The legend’s “Beat Fresh” column always uses Fresh as its reference.

### Why did Adapton look slower?

The [direct comparison](cost-controlmatched-mixed.svg) gave Standing shared a 1.75 ms median repair. The [visible cell](cost-facetwo-mixed.svg) gave Standing shared 9.70 ms. We traced the usual visible path again to locate the work. These are new samples. Every column is a median in ms. Compute each phase per action before taking its median. The column medians need not sum to the total.

| Normal request policy | Term preparation | Checker call | Result update | Of which encoding | Cell |
| --- | ---: | ---: | ---: | ---: | ---: |
| DefStatics | 1.50 | 4.05 | 1.90 | 0.00 | 8.15 |
| Prefix shared | 1.50 | 1.60 | 7.10 | 6.40 | 9.95 |
| Standing shared | 1.50 | 1.55 | 7.25 | 6.65 | 9.90 |

The checker-call column times the inner entry point in the normal replay. The direct plot above includes the common wrapper around that call. Encoding includes [creating the bytes and their hash](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/web/util/EvalSplit.re#L158-L165). A zero can mean work below timer resolution. The result update includes encoding and excludes the worker’s later execution.

Each order produced four new requests per method, one per digit and one for the paste. **All eight DefStatics requests used pieces. All sixteen Adapton requests used the whole program.** Each graph request reported that the splitter found no analysis of these statics. The difference is large enough to reverse the ranking.

| Action on the two-input program | DefStatics cell | Standing shared cell | DefStatics encoding | Standing shared encoding |
| --- | ---: | ---: | ---: | ---: |
| Three digits | 4.75 | 10.85 | 0.00 | 6.70 |
| First paste of `.5` | 9.80 | 12.55 | 0.15 | 8.25 |
| Undo, redo, undo | 8.40 | 5.75 | 0.00 | 0.00 |

The [type-change slope](cost-facetwo-type.svg) pools one paste with three history actions. No new request was queued on those history actions. A lower pooled median does not predict a faster first paste. The [phase records](phase-cost.json.gz) and [analysis](phase_cost.py) separate the two.

### What if both send the whole program?

This control asks how much the evaluator interface matters. We make the visible cell take Hazel’s existing whole-program fallback whenever a request is needed. We leave the hidden cell alone. The plots time the entire visible cell in the same runs that supplied the direct checker plots.

![Whole requests for digits](cost-controlcell-digits.svg)

![Whole requests for type changes](cost-controlcell-type.svg)

![Whole requests for the mixed sequence](cost-controlcell-mixed.svg)

Compare [one digit under the normal policy](cost-facetwo-digits.svg) with [one digit under the control](cost-controlcell-digits.svg). Ordinary DefStatics goes from 4.80 to 11.35 ms per digit. Standing shared stays at 10.35 ms. The separate normal-path trace above measured a similar 4.75 and 10.85 ms. Forcing the fallback removes a real advantage of today’s DefStatics integration. This control helps explain the gap. It is neither an estimate of current editor performance nor a proposal to turn off piece reuse.



### Why does the graph cost more to start?

At [edit zero](cost-controlmatched-mixed.svg), the two-input program costs 29.55 ms for ordinary DefStatics, 57.05 for Standing shared and 66.80 for Prefix shared. Those times end before evaluator request preparation. The encoding difference cannot explain the startup premium.

We instrumented the same initial demand in two stages. First we timed the functions that check a definition and maintain its dependencies. Then we timed input creation, schedule construction and the first traversal around those functions. Each row below is one complete initialization in the second probe. All columns are disjoint and in ms. The phase timings include instrumentation overhead, so use the original plot when comparing engines.

| Schedule and order | Inputs and names | Build schedule | Definition steps | Other traversal | Remaining work | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix 1 | 8.8 | 20.2 | 25.2 | 2.7 | 7.8 | 64.7 |
| Prefix 2 | 8.5 | 19.2 | 25.6 | 2.7 | 7.7 | 63.7 |
| Standing 1 | 13.6 | 10.6 | 25.2 | 2.6 | 7.4 | 59.4 |
| Standing 2 | 11.7 | 13.2 | 27.0 | 1.7 | 8.3 | 61.9 |

The [loop implementation](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/loop.ml#L80-L102) allocates a destination for each step and a thunk for each chunk. Prefix also builds a tree over the chunks. Standing registers listeners. Input construction includes the Hazel adapter’s per-definition cells and names. The definition steps include lookup, checking and index maintenance. Remaining work includes finding the spine of definitions and finishing the answer. These measurements point to construction as a useful first target. The rows alone cannot assign a particular fraction of the gap to the library.

### Can we buy a cheaper first answer with larger chunks?

All lines below time the [same static answer](cost-controlmatched-mixed.svg). Keep the name index at D9 with one bit per hop. Compare three loop partitions. The shared line uses K0, one chunk per definition. K3 uses symbol levels to choose boundaries, with about eight definitions per chunk in expectation. The **edges** experiment uses four singletons at each end and 49 chunks of eight in the middle, 57 chunks altogether. It favors this particular trace. The edited literal, its copy and the reader at 399 all fall in singleton chunks. A middle edit could have very different costs.

**Prefix**

![Prefix partitions and digits](cost-initprefix-digits.svg)

![Prefix partitions and type changes](cost-initprefix-type.svg)

![Prefix partitions and mixed edits](cost-initprefix-mixed.svg)

**Standing**

![Standing partitions and digits](cost-initstanding-digits.svg)

![Standing partitions and type changes](cost-initstanding-type.svg)

![Standing partitions and mixed edits](cost-initstanding-mixed.svg)

| Partition | Initial | Mixed repair | Measured total through seven edits |
| --- | ---: | ---: | ---: |
| Prefix K0 | 66.80 | 1.65 | 79.6 / 78.1 |
| Prefix K3 | 53.60 | 25.10 | 232.3 / 239.0 |
| Prefix edges | 52.25 | 1.65 | 66.0 / 63.0 |
| Standing K0 | 57.05 | 1.75 | 69.8 / 69.1 |
| Standing K3 | 51.75 | 24.30 | 227.8 / 158.0 |
| Standing edges | 54.25 | 1.60 | 63.7 / 69.4 |

Larger chunks alone can be expensive during repair. Under K3 an invalidation can run an entire group and disturb its successors. Both edge schedules project a first lead over ordinary DefStatics at edit 10. [Prefix](cost-initprefix-mixed.svg) reaches 68.75 ms and [Standing](cost-initstanding-mixed.svg) reaches 70.25 ms against 71.05 ms. DefStatics still wins both measured seven-edit sessions. A general policy would need to find useful boundaries without knowing which definition the student will edit next.

### How much time goes into names?

Each step has a name. The loop derives additional names for its value, its scheduled computation and, for Prefix, its tree node. [Loop naming](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/loop.ml#L35-L38) uses the same three text labels repeatedly. In a separate K0 probe we time calls to [Symbol.make](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/symbol.ml#L100-L116) across the entire first static answer. These calls occur inside several of the phases above. Do not add their cost to those rows.

Prefix made 6,005 calls in each order, taking 29.3 and 31.5 ms in total. Standing made 4,805 calls, taking 25.2 and 24.6 ms. These figures include the cost of reading the clock around thousands of short calls. They identify a candidate for optimization. They do not estimate the time that a change would save.

We then removed the symbol timers and tested one small change in the compiled browser adapter. On the lines labeled **tags**, the loop shares the text symbols for `step`, `value` and `node` within one visible update. It still constructs each derived name and uses K0. We ran Prefix shared, Prefix tags, Standing shared and Standing tags, then reversed the order. The shared lines in this plot are fresh controls from that batch.

![Tag reuse for digits](cost-inittags-digits.svg)

![Tag reuse for type changes](cost-inittags-type.svg)

![Tag reuse for mixed edits](cost-inittags-mixed.svg)

At [edit zero](cost-inittags-mixed.svg), Standing falls from 59.60 to 55.60 ms. The paired initial runs are 58.0 versus 54.8 and 61.2 versus 56.4 ms. Prefix moves from 64.50 to 65.15 ms and the orders disagree on the direction. The [mixed slopes](cost-inittags-mixed.svg) stay between 1.60 and 1.80 ms. This small browser experiment gives a reason to test constant tag reuse in adapton-ml with more repetitions. It does not explain the whole gap or establish a general speedup.

[Startup measurements](startup-cost.json.gz) · [Summary and plots](startup_cost.py) · [Reproduction guide](REPRODUCE.md) · [Learning boundaries from edit history](#could-the-loop-learn-where-to-split) · [Loop API and name experiments](#which-calls-repeat)

### How does ordinary DefStatics do?

From here on we restore normal evaluator requests and compare the **whole visible cell**. These measurements include the downstream costs just illustrated. They cannot establish how the checker alone ranks on the other seven programs.

**Start with the two-input case.** The first answer costs [43.70 ms for ordinary DefStatics, 111.20 ms for Prefix and 98.15 ms for Standing](cost-facetwo-mixed.svg). After seven edits, the [measured totals](#visible-two-inputs) are 97.6 / 93.8 ms for DefStatics, 268.7 / 266.1 ms for Prefix and 266.9 / 263.1 ms for Standing. A lead over Fresh can still leave a method far behind the ordinary incremental checker.

The table gives the measured total in milliseconds, including setup. A dagger marks a warning discrepancy. That line remains in the plot but does not enter the ranking.

| Visible case | Fresh | DefStatics | Prefix | Standing | Prefix shared | Standing shared | Lowest total |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nearby sum | 294.2 / 286.9 | 84.9 / 80.4 | 316.8 / 301.9 | 304.3 / 259.8 | 162.3 / 151.9 | 157.5 / 143.3 | DefStatics / DefStatics |
| Second use | 302.7 / 295.9 | 84.8 / 90.1 | † | † | † | † | DefStatics / DefStatics |
| Distant sum | 281.7 / 286.9 | 93.4 / 97.2 | 289.6 / 260.2 | 270.1 / 260.4 | 147.7 / 152.6 | 135.0 / 130.1 | DefStatics / DefStatics |
| Two inputs | 288.2 / 280.2 | 97.6 / 93.8 | 268.7 / 266.1 | 266.9 / 263.1 | 140.8 / 141.6 | 135.1 / 131.5 | DefStatics / DefStatics |
| Shadowing | 284.6 / 296.7 | 91.0 / 100.2 | 266.9 / 272.4 | 263.9 / 253.4 | 141.1 / 139.0 | 127.8 / 124.7 | DefStatics / DefStatics |
| Final expression | 237.6 / 239.2 | 94.1 / 92.7 | 347.4 / 348.5 | 350.3 / 337.7 | 171.3 / 163.6 | 153.9 / 152.6 | DefStatics / DefStatics |
| Rename at 199 | 250.8 / 271.2 | 102.1 / 102.9 | † | † | † | † | DefStatics / DefStatics |
| Rename at 399 | 264.5 / 249.8 | 115.0 / 104.1 | † | † | † | † | DefStatics / DefStatics |

### Which edits favor Adapton?

For the eight-program comparison we keep the full cell timer, drop startup and compare **repair only**. For each input and edit class, a method wins twice if its median is strictly lower than ordinary DefStatics in each order. The next column counts individual order medians. The last column pairs individual actions by input, position and order. Ties do not count as wins. A class-wide lead requires winning twice on every eligible input. A flagged input cannot support that conclusion.

**The shared schedules lead on the pooled type-change sequence with distant readers.** On the [distant sum](cost-faceone-type.svg), [two inputs](cost-facetwo-type.svg) and [shadowing](cost-faceshadow-type.svg), both shared schedules beat ordinary DefStatics on the median in both orders. Each won 18 of those 24 individual actions. Neither won both orders on the [nearby sum](cost-facenear-type.svg). Across all four eligible programs, Standing shared won 22 of 32 type changes and Prefix shared won 20. Neither original schedule won any. No graph variant won even one of the 24 [digit edits](cost-facetwo-digits.svg) or 10 [final-expression edits](cost-faceend-end.svg).

| Edit | Adapton | Cases flagged | Cases won twice | Medians won | Edits won |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Digit | Prefix | 1 | 0 / 4 | 0 / 8 | 0 / 24 |
| Digit | Standing | 1 | 0 / 4 | 0 / 8 | 0 / 24 |
| Digit | Prefix shared | 1 | 0 / 4 | 0 / 8 | 0 / 24 |
| Digit | Standing shared | 1 | 0 / 4 | 0 / 8 | 0 / 24 |
| Type change | Prefix | 1 | 0 / 4 | 0 / 8 | 0 / 32 |
| Type change | Standing | 1 | 0 / 4 | 0 / 8 | 0 / 32 |
| Type change | Prefix shared | 1 | 3 / 4 | 6 / 8 | 20 / 32 |
| Type change | Standing shared | 1 | 3 / 4 | 7 / 8 | 22 / 32 |
| Final expression | Prefix | 0 | 0 / 1 | 0 / 2 | 0 / 10 |
| Final expression | Standing | 0 | 0 / 1 | 0 / 2 | 0 / 10 |
| Final expression | Prefix shared | 0 | 0 / 1 | 0 / 2 | 0 / 10 |
| Final expression | Standing shared | 0 | 0 / 1 | 0 / 2 | 0 / 10 |
| Rename | Prefix | 2 | — | — | — |
| Rename | Standing | 2 | — | — | — |
| Rename | Prefix shared | 2 | — | — | — |
| Rename | Standing shared | 2 | — | — | — |

### Which answers agree?

**The same count can hide different answers.** At [the second use, X = 0](cost-facelater-mixed.svg), the graph records an unused warning on the binding for `b4`. Ordinary DefStatics and Fresh list that binding among the warning IDs, with an empty warning field on the item. [DefStatics computes unused bindings separately](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re#L2595-L2600). The same storage difference appears when [renaming at 199](cost-facerename99-rename.svg) and [at 399](cost-facerename199-rename.svg). The same three cases fail exact agreement for both shared variants. A separate probe matched locations, markers and elaboration in all 44 original graph answers on these three cases, including initial demands. It did not establish that downstream consumers display identical messages. The dagger flags a failure of exact stored-answer agreement. The nested adapter’s missing warning is a different failure. There the warning ID itself is absent.

[Visible-cell evidence](face.json.gz) · [Comparison and checks](face_cost.py) · [Warning checks](warning-detail.json.gz)

### Visible crossover plots

[Nearby](#visible-nearby-sum) · [Second use](#visible-second-use) · [Distant](#visible-distant-sum) · [Two inputs](#visible-two-inputs) · [Shadowing](#visible-shadowing) · [Final expression](#visible-final-expression) · [Rename at 199](#visible-rename-at-199) · [Rename at 399](#visible-rename-at-399)

### Visible nearby sum

Append three digits, then switch between integer and float four times. Ordinary DefStatics rechecks one definition for each digit and three for each type change. Fresh analyzes all 401 positions on every action, including the final expression.

Watch the redo at edit 6. It triggered two visible refreshes for Prefix in both orders and for Standing in the first. The first Prefix run spent 22.7 and 31.9 ms on those calls. Its median-cost line crosses Fresh, but the actual cumulative cost stayed higher through edit 7.

The [model at seven edits](cost-facenear-mixed.svg) puts Prefix at 282.90 ms and Fresh at 292.95 ms. The measured totals below reverse that order in both runs.

![Visible cell, Nearby sum, Same type.](cost-facenear-digits.svg)

![Visible cell, Nearby sum, Type changes.](cost-facenear-type.svg)

![Visible cell, Nearby sum, All seven edits.](cost-facenear-mixed.svg)

| Visible engine | Initial B | Median A | Held vs Fresh | Measured total | Model vs DefStatics |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh | 41.30 | 35.95 | — | 294.2 / 286.9 | never |
| DefStatics | 42.70 | 5.65 | 1 / 1 | 84.9 / 80.4 | — |
| Prefix | 109.30 | 24.80 | none / none | 316.8 / 301.9 | never |
| Standing | 101.90 | 23.85 | none / 5 | 304.3 / 259.8 | never |
| Prefix shared | 73.55 | 10.40 | 2 / 1 | 162.3 / 151.9 | never |
| Standing shared | 74.05 | 10.95 | 1 / 2 | 157.5 / 143.3 | never |

| Repair medians (ms) | Fresh | DefStatics | Prefix | Standing | Prefix shared | Standing shared |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Same type | 39.40 / 39.30 | 5.10 / 4.20 | 24.00 / 25.70 | 25.10 / 23.90 | 10.80 / 10.00 | 11.90 / 10.00 |
| Type changes | 34.05 / 30.80 | 6.70 / 6.35 | 25.90 / 24.30 | 25.35 / 20.65 | 9.75 / 10.10 | 12.25 / 6.20 |

### Visible second use

Let a later sum read the first number directly. A type change now makes ordinary DefStatics recheck four definitions. Removing the last use of `b4` also tests whether the checker keeps the unused-binding warning.

At [seven edits](cost-facelater-mixed.svg) ordinary DefStatics reaches 86.70 ms in the model. Its measured totals bracket that estimate at 84.8 and 90.1 ms. Check the warning before interpreting the graph lines here.

![Visible cell, Second use, Same type.](cost-facelater-digits.svg)

![Visible cell, Second use, Type changes.](cost-facelater-type.svg)

![Visible cell, Second use, All seven edits.](cost-facelater-mixed.svg)

**† Timing only.** The [warning detail](#which-answers-agree) differs from Fresh. We exclude these lines from rankings.

| Visible engine | Initial B | Median A | Held vs Fresh | Measured total | Model vs DefStatics |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh | 41.95 | 36.15 | — | 302.7 / 295.9 | never |
| DefStatics | 43.65 | 6.15 | 0 / 1 | 84.8 / 90.1 | — |
| Prefix† | 111.30 | 23.90 | 5 / 7 | 274.8 / 285.9 | never |
| Standing† | 103.55 | 23.60 | 5 / 5 | 262.8 / 278.1 | never |
| Prefix shared† | 77.85 | 10.05 | 2 / 2 | 143.0 / 140.7 | never |
| Standing shared† | 66.50 | 9.35 | 1 / 1 | 127.4 / 132.2 | never |

| Repair medians (ms) | Fresh | DefStatics | Prefix | Standing | Prefix shared | Standing shared |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Same type | 40.50 / 40.20 | 4.60 / 4.90 | 27.50 / 25.00† | 23.50 / 25.40† | 10.10 / 10.70† | 10.00 / 10.80† |
| Type changes | 36.15 / 32.20 | 7.35 / 7.00 | 21.35 / 23.85† | 20.70 / 23.40† | 6.40 / 8.35† | 7.35 / 7.30† |

### Visible distant sum

Move the reader to binding 399. DefStatics still rechecks three definitions on a type change. The number of rechecked definitions alone does not predict the time for the full cell.

Compare the [nearby](cost-facenear-mixed.svg) and [distant](cost-faceone-mixed.svg) slopes. Ordinary DefStatics goes from 5.65 to 8.60 ms per edit. Standing moves from 23.85 to 24.40 ms. Distance changes the gap without reversing the order.

For [type changes alone](cost-faceone-type.svg), both shared variants cost 5.40 ms per edit against 9.30 for ordinary DefStatics. Standing shared starts at 70.00 ms. Its first modeled lead over DefStatics comes at [edit 8](cost-faceone-type.svg), 113.20 versus 115.95 ms. We observed four type changes per order, so that lead is a projection.

![Visible cell, Distant sum, Same type.](cost-faceone-digits.svg)

![Visible cell, Distant sum, Type changes.](cost-faceone-type.svg)

![Visible cell, Distant sum, All seven edits.](cost-faceone-mixed.svg)

| Visible engine | Initial B | Median A | Held vs Fresh | Measured total | Model vs DefStatics |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh | 42.85 | 34.00 | — | 281.7 / 286.9 | never |
| DefStatics | 41.55 | 8.60 | 1 / 0 | 93.4 / 97.2 | — |
| Prefix | 113.60 | 24.55 | none / 4 | 289.6 / 260.2 | never |
| Standing | 106.05 | 24.40 | 6 / 4 | 270.1 / 260.4 | never |
| Prefix shared | 85.05 | 10.10 | 2 / 2 | 147.7 / 152.6 | never |
| Standing shared | 70.00 | 10.40 | 1 / 1 | 135.0 / 130.1 | never |

| Repair medians (ms) | Fresh | DefStatics | Prefix | Standing | Prefix shared | Standing shared |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Same type | 38.60 / 43.20 | 4.80 / 5.10 | 24.50 / 24.70 | 25.60 / 25.60 | 10.60 / 10.30 | 10.50 / 11.00 |
| Type changes | 28.45 / 27.35 | 8.85 / 10.30 | 23.25 / 18.85 | 19.35 / 19.15 | 5.40 / 7.60 | 5.45 / 5.40 |

### Visible two inputs

The sum at binding 399 reads the changed copy and a second input from the gap. Compare the lead over Fresh with the lead over ordinary DefStatics.

Switch between [one digit](cost-facetwo-digits.svg) and [one type change](cost-facetwo-type.svg). Prefix shared costs 10.40 ms per digit against 4.80 for ordinary DefStatics. For a type change it costs 5.70 against 9.00. Even [ten consecutive type changes](cost-facetwo-type.svg) would leave Prefix shared 2.05 ms behind. Its first modeled lead is at edit 11, beyond the four observed changes.

![Visible cell, Two inputs, Same type.](cost-facetwo-digits.svg)

![Visible cell, Two inputs, Type changes.](cost-facetwo-type.svg)

![Visible cell, Two inputs, All seven edits.](cost-facetwo-mixed.svg)

| Visible engine | Initial B | Median A | Held vs Fresh | Measured total | Model vs DefStatics |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh | 45.55 | 35.60 | — | 288.2 / 280.2 | never |
| DefStatics | 43.70 | 8.05 | 1 / 0 | 97.6 / 93.8 | — |
| Prefix | 111.20 | 23.85 | 5 / 6 | 268.7 / 266.1 | never |
| Standing | 98.15 | 23.95 | 5 / 4 | 266.9 / 263.1 | never |
| Prefix shared | 78.75 | 9.95 | 2 / 1 | 140.8 / 141.6 | never |
| Standing shared | 70.85 | 9.70 | 1 / 1 | 135.1 / 131.5 | never |

| Repair medians (ms) | Fresh | DefStatics | Prefix | Standing | Prefix shared | Standing shared |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Same type | 39.30 / 38.40 | 5.10 / 4.50 | 24.50 / 24.30 | 25.20 / 23.60 | 10.60 / 10.20 | 10.40 / 10.30 |
| Type changes | 30.60 / 28.20 | 9.00 / 9.35 | 19.95 / 18.55 | 21.15 / 23.80 | 5.70 / 6.65 | 6.70 / 6.30 |

### Visible shadowing

Two definitions share the name `a0`. Only the copy still reads the original binder. The graph follows the binding identity when refreshing a reader.

At [seven edits](cost-faceshadow-mixed.svg), the Standing model has passed Fresh (265.25 versus 291.85 ms). Ordinary DefStatics is already at 104.40 ms. Beating Fresh gives little guidance about replacing an existing incremental checker.

On [type changes alone at X = 7](cost-faceshadow-type.svg), Standing shared reaches 104.75 ms, just below ordinary DefStatics at 107.55 ms. This projected crossover comes three changes beyond the measured sequence.

![Visible cell, Shadowing, Same type.](cost-faceshadow-digits.svg)

![Visible cell, Shadowing, Type changes.](cost-faceshadow-type.svg)

![Visible cell, Shadowing, All seven edits.](cost-faceshadow-mixed.svg)

| Visible engine | Initial B | Median A | Held vs Fresh | Measured total | Model vs DefStatics |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh | 43.35 | 35.50 | — | 284.6 / 296.7 | never |
| DefStatics | 45.95 | 8.35 | 0 / 1 | 91.0 / 100.2 | — |
| Prefix | 107.75 | 24.70 | 5 / 6 | 266.9 / 272.4 | never |
| Standing | 96.55 | 24.10 | 5 / 4 | 263.9 / 253.4 | never |
| Prefix shared | 76.25 | 10.30 | 2 / 1 | 141.1 / 139.0 | never |
| Standing shared | 65.90 | 9.65 | 1 / 1 | 127.8 / 124.7 | never |

| Repair medians (ms) | Fresh | DefStatics | Prefix | Standing | Prefix shared | Standing shared |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Same type | 40.80 / 40.70 | 5.20 / 5.20 | 24.70 / 25.60 | 24.50 / 24.80 | 11.30 / 11.60 | 10.50 / 10.40 |
| Type changes | 29.15 / 33.20 | 8.60 / 9.10 | 20.35 / 20.20 | 19.90 / 19.25 | 6.60 / 5.60 | 5.40 / 5.70 |

### Visible final expression

Edit the literal after the last definition. None of the definitions needs a new inferred type.

The [five-edit model](cost-faceend-end.svg) puts ordinary DefStatics at 94.15 ms and Fresh at 229.60 ms. Both original graph lines start above Fresh and rise faster. They never cross it.

![Visible cell, Final expression, Final expression.](cost-faceend-end.svg)

| Visible engine | Initial B | Median A | Held vs Fresh | Measured total | Model vs DefStatics |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh | 45.60 | 36.80 | — | 237.6 / 239.2 | never |
| DefStatics | 42.15 | 10.40 | 0 / 0 | 94.1 / 92.7 | — |
| Prefix | 109.00 | 47.55 | none / none | 347.4 / 348.5 | never |
| Standing | 101.75 | 49.00 | none / none | 350.3 / 337.7 | never |
| Prefix shared | 78.90 | 19.15 | 2 / 2 | 171.3 / 163.6 | never |
| Standing shared | 68.00 | 18.30 | 1 / 1 | 153.9 / 152.6 | never |

| Repair medians (ms) | Fresh | DefStatics | Prefix | Standing | Prefix shared | Standing shared |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Final expression | 37.40 / 36.20 | 10.20 / 10.60 | 45.40 / 49.70 | 50.70 / 47.30 | 19.10 / 19.20 | 18.00 / 18.60 |

### Visible rename at 199

Switch the reader between two binders. The visible graph checks use the ordinary walk for renames. The fixed-spelling trie cannot handle these edits. The separate scan-and-jump lines in the hidden comparison are a different experiment.

At [six edits](cost-facerename99-rename.svg) the ordinary model reaches 99.45 ms. The marked Prefix line rises by 100.95 ms for a single edit. That cost warrants investigating how the graph handles a change of binder.

![Visible cell, Rename at 199, Changing the nearest binder.](cost-facerename99-rename.svg)

**† Timing only.** The [warning detail](#which-answers-agree) differs from Fresh. We exclude these lines from rankings.

| Visible engine | Initial B | Median A | Held vs Fresh | Measured total | Model vs DefStatics |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh | 47.00 | 32.35 | — | 250.8 / 271.2 | never |
| DefStatics | 47.25 | 8.70 | 1 / 0 | 102.1 / 102.9 | — |
| Prefix† | 106.55 | 100.95 | none / none | 712.0 / 747.4 | never |
| Standing† | 101.35 | 104.05 | none / none | 730.3 / 740.5 | never |
| Prefix shared† | 70.85 | 73.70 | none / none | 496.4 / 519.8 | never |
| Standing shared† | 68.65 | 72.25 | none / none | 516.0 / 509.4 | never |

| Repair medians (ms) | Fresh | DefStatics | Prefix | Standing | Prefix shared | Standing shared |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Changing the nearest binder | 31.25 / 35.85 | 8.25 / 9.00 | 99.70 / 107.35† | 103.75 / 104.90† | 71.55 / 74.60† | 73.70 / 72.00† |

### Visible rename at 399

Repeat the same six edits with the reader 200 definitions farther away.

The [six-edit estimate](cost-facerename199-rename.svg) for ordinary DefStatics rises to 104.80 ms. Prefix still takes about 100 ms per rename. Moving this use farther away changes little about that cost.

![Visible cell, Rename at 399, Changing the nearest binder.](cost-facerename199-rename.svg)

**† Timing only.** The [warning detail](#which-answers-agree) differs from Fresh. We exclude these lines from rankings.

| Visible engine | Initial B | Median A | Held vs Fresh | Measured total | Model vs DefStatics |
| ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh | 46.35 | 32.70 | — | 264.5 / 249.8 | never |
| DefStatics | 46.60 | 9.70 | 0 / 1 | 115.0 / 104.1 | — |
| Prefix† | 113.15 | 100.25 | none / none | 739.7 / 699.3 | never |
| Standing† | 96.95 | 102.55 | none / none | 711.7 / 713.2 | never |
| Prefix shared† | 76.80 | 72.20 | none / none | 522.9 / 506.6 | never |
| Standing shared† | 62.20 | 71.80 | none / none | 515.5 / 484.7 | never |

| Repair medians (ms) | Fresh | DefStatics | Prefix | Standing | Prefix shared | Standing shared |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Changing the nearest binder | 34.55 / 30.55 | 12.00 / 9.50 | 101.95 / 99.15† | 102.85 / 102.10† | 73.45 / 70.90† | 75.50 / 69.10† |

## Discussion

### Where did the time go?

Start with [the two-input plot at X = 0](cost-facetwo-mixed.svg). Both graph schedules have to construct reusable records. On this input the regular Prefix setup costs 111.20 ms, compared with 43.70 ms for ordinary DefStatics. Recovering that 67.50 ms difference requires saving time on subsequent edits.

Now move to [X = 7](cost-facetwo-mixed.svg). The gap between these two lines has grown. The graph rechecks very few definitions, but in the original visible path it prepares a snapshot for completion as well. In this case the median snapshot time alone is 15.00 ms for Prefix and 15.35 ms for Standing. Each exceeds the 8.05 ms median for an entire ordinary DefStatics update. The [measured seven-edit totals](#visible-two-inputs) include the full cost on every path.

Sharing preparation reduces the median Prefix repair on the [two-input type changes](cost-facetwo-type.svg) from 19.20 to 5.70 ms. Ordinary DefStatics takes 9.00 ms. Move to the [nearby sum](cost-facenear-type.svg) and the order reverses. Ordinary DefStatics takes 6.45 ms and Prefix shared takes 9.80 ms. The ordinary checker visits items as it walks toward the changed reader. The graph can reach a distant reader directly. To test how much that matters, move one reader through the program while holding its operands fixed. These two examples vary both distance and operands.

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr));gap:1rem">
<a href="#pt-facenear-type-1">Nearby sum · type changes<img width="100%" src="cost-facenear-type.svg" alt="DefStatics repairs a nearby type change fastest."></a>

<a href="#pt-facetwo-type-1">Two inputs · type changes<img width="100%" src="cost-facetwo-type.svg" alt="Both shared schedules have lower repair slopes on the distant two-input case."></a>
</div>

### Could the loop learn where to split?

The [Prefix partition experiment at edit zero](cost-initprefix-mixed.svg) and [at edit seven](cost-initprefix-mixed.svg) suggests a hypothesis. Keep fine boundaries where invalidations recur and group definitions that rarely change. We chose the edges with knowledge of this workload. A practical policy has to earn that information from past edits.

**First, learn a layout for the next build.** Count edits and invalidations separately. The student never touches definition 399, but it depends on the edited literal through its copy. A counter based only on cursor position would miss that reader. Track how much time a chunk spends revisiting unaffected definitions. Prefer a split where it would avoid repeated work. Use stable binding identities across insertions. Treat unknown or ambiguous identities as new.

Train on an earlier session and freeze the boundaries before the next one. Compare K0, K3, fixed groups of eight, the edge layout and the learned layout on exactly the same held-out edits. Try a repeated hotspot, a moving hotspot, alternating distant readers and scattered edits. Include a first visit with no history. Charge profiling, planning and construction to the session that pays them. Compare measured cumulative costs, tail latency and memory as well as median repair. A layout chosen with future edits visible can serve as an optimistic reference only.

**Then try one live split at a time.** Start between completed demands with one fixed-length loop, stable names and no concurrent evaluation. Keep the region’s input and output cells stable. Build replacement chunks off the active path. Replay the affected region and check its output and dependencies before switching readers. A matching output today does not establish that the next edit will wake the right readers. Retire old listeners only when the new edges are active. Keep a full rebuild as the recovery path. Test unchanged input, a change on each side of the split, downstream invalidation, undo and redo against Fresh. Check for duplicate notifications and retained nodes.

Charge the split to the edit that triggers it. If it costs C ms and saves S ms per future affected edit, the estimated break-even point is C / S such edits when S is positive. Require repeated evidence that a split could pay back. Limit changes per demand and wait before reconsidering a boundary. Add merging only after splits work. Use a longer quiet period for merging to avoid oscillation. Insertions, renames and changing graph topology can wait until the fixed loop is reliable.

### What would change the conclusion?

We know which definition the driver edits. We have only two timing orders per method, one laptop, a regular program shape and short sequences. Even the [nearby redo at X = 6](cost-facenear-mixed.svg) shows why an edit sequence can depart from its straight-line estimate. The shared variants ran later in a separate pair. A difference of a few tenths of a millisecond deserves more independent, interleaved runs. The individual edits within a session are correlated.

First, give both engines a way to supply reusable evaluator pieces. Verify that applying the pieces reconstructs the same program and evaluation information as the whole request. Then count encoded bytes and time the normal result path. Keep the existing DefStatics optimization enabled.

Extend the [direct checker timer](cost-controlmatched-mixed.svg) to the other seven inputs. Interleave all policies, rotate the edited definition and repeat on real tutorial exercises. Record the time to produce completion data, look up names, repair graph nodes, collect diagnostics and return the elaborated program. Keep the [initial demand](cost-facetwo-mixed.svg), [type-changing edit](cost-facetwo-type.svg) and [end of the sequence](cost-facetwo-mixed.svg) as separate checkpoints. Then repeat through the browser frame to see which saving reaches the student.

### A draft PR for Hazel

**Start with a parity test against [Modular editors, PR 2469](https://github.com/hazelgrove/hazel/pull/2469).** At the time of this run, its head was `modular-editors` at [6103a927](https://github.com/hazelgrove/hazel/commit/6103a927accab1f916c0cec6c743e875be6dda06). That is the Hazel revision used by the browser bundle. The [dev revision we checked](https://github.com/hazelgrove/hazel/tree/1fcbd53475c9335e6699491277c8146d5352f7f6) did not contain that DefStatics implementation. Base the first draft on the branch that supplies the comparison. Retarget to dev when it contains the same interface.

1. Extend [Test_DefStaticsParity.re](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/test/Test_DefStaticsParity.re) with the [second use at edit zero](cost-facelater-mixed.svg), [binder switch](cost-facerename199-rename.svg), [shadowed reader](cost-faceshadow-type.svg) and their undo sequences. Assert the reported binding, warning kind, range, displayed text, elaboration and completion snapshot. Keep the [known warning discrepancy](#which-answers-agree) as a regression case.
2. In a follow-up commit, put an opt-in graph policy at the [cached statics boundary](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/CachedStatics.re#L343-L380). Pass the prepared term through the same completion path. Implement the experiment in the source language. The replay’s compiled JavaScript instrumentation is a measuring tool. Keep ordinary DefStatics as the default and fall back to it outside the tested subset.
3. Attach the [per-class wins](#which-edits-favor-adapton), [whole-session totals](#how-does-ordinary-defstatics-do) and replay instructions. Ask for review of the answer contract first. Require agreement on the supporting tests and repeated visible-cell savings before discussing a default change.

After the branch and its tests exist, the author can publish the draft from that branch with the following commands. Refresh the base first if PR 2469 has moved.

```sh
git push -u origin research/visible-statics-parity
gh pr create --draft --repo hazelgrove/hazel --base modular-editors \
  --head research/visible-statics-parity \
  --title "Compare visible statics policies on identical edits" \
  --body-file "$REPORT037/visible-statics-parity.md"
```

The [draft description](visible-statics-parity.md) lists the proposed scope, controls and open questions. Set `REPORT037` to the local report directory. The commands assume a branch in the Hazel repository. No pull request is required to reproduce the report.

## Conclusion

The [checker comparison](cost-controlmatched-type.svg) makes type-changing edits a promising target for Adapton. To carry that saving into Hazel, test reuse of [evaluator pieces](#why-did-adapton-look-slower) next. For the short mixed sessions in the current editor, keep ordinary DefStatics. It has the lowest [measured totals](#how-does-ordinary-defstatics-do) in both orders on all eight inputs among the methods with matching answers. For a workload dominated by type changes with distant readers, test Standing with shared preparation next. Its modeled lead starts at [seven changes for shadowing](cost-faceshadow-type.svg) and [eight for the distant sum](cost-faceone-type.svg). Both predictions need longer traces. Resolve the [warning discrepancies](#which-answers-agree) before drawing conclusions about renames.

## Related work

Hazel’s [Modular Editors](https://github.com/hazelgrove/hazel/pull/2469) supply the DefStatics baseline. The [cell interface](https://github.com/hazelgrove/hazel/pull/3580) illustrates how the same program can appear in different contexts. [Adapton](https://adapton.org/) supplies demand-driven reuse. [Report 036](https://adapton.github.io/adapton-reports/036/) studies keeping a demand active across edits. Here the editor also has to prepare syntax, maintain hidden tests and display diagnostics. Those costs can change which implementation reaches the frame first.

## Reproduction and implementation notes

Read the [measurement protocol](MEASUREMENT.md) and [reproduction guide](REPRODUCE.md). Extract the [experiment kit](experiments-037.tar.gz), run `python3 reproduce.py verify` and follow the setup and smoke-test instructions. Use `python3 reproduce.py phases --tag scope` for the direct comparison and evaluator control, `python3 reproduce.py startup --tag cold` for startup and `python3 reproduce.py four-way --tag compare` for the eight visible programs and warning probes.

## Appendix · Adapton calls in the definition loop

### Which calls repeat?

Follow one definition, such as the distant reader `a199 = b0 + b198`. The editor needs names to construct its graph. Later it usually follows existing handles. The table uses OCaml names for the operations in the pinned browser build. The compiled adapter adds its own binding index and write log.

| When | API | What it does for this program |
| --- | --- | --- |
| Create the loop | [`Symbol.text`, `Symbol.tag`, `Symbol.call`](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/symbol.ml#L106-L116) | Give the loop, inputs and steps stable names. Derive a different name for each helper. |
| Build the schedule | [`Loop.prepare`, `cell_at`, `thunk`](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/loop.ml#L80-L96) | Reserve a destination handle per definition and a delayed computation per chunk. Prefix also builds the tree of delayed computations in `Loop.make`. |
| Read the binding | [`cell`, `get`, `put`](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/engine.ml#L789-L829) | The adapter creates cells for inputs and exported bindings. The reader looks up the handles for `b0` and `b198`. Reading their values records dependencies. Updating a binding can wake readers. |
| Execute a step | [`Loop.run_chunk`](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/loop.ml#L40-L59) | The callback reads the preceding state and the input. The loop writes the returned state with `put`. The next step receives that destination as its predecessor. |
| Demand a repaired answer | [`Loop.run`](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/loop.ml#L98-L103) or [`Standing.loop`](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/standing.ml#L399-L442) | Prefix calls `force` on the tree root. Standing registers listeners once, then forces pending chunks in order. |

### Three names from one base

For step symbol `s` under loop name `loop`, the [library derives these names](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/loop.ml#L35-L37). This OCaml sketch groups the expressions to show what they share.

```ocaml
let helper_names loop s =
  let name role = Symbol.call loop (Symbol.tag s role) in
  (name "value", name "step", name "node")
```

A numeric role could use `Symbol.nat` with `Symbol.call`. That would change the name tree. For this experiment we preserve the original text roles and test shorter names separately.

At K0 each definition begins a chunk. Prefix creates **400 value, 400 step and 400 node names**. Standing creates **400 value and 400 step names**. For coarser partitions only chunk starts need step names and Prefix node names. Precomputing three names for every definition would waste work there.

The counts above refer to final helper names. Each original expression also builds the text symbol and tagged intermediate. For example, 1,200 final Prefix names account for 3,600 of the [6,005 symbol constructions](#how-much-time-goes-into-names). Other calls include the adapter’s own input and binding names. The replay checks the helper counts on the initial demand and checks that none of those families is rebuilt during repair.

### Does a batch help?

The browser experiment varies only helper construction on the [two-input trace](#which-checker-returns-the-static-answer-sooner). The plain line builds the names on demand during setup. **Tags** shares each role’s text symbol once per loop. **Batch** shares the same labels and constructs the needed names together for each base, storing the step and node names in indexed arrays for schedule construction. The validation replay compares the derived names against the originals. Compare batch with tags to isolate grouping. Comparing batch with plain includes label reuse too.

Each graph uses the matched static-answer timer. Fresh and ordinary DefStatics come from the reference run. We ran the six graph settings in one order and its reverse, then checked each setting separately against Fresh. Each schedule has its own plot so the lines remain readable.

**Prefix**

![Prefix name construction for digits](cost-batchprefix-digits.svg)

![Prefix name construction for type changes](cost-batchprefix-type.svg)

![Prefix name construction for mixed edits](cost-batchprefix-mixed.svg)

**Standing**

![Standing name construction for digits](cost-batchstanding-digits.svg)

![Standing name construction for type changes](cost-batchstanding-type.svg)

![Standing name construction for mixed edits](cost-batchstanding-mixed.svg)

| Method | Initial, forward / reverse | Median initial | Mixed repair | Measured total, forward / reverse |
| --- | ---: | ---: | ---: | ---: |
| Prefix | 71.8 / 63.6 | 67.70 | 1.55 | 83.5 / 75.4 |
| Prefix tags | 63.1 / 60.6 | 61.85 | 1.60 | 75.5 / 72.8 |
| Prefix batch | 60.0 / 61.1 | 60.55 | 1.55 | 72.0 / 73.6 |
| Standing | 62.3 / 58.9 | 60.60 | 1.55 | 73.6 / 70.5 |
| Standing tags | 56.0 / 60.7 | 58.35 | 1.55 | 68.4 / 72.4 |
| Standing batch | 57.9 / 67.8 | 62.85 | 1.60 | 70.2 / 79.2 |

All times are ms. At [Prefix startup](cost-batchprefix-mixed.svg), grouping saves 3.1 ms in one order and costs 0.5 ms in the other compared with sharing labels alone. At [Standing startup](cost-batchstanding-mixed.svg), grouping costs 1.9 and 7.1 ms. Comparing plain Prefix with batch gives a larger 7.15 ms median saving, but that comparison includes the shared labels. Mixed repair changes by at most 0.05 ms across variants of each schedule. With only two orders we cannot infer a dependable repair saving.

### What did the collector see?

The browser timer cannot tell us how many objects the OCaml runtime would allocate. We ran a separate native microbenchmark on this laptop under AC power with the balanced profile, using OCaml 5.4.1 and Dune 3.25.0 in the release profile. Each build starts with 400 loop-scoped bases and produces 1,200 Prefix names in three output arrays. Eight rounds of 100 builds rotate and reverse the order. We validate every name before and after each measured block. The [raw CSV](symbol37.csv) records CPU time, allocation estimates, promotions and collections.

| Construction | CPU ms per build | Minor words per build | Promoted words per build | Minor / major collections per 100 builds |
| --- | ---: | ---: | ---: | ---: |
| Plain | 0.4293 | 34,824 | 3,844 | 16 / 6 |
| Tags | 0.3362 | 24,055 | 1,686 | 10 / 3 |
| Batch | 0.3367 | 24,042 | 1,687 | 10 / 3 |
| Short names | 0.1522 | 12,055 | 423 | 5 / 1 |

The table gives medians across rounds. Label reuse saves about 31% of minor words. Grouping the work saves a further 13 words **per 400 bases** and leaves the median collection counts unchanged. The native batch writes directly into preallocated arrays. The browser batch also manages temporary arrays for later consumers.

**One pass does not imply one allocation.** Each [symbol](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/symbol.ml#L8-L15) is an independent immutable record with its own kind, hash and level. Returning three existing symbols in a tuple can add a container. A genuinely packed design could keep one family record per base and pass a small role number separately. That requires consumers able to use the family and role directly. Creating a fresh pair or materializing a full symbol on every lookup could move the cost to repair. A live member could also keep the whole family reachable. This representation remains a proposal.

### Can we remove a repeated part of the name?

In the Hazel adapter the base already contains the loop name. For this fixed 400-definition loop, we tried using `Symbol.tag s role` directly instead of wrapping it again with `Symbol.call loop`. Both arms share the role labels. This changes the helper names. It leaves the original symbols that choose chunk boundaries and tree splits alone. We check that each base has the expected loop parent, that all helpers are distinct within the loop and that restoring the outer call recovers the original name. The general library accepts arbitrary bases. Removing the outer scope there could make unrelated loops overwrite the same cells.

**Prefix**

![Prefix shorter names for digits](cost-shortprefix-digits.svg)

![Prefix shorter names for type changes](cost-shortprefix-type.svg)

![Prefix shorter names for mixed edits](cost-shortprefix-mixed.svg)

**Standing**

![Standing shorter names for digits](cost-shortstanding-digits.svg)

![Standing shorter names for type changes](cost-shortstanding-type.svg)

![Standing shorter names for mixed edits](cost-shortstanding-mixed.svg)

We ran Prefix tags, Prefix short, Standing short and Standing tags, reversed that order, then validated the four methods. These are new controls. The changes below compare each short variant with its own control.

| Method | Initial, forward / reverse | Median initial | Mixed repair | Measured total, forward / reverse |
| --- | ---: | ---: | ---: | ---: |
| Prefix tags | 65.2 / 62.9 | 64.05 | 1.60 | 77.3 / 75.0 |
| Prefix short | 60.1 / 60.1 | 60.10 | 1.60 | 71.9 / 72.5 |
| Standing tags | 55.4 / 52.7 | 54.05 | 1.45 | 66.6 / 64.2 |
| Standing short | 52.7 / 49.0 | 50.85 | 1.75 | 64.7 / 61.9 |

[Prefix](cost-shortprefix-mixed.svg) saved 3.95 ms at startup with the same median repair. [Standing](cost-shortstanding-mixed.svg) saved 3.20 ms at startup but paid 0.30 ms more per repair. Standing’s shorter names still saved 1.9 and 2.3 ms over the seven actual edits. At [edit ten](cost-shortstanding-mixed.svg) the straight-line estimates are just 0.20 ms apart. With two orders, a longer run would be more informative than extrapolating that small difference.

**What to try next.** Start with an opt-in constructor for bases whose ownership by a single loop can be checked. Test two simultaneous loops using the same local step IDs, then insert, delete and rename steps. Check that no writes cross loops. Test a packed family separately, including how long its unused members stay reachable. Compare both against shared labels with the ordinary naming rules. The browser experiments here change the compiled adapter only.

[Browser samples](family-cost.json.gz) · [Checks and plotting code](family_cost.py) · [Reproduce both probes](REPRODUCE.md)
