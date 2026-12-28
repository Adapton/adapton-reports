# Incremental Type-Checking in Hazel

**Adapton implementation notes · Report 037 · Work in progress · Updated 28 December 2026**

[Edit examples](#introduction) · [Setup](#techniques-and-experimental-setup) · [Checker comparison](#results) · [Evaluator costs](#why-did-adapton-look-slower) · [Repair by class](#which-edits-favor-adapton) · [Discussion](#discussion) · [Draft PR](#a-draft-pr-for-hazel) · [Reproduce](#reproduction-and-implementation-notes)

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
3. **Earlier hidden checks.** The [earlier plot](cost-two-mixed.svg) times two checks inside a binding. It starts from a prepared term and stops inside the enclosing checker. The hidden adapter and the visible checker have different callers and return different results. Even identical source edits do not make these timers interchangeable.

![How Hazel chooses the evaluator request](requests.svg)

[EvalSplit](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/web/util/EvalSplit.re#L797-L810) looks for a cached DefStatics analysis whose merged type information and elaboration are the same objects as the returned answer. A matching analysis lets Hazel reuse encoded pieces. If the match fails, Hazel [falls back to a whole program](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/web/util/EvalSplit.re#L879-L889). Equal types alone do not satisfy this identity check.

[Startup experiments](#why-does-the-graph-cost-more-to-start) use the matched answer clock and vary the loop partition or the construction of graph names. They add 42 sessions in six batches. Each batch runs its settings in forward and reverse order plus one separate validation per setting. We reuse the reference Fresh and DefStatics results. The tag experiment includes new interleaved controls for both schedules.

The phase study adds two replays. First we trace the usual request path for Standing shared, ordinary DefStatics and Prefix shared. Then we force the existing whole-program fallback for the visible cell, running Fresh, ordinary DefStatics, Prefix shared and Standing shared. This second replay records the direct answer timer **before** the request, as well as the surrounding cell timer. We reverse each order and validate each method separately against Fresh. These 21 sessions use one 400-definition input. The other seven inputs have whole-cell measurements only. Timing calls can perturb small differences.

### What is the same in each run?

We open a fresh Chromium editor on a generated program with 400 definitions. Each method gets the same text, cursor movement and edits. In the eight-program study we time the **whole visible cell** from entry to return, including preparation of the editor’s completion data, checking, diagnostic collection and the elaborated program. Elaboration adds the information needed to interpret the code. The timer excludes the hidden cell, typing delay and paint. The [browser replay](#when-does-the-hybrid-checker-pull-ahead-with-faster-paste) measures a different interval through the next frame.

The visible experiment keeps hidden checking fixed. Each method must produce a result for the visible program on its own. This differs from checking the same definitions inside `let answer = (student program) in …`. A [separate experiment](#what-does-each-edit-invalidate) times two checks inside that binding. Its times cannot be read as visible-cell costs.

### What does each line do?

| Line | Work it keeps |
| --- | --- |
| **Fresh** | Run the ordinary visible checker with its item history cleared before each call. This gives the cost of starting over. |
| **DefStatics** | Keep each definition’s previous analysis. Walk the items and reanalyze those whose inputs changed. This is the ordinary checker on the Modular Editors branch. |
| **Prefix** | Record the graph of reads and writes. Repair the graph when the editor requests the answer. |
| **Standing** | Keep the demand active across edits. Process affected steps in dependency order. |
| **Prefix shared** and **Standing shared** | Keep the graph schedule but take the same prepared term and completion snapshot as DefStatics. Return the answer through the same visible-cell wrapper. |

A variable lookup on the fixed-name inputs reads a cell for the visible binding. Each definition has its own loop chunk (K0). The name index uses nine hash bits (D9), one per branch (w1). The [loop comparison](cost-chunkstanding-mixed.svg) and [trie comparison](cost-layoutstanding-mixed.svg) vary these independently inside the hidden checker. Renames can change which binder a use denotes, so the visible graph versions walk the bindings on those inputs. They do not use the fixed-name shortcut.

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

The [earlier hidden test](cost-two-mixed.svg) gave Standing a 1.65 ms repair. The [visible cell](cost-facetwo-mixed.svg) gave Standing shared 9.70 ms. We traced the usual visible path again to locate the work. These are new samples. Every column is a median in ms. Compute each phase per action before taking its median. The column medians need not sum to the total.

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

Larger chunks alone can be expensive during repair. Under K3 an invalidation can run an entire group and disturb its successors. See the [earlier partition study](#which-chunk-size-wins) for examples of how far that work can travel. Both edge schedules project a first lead over ordinary DefStatics at edit 10. [Prefix](cost-initprefix-mixed.svg) reaches 68.75 ms and [Standing](cost-initstanding-mixed.svg) reaches 70.25 ms against 71.05 ms. DefStatics still wins both measured seven-edit sessions. A general policy would need to find useful boundaries without knowing which definition the student will edit next.

### How much time goes into names?

Each step has a name. The loop derives additional names for its value, its scheduled computation and, for Prefix, its tree node. [Loop naming](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/loop.ml#L35-L38) uses the same three text labels repeatedly. In a separate K0 probe we time calls to [Symbol.make](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/symbol.ml#L100-L116) across the entire first static answer. These calls occur inside several of the phases above. Do not add their cost to those rows.

Prefix made 6,005 calls in each order, taking 29.3 and 31.5 ms in total. Standing made 4,805 calls, taking 25.2 and 24.6 ms. These figures include the cost of reading the clock around thousands of short calls. They identify a candidate for optimization. They do not estimate the time that a change would save.

We then removed the symbol timers and tested one small change in the compiled browser adapter. On the lines labeled **tags**, the loop shares the text symbols for `step`, `value` and `node` within one visible update. It still constructs each derived name and uses K0. We ran Prefix shared, Prefix tags, Standing shared and Standing tags, then reversed the order. The shared lines in this plot are fresh controls from that batch.

![Tag reuse for digits](cost-inittags-digits.svg)

![Tag reuse for type changes](cost-inittags-type.svg)

![Tag reuse for mixed edits](cost-inittags-mixed.svg)

At [edit zero](cost-inittags-mixed.svg), Standing falls from 59.60 to 55.60 ms. The paired initial runs are 58.0 versus 54.8 and 61.2 versus 56.4 ms. Prefix moves from 64.50 to 65.15 ms and the orders disagree on the direction. The [mixed slopes](cost-inittags-mixed.svg) stay between 1.60 and 1.80 ms. This small browser experiment gives a reason to test constant tag reuse in adapton-ml with more repetitions. It does not explain the whole gap or establish a general speedup.

[Startup measurements](startup-cost.json.gz) · [Summary and plots](startup_cost.py) · [Reproduction guide](REPRODUCE.md) · [Learning boundaries from edit history](#could-the-loop-learn-where-to-split)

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

**The same count can hide different answers.** At [the second use, X = 0](cost-facelater-mixed.svg), the graph records an unused warning on the binding for `b4`. Ordinary DefStatics and Fresh list that binding among the warning IDs, with an empty warning field on the item. [DefStatics computes unused bindings separately](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re#L2595-L2600). The same storage difference appears when [renaming at 199](cost-facerename99-rename.svg) and [at 399](cost-facerename199-rename.svg). The same three cases fail exact agreement for both shared variants. A separate probe matched locations, markers and elaboration in all 44 original graph answers on these three cases, including initial demands. It did not establish that downstream consumers display identical messages. The dagger flags a failure of exact stored-answer agreement. The [nested adapter’s missing warning](cost-later-mixed.svg) is a different failure. There the warning ID itself is absent.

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

A result about hidden tests can point the other way. In the [hidden two-input plot at X = 7](cost-two-mixed.svg), the graph starts from a prepared term. Its median repair costs under 2 ms for the two calls together. The visible comparison includes more work, and the hidden DefStatics line is a different, experimental adapter. Subtracting one plot from the other would conflate a new unit of work with a new baseline.

### Can chunking or a wider trie close the gap?

The [loop comparison at X = 2](cost-chunkstanding-mixed.svg) suggests trying one definition per chunk first. On this trace it gives both the earliest lasting lead against Fresh and the cheapest long-run slope. The [branch-width comparison at X = 7](cost-layoutstanding-mixed.svg) shows how close the trie layouts are at that setting. These are experiments inside the hidden binding. The [visible partition test](cost-initstanding-mixed.svg) covers one program. A recommendation for the editor needs wider coverage, including visible trie comparisons.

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

## Supporting experiments

The following studies preserve the earlier measurements and explain how the prototype evolved. They cover hidden tests, chunk and trie tuning, a two-engine control, parsing, graph internals, paste and the wait through an editor frame. Each uses its own baseline.



<details class="archive37">
<summary>Hidden tests · nested checker, dependencies and renames</summary>

## What does each edit invalidate?

Take the program apart along its **typing dependencies**. In the example below, an arrow points from a binding to a reader of its type. A new value can flow all the way to the result while the type checker stops at the first binding. A new type can travel through a copy, reach an addition and stop there. A new spelling can change which definition supplies an input even when both definitions keep their types.

[Nearby use](#a-copy-and-a-nearby-sum) · [Second use](#a-second-use-farther-down) · [Distant use](#one-reader-across-a-gap) · [Two inputs](#a-reader-with-two-inputs) · [Shadowing](#two-definitions-with-the-same-name) · [Final expression](#editing-the-final-expression) · [Rename](#moving-a-name-between-binders)

### Reading the crossover plots

All eight cases use 400 definitions. We time the two checks inside the hidden `answer` binding together. The visible editor always uses DefStatics.

- **Fresh** checks the whole expression from scratch on every edit.
- **Nested DefStatics\*** walks the definitions inside `answer`. We added this adapter to give DefStatics the same opportunity as Prefix and Standing to reuse work inside the binding.
- **Prefix** repairs the dependency graph when the answer is requested.
- **Standing** keeps that request active. It shares Prefix’s binding trie in the fixed-name examples.

**\* Nested DefStatics is not yet sound for diagnostics.** It can miss an unused-variable warning, even on the first check. We keep its timing line so readers can see what the approach might cost. On a failing input, a crossing describes time alone. We give it no rating and leave it out of the winners. Elsewhere the asterisk means it passed this trace but has known failures. [Ordinary DefStatics](#how-does-ordinary-defstatics-do) checks the student’s definitions directly.

**Edit zero is a measured first answer.** The plot shows cumulative milliseconds after X edits, **Y = A × X + B**. B is the median first check in two opposite run orders. A is the median repair cost for the selected kind of edit, pooling both orders. Select a tab to change the mix. Move the slider to compare totals at the same edit. “Beat Fresh” is the first whole edit where the line is strictly lower and stays lower.

Suppose Fresh costs 40 ms both initially and per edit. A checker starting at 120 ms and repairing in 1 ms catches up after 80 / 39 ≈ 2.05 edits. It wins on edit 3. This explains why initial overhead and crossover can look like the same whole number. If repair costs 30 ms instead, the very same build first wins on edit 9.

**The tables use measured sequences.** Each pair shows forward / reverse order. First records the first strict cumulative lead over Fresh. Sustained requires the lead to hold through the last recorded edit. Initial divides the checker’s first cost by Fresh’s. Repair gain divides Fresh’s median update by the checker’s. Final gain divides Fresh’s full recorded sum by the checker’s, including edit zero. A model can miss a slow redo or a costly first repair. The timing excludes the outer editor, painting, parsing and debounce. The [browser session](#when-does-the-hybrid-checker-pull-ahead-with-faster-paste) includes those costs.

For this report’s **crossover bands**, “well polished” requires at most 6× initial overhead and a sustained lead by edit 6 in both orders. “Polished” requires less than 10× and a sustained lead before edit 10. These labels describe this component on this trace. The [whole-benchmark criteria](../022/#inventory) also require evidence about chunking, demand and output costs. Each timing order has one session per method. A separate replay compares diagnostics and elaborated expressions with fresh checks. Each plot flags any mismatch.

### A copy and a nearby sum

`a0 → b0 → b1` is the short path. Start with `a0 = 1` and `b0 = a0`. Append 2, 3 and 4 to the literal. Each edit changes the integer value. The type available to the copy is still an integer. Prefix and Standing repair the first binding and reuse the rest. DefStatics also rechecks only that binding, but walks the item list.

Paste `.5`, undo, redo and undo. Now the copy changes type too. The expression `b1 = a1 + b0` reports an error on the float steps, but integer addition still produces the type `Int`. The error changes and the type exported to the next sum stays fixed. See [what happens if we compare the whole environment](#why-does-changing-the-type-reverse-the-result).

Nested DefStatics wins back setup first, on edit 1. The graph schedules start above 100 ms but spend about 1 ms per extra digit. Both pass Fresh on edit 2 and finish ahead of DefStatics. Adding the decimal costs more than a digit for all three repair methods.

![near, Same type. Cumulative milliseconds by edit count.](cost-near-digits.svg)

![near, Type changes. Cumulative milliseconds by edit count.](cost-near-type.svg)

![near, All seven edits. Cumulative milliseconds by edit count.](cost-near-mixed.svg)

| Hidden engine | Initial / Fresh | First | Sustained | Repair gain | Final gain | Crossover band |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nested DefStatics* | 1.51× / 1.55× | 1 / 1 | 1 / 1 | 4.45× / 4.23× | 2.73× / 2.59× | Well polished |
| Prefix | 2.68× / 2.70× | 2 / 2 | 2 / 2 | 36.62× / 27.12× | 2.90× / 2.84× | Well polished |
| Standing | 2.61× / 2.46× | 2 / 2 | 2 / 2 | 34.00× / 35.46× | 2.97× / 3.10× | Well polished |

### A second use farther down

Change `b5 = a5 + b4` to `b5 = a5 + a0`. Now the changed type reaches two sums. The checker has to revisit the second sum even though the first sum’s result type stayed fixed. A sequential [last-use walk](#can-we-stop-at-the-last-use) reaches binding 12. The named reads let the graph follow both paths. Repeat the same three digits and four type transitions.

**A counterexample at edit zero.** This change removes the only use of `b4`. Fresh reports the unused binding in both cells. Nested DefStatics misses it in the hidden cell on the very first demand in both timing orders, before any repair. In the validation replay the hidden cell was short one diagnostic on all seven edits, even though the elaborated expression agreed every time. Its timing here is for reference only. Prefix and Standing preserved the warning.

The requested result includes warnings, so the experimental adapter fails diagnostic equivalence. The [separate hole control](#why-did-the-unused-variable-warning-disappear) explains how a definition can lose a warning even on a fresh check. This example provides no evidence of an ill-typed term being accepted. It tests the nested adapter in the browser prototype.

Prefix and Standing both cross Fresh on edit 2 in both orders. Following the extra read still leaves the median cost of a type change close to 2 ms.

![later, Same type. Cumulative milliseconds by edit count.](cost-later-digits.svg)

![later, Type changes. Cumulative milliseconds by edit count.](cost-later-type.svg)

![later, All seven edits. Cumulative milliseconds by edit count.](cost-later-mixed.svg)

| Hidden engine | Initial / Fresh | First | Sustained | Repair gain | Final gain | Crossover band |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nested DefStatics* | 1.44× / 1.51× | 1 / 1 | 1 / 1 | 4.02× / 4.11× | 2.67× / 2.55× | Missing warning |
| Prefix | 2.47× / 2.34× | 2 / 2 | 2 / 2 | 27.41× / 26.28× | 3.08× / 2.99× | Well polished |
| Standing | 2.33× / 2.28× | 2 / 2 | 2 / 2 | 25.89× / 22.52× | 3.24× / 3.08× | Well polished |

### One reader across a gap

Keep the copy `b0 = a0`, but start a separate chain at `b1 = a1`. At binding 399 put `a199 = b0 + 1`. Only a single operand links the distant sum back to the edit. A [walk to the last use](#can-repair-skip-unrelated-definitions) crosses the entire gap. Recording the read lets the graph reach the addition without checking each unrelated definition.

Move the sum away and the nested DefStatics median for a type change rises from 12.35 to 19.15 ms. Prefix and Standing stay near 2 ms. The distance changes the slopes more than the crossover with Fresh, which still comes on edits 1 and 2 respectively.

![one, Same type. Cumulative milliseconds by edit count.](cost-one-digits.svg)

![one, Type changes. Cumulative milliseconds by edit count.](cost-one-type.svg)

![one, All seven edits. Cumulative milliseconds by edit count.](cost-one-mixed.svg)

| Hidden engine | Initial / Fresh | First | Sustained | Repair gain | Final gain | Crossover band |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nested DefStatics* | 1.25× / 1.47× | 1 / 1 | 1 / 1 | 2.65× / 2.95× | 2.21× / 2.15× | Well polished |
| Prefix | 2.07× / 2.49× | 2 / 2 | 2 / 2 | 27.41× / 30.67× | 3.07× / 2.94× | Well polished |
| Standing | 2.29× / 2.25× | 2 / 2 | 2 / 2 | 25.89× / 23.00× | 2.77× / 3.16× | Well polished |

### A reader with two inputs

Change the distant addition to `a199 = b0 + b198`. The left input carries the changed type. The right comes from the independent chain. Repair must retain the right input and replace the left. Dropping either one gives the [wrong diagnostics](#what-if-the-reader-needs-a-binding-inside-the-gap), even when the elaborated program agrees. This is the input for the longer session and the chunk comparison.

Here is the tradeoff from the opening example. Standing starts at 108.3 ms against 66.8 ms for DefStatics. Across the mix of edits it saves about 12 ms per repair relative to DefStatics. That pays back the 41.5 ms difference on edit 4 in the model. Prefix follows the same pattern. The measured seven-edit totals favor both graph schedules, with their order changing between runs.

![two, Same type. Cumulative milliseconds by edit count.](cost-two-digits.svg)

![two, Type changes. Cumulative milliseconds by edit count.](cost-two-type.svg)

![two, All seven edits. Cumulative milliseconds by edit count.](cost-two-mixed.svg)

| Hidden engine | Initial / Fresh | First | Sustained | Repair gain | Final gain | Crossover band |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nested DefStatics* | 1.33× / 1.65× | 1 / 1 | 1 / 1 | 3.33× / 3.47× | 2.28× / 2.11× | Well polished |
| Prefix | 2.38× / 2.55× | 2 / 2 | 2 / 2 | 25.89× / 27.12× | 2.92× / 3.12× | Well polished |
| Standing | 2.48× / 2.32× | 2 / 2 | 2 / 2 | 27.41× / 28.81× | 2.82× / 3.39× | Well polished |

### Two definitions with the same name

Rename `b198` and its uses to `a0`. The copy still reads the first `a0`. The distant sum reads the second one. Changing the first literal to a float should reach the addition through `b0` alone. Refreshing every name called `a0` at that point [introduces a spurious error](#which-a0-does-the-addition-read).

Standing takes the lead over Fresh on edit 2 in both runs. Prefix takes 2 or 3 edits. Look at the left edge to see why. Prefix starts about 29 ms higher than Standing here, while the two repair costs differ by only 0.2 ms across the mix.

![shadow, Same type. Cumulative milliseconds by edit count.](cost-shadow-digits.svg)

![shadow, Type changes. Cumulative milliseconds by edit count.](cost-shadow-type.svg)

![shadow, All seven edits. Cumulative milliseconds by edit count.](cost-shadow-mixed.svg)

| Hidden engine | Initial / Fresh | First | Sustained | Repair gain | Final gain | Crossover band |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nested DefStatics* | 1.71× / 1.46× | 1 / 1 | 1 / 1 | 3.24× / 2.57× | 2.14× / 2.04× | Well polished |
| Prefix | 3.16× / 3.04× | 2 / 3 | 2 / 3 | 25.78× / 25.11× | 2.50× / 2.38× | Well polished |
| Standing | 2.51× / 2.37× | 2 / 2 | 2 / 2 | 29.00× / 28.25× | 3.09× / 2.96× | Well polished |

### Editing the final expression

Leave the 400 bindings alone and edit the last `5` in `b199 + 5`. Append 2, append 3, undo, redo and append 4. No later definition depends on this literal. This isolates what it costs to find and reuse the unchanged prefix when only the result expression changes.

Here Nested DefStatics keeps the lead. Its first answer costs 64.5 ms and each edit costs 8.75 ms at the median. Both graph methods start higher and spend over 14 ms per edit. Both still beat Fresh by edit 3 in the recorded sessions. The straight line for Prefix predicts edit 4, a reminder that medians smooth out the order of slow and fast edits.

![end, Final expression. Cumulative milliseconds by edit count.](cost-end-end.svg)

| Hidden engine | Initial / Fresh | First | Sustained | Repair gain | Final gain | Crossover band |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nested DefStatics* | 1.50× / 1.48× | 1 / 1 | 1 / 1 | 4.69× / 3.93× | 2.16× / 2.08× | Well polished |
| Prefix | 2.79× / 2.51× | 3 / 3 | 3 / 3 | 2.60× / 2.50× | 1.22× / 1.21× | Well polished |
| Standing | 2.38× / 2.16× | 3 / 3 | 3 / 3 | 2.72× / 2.52× | 1.36× / 1.33× | Well polished |

### Moving a name between binders

Start with `a = 1.5` and `a0 = 1`. Delete the zero in the second name. The use `a + 1` now reads the nearer integer. Undo and redo, then append `x` to make `ax`, undo and redo again. Neither literal changed. Each edit switches the use between two binders. The two programs put the reader at binding 199 and 399 respectively.

Here the ordinary schedules walk the bindings. The scan variants [resolve both trees](#can-the-checker-find-the-reader-after-a-rename) and jump to the changed reader. We charge the scan once per action in addition to the two hidden passes. The [unused-variable warning](#why-did-the-unused-variable-warning-disappear) is part of the requested answer.

**Reader at binding 199**

Here, paying to find the reader saves time. Both scan variants beat Fresh from edit 2 in one order and edit 3 in the other. Their median repair, including the scan, is about 16 ms. The ordinary walks spend over 130 ms per edit against 42.6 ms for Fresh. Nested DefStatics drops a warning in the hidden cell on every action, so its low line buys an incomplete answer.

![rename99, Changing the nearest binder. Cumulative milliseconds by edit count.](cost-rename99-rename.svg)

| Hidden engine | Initial / Fresh | First | Sustained | Repair gain | Final gain | Crossover band |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nested DefStatics* | 1.18× / 1.35× | 1 / 1 | 1 / 1 | 5.10× / 5.23× | 2.61× / 2.42× | Missing warning |
| Prefix | 2.05× / 2.23× | none / none | none / none | 0.30× / 0.27× | 0.33× / 0.30× | No sustained lead |
| Standing | 2.65× / 1.94× | none / none | none / none | 0.23× / 0.29× | 0.25× / 0.32× | No sustained lead |
| Prefix scan | 1.92× / 2.33× | 2 / 3 | 2 / 3 | 2.58× / 2.46× | 1.48× / 1.28× | Well polished |
| Standing scan | 1.77× / 2.06× | 2 / 3 | 2 / 3 | 2.67× / 2.84× | 1.55× / 1.46× | Well polished |

**Reader at binding 399**

Moving the reader another 200 definitions changes little about the choice. The two scans cost roughly 14 ms per edit and both stay ahead from edit 2 in each order. The ordinary walks still cost over 120 ms per edit. The nested adapter again misses a warning.

![rename199, Changing the nearest binder. Cumulative milliseconds by edit count.](cost-rename199-rename.svg)

| Hidden engine | Initial / Fresh | First | Sustained | Repair gain | Final gain | Crossover band |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nested DefStatics* | 1.56× / 1.24× | 2 / 1 | 2 / 1 | 4.13× / 3.97× | 1.97× / 2.33× | Missing warning |
| Prefix | 2.61× / 1.95× | none / none | none / none | 0.37× / 0.28× | 0.37× / 0.33× | No sustained lead |
| Standing | 1.53× / 1.71× | none / none | none / none | 0.37× / 0.30× | 0.40× / 0.35× | No sustained lead |
| Prefix scan | 1.68× / 1.99× | 2 / 2 | 2 / 2 | 3.15× / 2.61× | 1.65× / 1.50× | Well polished |
| Standing scan | 1.47× / 1.91× | 2 / 2 | 2 / 2 | 3.27× / 2.66× | 1.84× / 1.56× | Well polished |

[Per-action evidence](crossover.json.gz) · [Model and checks](crossover.py)

</details>



<details class="archive37">
<summary>Granularity · loop chunks, trie depth and branch width</summary>

## Which chunk size wins?

Keep the [two-input sum](#a-reader-with-two-inputs) and the same seven edits. Change just the groups of definitions the graph can reuse as a unit. A larger group can cost less to build, but an edit that touches one member can force more work inside that group. Does the cheapest way to beat Fresh also give the cheapest long session?

Three settings determine how the checker groups work.

| Setting | What it controls | Browser comparison |
| --- | --- | --- |
| K | Where the loop cuts between definitions | K0, K1, K3, K5 |
| D | Total hash bits used to select a trie leaf | 9 bits |
| w | Hash bits consumed at each branch | 1 bit, two children |

**Only K changes in these plots.** We replay four recorded loop partitions. K0 puts each definition in its own group. K1, K3 and K5 use progressively fewer groups. The two hidden passes have separate boundaries. For each K, Prefix and Standing replay exactly the same boundaries. This is a separate run, so use its own Fresh line.

**At D9 w1, K0 wins both ways.** For either schedule it beats Fresh from edit 2, costs least through edit 7 and has the lowest median repair cost in both orders. K1 takes 4 to 7 edits. K3 and K5 save time on the first answer, but neither recovers its setup cost in seven edits. The separation between early and long-run winners in the [engine comparison](#a-reader-with-two-inputs) disappears when we hold the engine fixed and vary K.

Why so large a difference? On a digit edit all four settings check just one binding per pass. K0 visits no other cached bindings. K1, K3 and K5 replay 798 cached results across the two passes, including the writes that put those results back in the answer. A cache hit still costs time.

**What if we tune D instead?** The [native experiment](#can-the-context-tell-us-which-expression-to-recheck) varies both settings. Hold K at 0 and change D from 0 to 3, 6 and 9. A type change visits 400, 87, 12 and 5 loop positions respectively. Hold D at 9 and change K from 0 to 1, 3 and 5. Visits rise from 5 to 6, 34 and 121. That experiment counts work in a small checker. Below we time the same two-input edit in the browser at K0.

### Prefix

![Prefix chunks for digit edits](cost-chunkprefix-digits.svg)

![Prefix chunks for type changes](cost-chunkprefix-type.svg)

![Prefix chunks for the mixed session](cost-chunkprefix-mixed.svg)

### Standing

![Standing chunks for digit edits](cost-chunkstanding-digits.svg)

![Standing chunks for type changes](cost-chunkstanding-type.svg)

![Standing chunks for the mixed session](cost-chunkstanding-mixed.svg)

### Short and long sessions

First and Sustained count edits against Fresh in each order. Measured 7 includes startup and all seven observed actions. Model 31 and Model 100 extend the mixed median slope. They answer what would happen if that cost held steady. All costs are in milliseconds.

| Schedule at D9 w1 | Loop K | Initial B | Median A | First | Sustained | Measured 7 | Model 31 | Model 100 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix | 0 | 119.00 | 1.80 | 2 / 2 | 2 / 2 | 133.0 / 133.4 | 174.8 | 299.0 |
| Prefix | 1 | 104.95 | 34.85 | 7 / 6 | 7 / 6 | 348.2 / 352.3 | 1185.3 | 3589.9 |
| Prefix | 3 | 92.70 | 42.10 | none / none | none / none | 391.0 / 399.3 | 1397.8 | 4302.7 |
| Prefix | 5 | 94.65 | 41.50 | none / none | none / none | 374.8 / 390.6 | 1381.2 | 4244.7 |
| Standing | 0 | 104.50 | 1.65 | 2 / 2 | 2 / 2 | 118.9 / 117.7 | 155.6 | 269.5 |
| Standing | 1 | 93.95 | 32.70 | 7 / 4 | 7 / 4 | 342.0 / 324.2 | 1107.6 | 3363.9 |
| Standing | 3 | 93.50 | 41.75 | none / none | none / none | 400.9 / 385.3 | 1387.8 | 4268.5 |
| Standing | 5 | 90.25 | 43.55 | none / none | none / none | 377.5 / 401.0 | 1440.3 | 4445.2 |

[Partition boundaries and samples](sweep.json.gz) · [Compare winners by run order](chunk_cost.py)

## How wide should a trie branch be?

**What if we widen the branches?** At D9, w1 takes nine binary hops. With w3, the same nine bits select the same leaf in three eight-way hops. A lookup traverses fewer nodes, while a writer copies wider arrays. [Report 017](../017/index.html#fan-results) tested that tradeoff in Hazel. Its eight-way General checker beat the original binary General checker in all 27 paired traces. Across nine workloads, median time for setup plus 12 edits fell 11–40%. That comparison also changed the branch representation and count maintenance. Here the trie is a JavaScript index outside the dependency graph, so its costs need their own measurement.

Keep a single definition in each loop chunk. First compare D3, D6 and D9 at w1. That changes how many names can land together in a leaf. Then compare w1, w3 and w6 at D9. Each spelling still lands with the same neighbors. At w6 the last hop uses only the three remaining bits. All five layouts use the same array code in this run.

**All five layouts beat Fresh on edit 2 in both orders, for both schedules.** The median slopes span 1.60–1.85 ms. Loop chunking made a much larger difference on this input.

For Prefix, D9 w6 gives the lowest pooled slope and saves 4.6 and 1.4 ms over binary D9 through seven edits. For Standing, eight-way D9 w3 trims the median from 1.7 to 1.6 ms per edit. It wins the first seven-edit run against binary D9 by 3.9 ms and loses the second by 8.0 ms. A tenth of a millisecond per edit takes a long time to overcome even a small difference at setup. These two orders leave the choice of width open.

### Prefix with different trie layouts

![Prefix at K0, digit edits](cost-layoutprefix-digits.svg)

![Prefix at K0, type edits](cost-layoutprefix-type.svg)

![Prefix at K0, mixed edits](cost-layoutprefix-mixed.svg)

### Standing with different trie layouts

![Standing at K0, digit edits](cost-layoutstanding-digits.svg)

![Standing at K0, type edits](cost-layoutstanding-type.svg)

![Standing at K0, mixed edits](cost-layoutstanding-mixed.svg)

Read the repair medians by order alongside the pooled slope. A difference that changes direction between runs gives little reason to prefer one layout. The 100-edit column projects the pooled median. The seven-edit totals are measured.

| Schedule at K0 | Trie | Initial B | Median A | A by order | Sustained | Measured 7 | Model 100 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefix | D3 w1 | 114.00 | 1.70 | 1.7 / 1.7 | 2 / 2 | 132.9 / 123.5 | 284.0 |
| Prefix | D6 w1 | 122.55 | 1.85 | 1.8 / 1.9 | 2 / 2 | 134.2 / 141.4 | 307.6 |
| Prefix | D9 w1 | 117.00 | 1.70 | 1.7 / 1.7 | 2 / 2 | 129.5 / 133.3 | 287.0 |
| Prefix | D9 w3 | 117.90 | 1.75 | 1.8 / 1.7 | 2 / 2 | 131.4 / 132.6 | 292.9 |
| Prefix | D9 w6 | 114.00 | 1.60 | 1.6 / 1.6 | 2 / 2 | 124.9 / 131.9 | 274.0 |
| Standing | D3 w1 | 112.90 | 1.60 | 1.6 / 1.6 | 2 / 2 | 137.4 / 121.2 | 272.9 |
| Standing | D6 w1 | 102.15 | 1.65 | 1.6 / 1.7 | 2 / 2 | 115.4 / 115.8 | 267.1 |
| Standing | D9 w1 | 101.35 | 1.70 | 1.7 / 1.7 | 2 / 2 | 119.5 / 112.3 | 271.3 |
| Standing | D9 w3 | 103.60 | 1.60 | 1.6 / 1.6 | 2 / 2 | 115.6 / 120.3 | 263.6 |
| Standing | D9 w6 | 104.35 | 1.70 | 1.7 / 1.7 | 2 / 2 | 116.1 / 122.5 | 274.4 |

[Browser layout samples](layout.json.gz) · [Validation and comparison](layout_cost.py)

## How much of this reaches the editor?

The lines above cover the work inside the hidden binding. The student waits for more. In the [31-edit replay with faster paste](#when-does-the-hybrid-checker-pull-ahead-with-faster-paste), Standing stayed ahead of nested DefStatics from edit 6 in one order and edit 4 in the other. Prefix took 8 and 13 edits. These are cumulative times through the browser frame, with the actual edits in order. They include the cost of getting the program into the editor.

The rest of the report traces those costs. We start with [parsing](#does-keeping-the-syntax-help), follow [which bindings get checked](#can-repair-skip-unrelated-definitions), and end with [what the student waits for](#what-happens-over-a-longer-editing-session).

**Measurement limits.** The browser ran on AC power with the balanced profile in Chromium 140.0.7339.16. We used two timing orders and a separate validation replay. The laptop also ran a low-priority, single-job compiler build during part of the rename campaign. Each plot uses a contemporaneous Fresh baseline. Compare methods within a plot and treat small differences between orders cautiously.

</details>



<details class="archive37">
<summary>Visible control · ordinary DefStatics and Fresh</summary>

## Earlier two-engine control

Lift the student’s definitions out of `answer`. This is the program the student sees. Ordinary DefStatics can check each definition directly. In a separate comparison we run the visible cell with its history intact and with that history cleared before each check (**Fresh**). Both lines include the whole visible cell. The hidden charts above cover two calls inside another binding, so compare lines within each plot.

**Ordinary DefStatics preserved the warnings.** Its diagnostics and elaborated program matched fresh checking on all 52 edits, including the 19 edits across the three cases where the nested adapter missed a warning. The distinction matters. A fast check of the visible definitions does not establish that the same code can be used safely inside `answer`.

On the nearby sum, a new digit rechecks one definition. Changing the type rechecks three. Moving that sum to binding 399 still rechecks three. Adding a second use raises the count to four. Fresh analyzes all 401 positions every time, including the final expression. This explains why the visible checker’s line is so much flatter even though both lines start together.

**By edit 1, ordinary DefStatics is ahead in every case and both orders.** On the two-input program, the first answers cost 41.65 ms for DefStatics and 41.95 ms for Fresh. Repairs cost 7.95 and 34.60 ms at the median. Some runs show a lead at edit zero. Neither method has useful history then, so read those small initial differences as run variation.

![Visible DefStatics and Fresh, near](cost-visible-near.svg)

![Visible DefStatics and Fresh, later](cost-visible-later.svg)

![Visible DefStatics and Fresh, one](cost-visible-one.svg)

![Visible DefStatics and Fresh, two](cost-visible-two.svg)

![Visible DefStatics and Fresh, shadow](cost-visible-shadow.svg)

![Visible DefStatics and Fresh, end](cost-visible-end.svg)

![Visible DefStatics and Fresh, rename99](cost-visible-rename99.svg)

![Visible DefStatics and Fresh, rename199](cost-visible-rename199.svg)

The table uses the full edit mix, with B and A in milliseconds. Sustained gives the first lasting lead in each order. We checked source hashes and diagnostic counts against the original replay at every step. In the separate validation run we compared the ordinary visible cell’s diagnostics and elaboration against checking with history cleared after every edit. Initial checks compare counts only.

| Program | Fresh B | Fresh A | DefStatics B | DefStatics A | Sustained | Audited edits |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nearby sum | 43.70 | 32.90 | 42.60 | 5.55 | 0 / 1 | 7 |
| Second use | 41.85 | 35.40 | 42.50 | 6.45 | 1 / 1 | 7 |
| Distant sum | 42.10 | 33.85 | 42.15 | 8.20 | 1 / 0 | 7 |
| Two inputs | 41.95 | 34.60 | 41.65 | 7.95 | 1 / 0 | 7 |
| Shadowing | 41.90 | 33.80 | 42.15 | 8.20 | 1 / 0 | 7 |
| Final expression | 41.45 | 38.60 | 42.55 | 10.20 | 0 / 1 | 5 |
| Rename at 199 | 47.45 | 31.15 | 44.95 | 8.90 | 0 / 0 | 6 |
| Rename at 399 | 45.80 | 32.45 | 45.10 | 10.60 | 0 / 1 | 6 |

[Visible-cell measurements](visible.json.gz) · [Cross-check with the audit](visible_cost.py)

</details>



<details class="archive37">
<summary>Earlier studies · parsing, graph replays, paste and frame latency</summary>

## Earlier parser experiments

The [Chrome replay](#reproduction-and-implementation-notes) opens Hazel’s tutorial editor. Each action requests updated diagnostics for the visible program and hidden tests. Each checker also produces an elaborated expression, the program annotated by type checking. Hidden tests refresh first. We measure how long the editor takes to refresh diagnostics.

The driver generates a fixed chain of alternating constants and sums. Here is a small instance.

```ocaml
let a0 = 1 in
let b0 = a0 in
let a1 = 1 in
let b1 = a1 + b0 in
b1 + 5
```

In the initial comparison, at the **end**, append `2`, then `3` to the final `5`. Undo, redo and append `4`. Leave `5234` in place. At the **start**, repeat those actions on the first `1`, producing `12`, `123`, `12`, `123` and `1234`. Wait for diagnostics between actions. Each definition is a separate unit of reuse in the visible chain.

We vary how Hazel prepares the syntax and how it checks each cell.

- [**DefStatics**](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/derived/DefStatics.re) parses the program normally. It walks the top-level items of each cell and reuses saved analysis where the item and its context still agree.
- [**Standing**](https://github.com/hazelgrove/hazel/blob/8c6cd82f91a147a3745b8bff45bb2c813a0c83e3/.browser17/cost37.py) keeps a demand active for each pass, with a slot for each binding. It also tracks definitions inside `answer`. When the changed binding exports the same scope and the body and expected type agree, it updates the changed entries in the saved result and skips the remaining definitions.
- [**Focused parsing**](#how-the-parser-keeps-the-body) gives either checker the edited expression inside the old tree. It checks the surrounding editor structure and keeps the original binder, syntax IDs and body. Edits at the end take the ordinary parsing path. Hazel still prepares completion information.

**Checking** sums the timed checker calls across both cells. It excludes the tutorial’s preparation of the input term. **Frame** measures keydown to the second animation callback after refresh, including the editor’s delay, preparation, checking and browser work. It approximates when the student sees the answer. Checking can include calls during settling outside the frame interval. Do not add the times. Both are arithmetic means in milliseconds over the three forward edits at each location.

The hosted parser experiments below exclude opening, pasting and moving the cursor. Their tables cover repairs only. The [matched crossover replays](#what-does-each-edit-invalidate) separately measure the first answer and compare with Fresh.

## Parser and nested results

### Does keeping the syntax help?

**Yes, for the first literal.** At 2,500 definitions, Standing with a full parse reached the frame in 1,854 ms. Keeping the body brought that down to 1,295 ms. DefStatics with its usual parser took 2,058 ms. At the end, the two configurations shown below were only 20 ms apart.

Each entry shows **checking / frame** in ms. Compare across a row. Each size ran on a separate machine. We show the full-parse Standing control only at the start.

| Definitions | Start · DefStatics | Start · Standing (full) | Start · Standing (focused) | End · DefStatics | End · Standing (fallback) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 400 | 38.8 / 424 | 28.2 / 426 | 18.7 / 350 | 44.6 / 516 | 46.2 / 505 |
| 1,000 | 93.6 / 564 | 69.8 / 573 | 42.7 / 423 | 108.8 / 692 | 107.5 / 706 |
| 1,500 | 210.0 / 1,177 | 138.3 / 1,034 | 83.0 / 690 | 237.9 / 1,510 | 206.7 / 1,204 |
| 2,000 | 451.8 / 1,945 | 272.4 / 1,794 | 178.6 / 1,249 | 473.4 / 2,294 | 462.1 / 2,303 |
| 2,500 | 508.5 / 2,058 | 303.2 / 1,854 | 185.0 / 1,295 | 525.0 / 2,484 | 498.1 / 2,464 |

Full parsing builds a new tree before Standing recognizes the unchanged body. From 1,500 through 2,500 definitions we counted eight calls to the full expression translator on segments longer than 30 pieces per early action with that control and zero with focused parsing. These counts include work recorded while the editor settled. How much of the improvement can DefStatics get too?

### What if DefStatics gets the same parser?

**DefStatics also reaches the frame sooner.** In a separate run at 2,000 definitions, changing only its input preparation saved 491 ms to the frame. Switching both cells to Standing saved another 188 ms. With the parser held fixed, checking fell by 293.5 ms.

| Definitions | DefStatics | Focused DefStatics | Focused Standing |
| ---: | ---: | ---: | ---: |
| 1,500 | 279.6 / 1,485 | 280.0 / 1,200 | 112.2 / 1,064 |
| 2,000 | 495.6 / 1,984 | 476.3 / 1,493 | 182.8 / 1,305 |

These are first-literal means in ms. Both focused variants receive the same prepared user term and retain their own internal editor paths. The comparison leaves a question for the [cell experiment](#why-does-focused-standing-check-an-early-edit-faster-wip). Which cell accounts for the difference?

### Does the advantage survive on larger programs?

**Yes. At 5,000 definitions, focused Standing reached the frame in 2,506 ms against 5,664 ms for DefStatics on early edits.** We ran a single audited pass per size, with focused Standing first. The audit follows the frame and can affect later actions. Compare the two implementations within each row separately from the earlier timing runs.

Each entry shows **checking / frame** in ms.

| Definitions | Start · DefStatics | Start · Focused Standing | End · DefStatics | End · Standing (fallback) |
| ---: | ---: | ---: | ---: | ---: |
| 3,000 | 1007.8 / 2,836 | 339.3 / 1,691 | 1062.1 / 3,820 | 868.0 / 2,738 |
| 5,000 | 2012.2 / 5,664 | 614.9 / 2,506 | 2215.2 / 8,579 | 1764.9 / 4,690 |

The end-of-program mean at 5,000 definitions is sensitive to one slow frame. DefStatics took 5,116, 15,290 and 5,332 ms. Standing took 4,608, 4,793 and 4,668 ms with the ordinary parser. The focused parser cannot explain that gap. We need repeated runs with the order reversed.

### Did the answers agree?

**All 288 cell comparisons and 277 focused parse checks passed** in the hosted parser comparisons in this section. We compared each focused parse with a fresh whole parse, including syntax IDs, and checked the completion source and segment whenever reused. After each audited action we compared Standing with DefStatics on the same assembled term in each cell. This covered ordered diagnostic IDs, node kinds, complete marks and warning payloads, and the full elaborated trees.

At 400 definitions we also appended `x` to `1234` and undid it. Both checkers agreed as the additional errors appeared and cleared. We excluded those actions from the means. These traces produced no warnings. The [later-read check](#can-we-stop-at-the-last-use) below exercises nonempty warnings.

### What if every checker can reuse definitions inside the hidden tests?

This hosted comparison uses whole incoming environments for Adapton. The [local experiment](#can-we-stop-at-the-last-use) changes that stopping rule.

**The answer depends on whether the edit changes a type.** On digit edits, ordinary repair and Standing can both stop at the first definition. When the type changes, nested DefStatics can limit reanalysis to the few definitions that use the changed information.

The asterisk on the nested checker marks the [known diagnostic failures](#a-second-use-farther-down). Its agreement on this earlier trace is local to the edits tested here.

In this [controlled replay](nested.json), DefStatics handles the visible editor and the outer hidden cell throughout. We keep focused parsing and wrapper IDs fixed. Only the work inside `answer` varies.

- **Whole expression** (called `Original` in the raw data) checks the entire right-hand side whenever DefStatics reanalyzes `answer`. This is a control inside the same instrumented build. None of the four columns measures an unmodified checkout of `dev`.
- **Nested DefStatics** runs the same item loop and result assembly inside that binding. Each of the two checks of the right-hand side keeps its own cache.
- **Ordinary (Prefix)** repairs an Adapton graph on request. **Standing** keeps the demand active. Both use the same slots, scope comparison and saved body.

The type in the chart is the type of **`a0`**, the first binding. Start at the first literal and append `2`, `3` and `4`. All three edits preserve its integer type. Paste `.5` to get `1234.5`, then undo, redo and undo. All four transitions change the type. We verify the inferred type after each action.

We sum both calls inside the binding and average over the edits of each kind in two runs with opposite orders. The [timing table](#nested-timings) also gives total checking and frame times.

![Mean time inside answer for digit edits and type changes. Each panel uses its own scale.](nested.svg)

At 1,000 definitions, giving DefStatics access to the nested definitions reduced mean time inside `answer` from 154.3 to 11.8 ms on digit edits. Ordinary repair took 2.2 ms and Standing took 2.1 ms. That small difference gives little evidence for a scheduling advantage.

Why does the lower panel look so different? In `let a0 = 1234.5 in let b0 = a0 in let a1 = 1 in let b1 = a1 + b0 in …`, the first two names now denote floats. The integer addition reports an error but still has result type `Int`. That leaves the input type of the next sum unchanged.

| What does each step depend on? | Work per pass on the type change |
| --- | --- |
| Whole expression | Check the entire right-hand side again. |
| Nested DefStatics | Walk the items. Reanalyze `a0`, `b0` and `b1`. |
| Prefix and Standing in this chart | Compare the entire incoming environment. Every later step still sees the changed types of `a0` and `b0`, so all steps run. |
| [Later last-use experiment](#can-we-stop-at-the-last-use) | Stop after `b1`. The walk reaches four bindings, including `a1` on the way. |

The last row uses an extra index. The graph above measures the earlier implementations without it. Changing the schedule alone leaves the environment comparison intact.

On type changes, nested DefStatics took 13.0 ms. Ordinary repair took 919.7 ms and Standing took 899.1 ms. Both were slower than checking the whole expression again. The difference reached the screen. Nested DefStatics averaged 383 ms to the frame against 1,305 ms for ordinary repair and 1,279 ms for Standing.

Digit edits were less decisive at the screen. In the forward run, Standing reached the frame before nested DefStatics, 372 versus 512 ms. In the reverse run, nested DefStatics reached it first, 428 versus 487 ms.

The new replay passed **224 cell comparisons and 559 syntax checks**. We cleared the reference checker’s item cache for each comparison and restored the measured cache afterward. Each cell agreed on all diagnostics and the full elaboration. The float introduced an error in each cell and undo removed it. The runs recorded 4 extra refreshes with matching counts. All occurred on redo at 400 definitions. We kept their time.

## Implementation studies

### Why does focused Standing check an early edit faster? (WIP)

**The strongest clue is the size of the item that changes.** In a [separate timing run](phases.json) at 1,000 definitions, DefStatics visited 1,001 items in the visible cell and reanalyzed one. That took 5 ms inside its item loop. The hidden cell visited and reanalyzed just three items, yet took 195 ms in the loop. One item contained the entire student program.

If the nested definitions explain the gap, switching only the hidden cell to Standing should help. We held focused parsing and wrapper IDs fixed and tried every assignment. The bars show mean checking time over three early edits at 1,500 definitions.

![Checking at 1,500 definitions by visible and hidden checker. DefStatics in the visible cell and Standing in the hidden cell takes the least time.](swap.svg)

**Changing just the hidden checker cut checking from 193.8 to 24.0 ms.** Changing the visible checker as well raised it to 80.7 ms. The same mixed assignment had the lowest mean checking time at every size in this experiment.

The table shows **checking / frame** in ms, with the visible checker first.

| Definitions | DefStatics / DefStatics | DefStatics / Standing | Standing / Standing | Standing / DefStatics |
| ---: | ---: | ---: | ---: | ---: |
| 400 | 50.5 / 378 | 8.9 / 342 | 23.2 / 361 | 57.3 / 402 |
| 1,000 | 107.9 / 558 | 18.5 / 565 | 55.2 / 590 | 173.9 / 680 |
| 1,500 | 193.8 / 805 | 24.0 / 655 | 80.7 / 814 | 262.0 / 920 |

At 1,000 definitions the mixed assignment saved 89.4 ms of checking, yet reached the frame 7 ms later than DefStatics in both cells. A single short replay cannot resolve a frame difference that small.

Two simpler explanations look insufficient. At 1,000 definitions, stabilizing the wrapper ID alone reduced hidden reanalysis from three items to two, but checking barely moved, from 110 to 108 ms. In the separate timing run, skipping a redundant semantic parse inside DefStatics changed checking from 207 to 214 ms.

### Why does changing the type reverse the result?

**The checkers track different dependencies.** For a digit edit, both Adapton schedules see that `a0` still exports an integer. Each evaluates the first binding once per pass and reuses the finished body. Nested DefStatics reanalyzes only that binding but still visits the remaining items and assembles the answer.

For a float edit, `a0` changes type, so `b0` changes too. The next sum, `a1 + b0`, reports a type error. Nested DefStatics reanalyzes three items per pass, consistent with the path from `a0` through `b0` to `b1`. The Adapton prototype compares the entire incoming environment at each step. That environment still contains the changed binding, even at steps that never read it. At 1,000 definitions, the counters record 999 downstream misses per pass for each schedule, all at the incoming environment comparison.

### Can we stop at the last use?

**Yes, on this chain.** After a type change, both Adapton schedules evaluated four bindings per pass out of 400. They still evaluated just one after a digit edit. Nested DefStatics reanalyzed three bindings per type change and visited the whole chain.

The key question at the end of a binding is whether any later expression can still observe a type that changed. Follow the first four definitions.

| Binding | What changes when `a0` becomes a float? | Why continue or stop? |
| --- | --- | --- |
| `a0 = 1234.5` | Its type changes. | `b0` reads it. |
| `b0 = a0` | Its type changes too. | `b1` reads it. |
| `a1 = 1` | Its type stays the same. | The loop still has to reach `b1`. |
| `b1 = a1 + b0` | The sum acquires an error. Its exported type stays the same. | No later expression reads `a0` or `b0`. Keep the error and reuse the remaining body. |

We computed each name’s last use from the generated program before loading the editor. The checker walks consecutive bindings until it has passed every use of a changed type. It patches the saved analysis with the entries from the bindings it just checked. The extra visit to `a1` shows how this differs from jumping directly between affected definitions.

**What if we use `a0` again?** In a separate check we changed `b5 = a5 + b4` to `b5 = a5 + a0`. The checker now had to reach the twelfth binding. Both schedules did. They reported the extra type error when we pasted `.5` and cleared it on undo. Replacing the read of `b4` also introduced a warning in each cell. The warning payloads agreed with the reference throughout.

We repeated the seven edits on the original chain on the [same laptop](#local-replay) with focused parsing and fixed wrapper IDs. Each row gives means in ms for **inside `answer` / total checking / frame** over three digit edits or four type changes. We show both orders and retain slow frames. Compare only within this local experiment.

| Order | Inside answer | Digit edits | Type changes |
| --- | --- | --- | --- |
| Forward | Prefix | 2.0 / 15.8 / 340.3 | 1.7 / 17.9 / 1,096.9 |
| Forward | Standing | 2.3 / 17.7 / 341.3 | 1.0 / 13.6 / 1,017.6 |
| Forward | Nested DefStatics* | 11.2 / 22.9 / 342.7 | 8.2 / 19.1 / 773.6 |
| Reverse | Nested DefStatics* | 10.1 / 22.3 / 336.4 | 9.5 / 20.5 / 749.6 |
| Reverse | Standing | 2.3 / 18.7 / 343.1 | 1.3 / 16.1 / 753.3 |
| Reverse | Prefix | 2.5 / 16.6 / 345.0 | 1.5 / 16.4 / 728.6 |

**Checking inside the binding was faster in both orders.** On the original chain, the two Adapton schedules averaged 1.0–1.7 ms inside `answer`, compared with 8.2–9.5 ms for nested DefStatics. These are separate session means on the laptop. The hosted timings above use different machines.

**The screen still stalled on redo.** In all six sessions the first paste reached the frame in 373–384 ms, but redoing the same change took 1,811–3,245 ms. The two slowest redos each refreshed twice. We kept all the frames. The measurements do not establish what caused that delay.

[Local protocol and audits](#last-use-replay) · [Recorded actions](last-use.jsonl.gz)

### Can repair skip unrelated definitions?

**Yes, in a case where the distant reader needs only one earlier binding.** We moved the use of `b0` almost to the end of the program. In the larger example, the first two bindings still say `a0 = 1` and `b0 = a0`. We start an independent chain with `b1 = a1`. Binding 999 is now `a499 = b0 + 1`. Binding 1,000 combines the two chains.

![Linear repair checks 999 bindings. Direct repair checks only bindings 1, 2 and 999, reusing 996 independent bindings and the final binding.](sparse.svg)

Pasting `.5` changes the types of `a0` and `b0`. The distant addition now reports an error but keeps its integer result type. The last-use rule tells the checker **where it can stop**. The reader index also tells it **where to go next**.

- **Walk** checks every binding through the addition, then reuses the remaining body.
- **Jump** checks the first two bindings and calls the same binding checker directly on the addition. Both schedules followed the exact sequence 1, 2, 399 at 400 definitions and 1, 2, 999 at 1,000. Undo removed the error and redo restored it.
- **Nested DefStatics** also reanalyzed just three definitions per pass. It visited every definition and the final expression to assemble the result.

These are local arithmetic means in ms over four type transitions per row. The first column of timings sums the two passes inside the hidden binding. Checking and frame times cover the editor as a whole. Each size ran once per method. Compare methods within each size. The [replay](#sparse-replay) used the same source, key sequence and output checks for all five methods.

| Definitions | Repair | Inside answer | Checking | Frame |
| --- | --- | --- | --- | --- |
| 400 | Prefix · walk | 127.5 | 141.0 | 443.5 |
| 400 | Prefix · jump | 1.4 | 18.9 | 321.6 |
| 400 | Standing · walk | 127.8 | 141.1 | 438.4 |
| 400 | Standing · jump | 1.6 | 19.6 | 328.8 |
| 400 | Nested DefStatics* | 20.0 | 33.1 | 333.6 |
| 1,000 | Prefix · walk | 704.2 | 734.4 | 1,077.9 |
| 1,000 | Prefix · jump | 1.6 | 39.1 | 384.3 |
| 1,000 | Standing · walk | 710.1 | 741.8 | 1,092.2 |
| 1,000 | Standing · jump | 1.7 | 40.7 | 388.4 |
| 1,000 | Nested DefStatics* | 33.2 | 62.4 | 427.3 |

**The gap narrowed considerably by the time the frame arrived.** At 1,000 definitions, Standing took 710.1 ms inside `answer` with the walk and 1.7 ms with the jump. Nested DefStatics took 33.2 ms there. The corresponding waits for a frame were 1,092, 388 and 427 ms. These sessions show that skipping the gap is possible. They give little evidence for choosing one scheduler over the other.

The jump is a shortcut inside the second binding’s repair. The scheduler still runs the first two steps. Directly calling the checker for the third affected definition avoids scheduling all the intervening steps. This tests the value of knowing the reader on this program. It does not establish that either scheduler automatically discovers sparse dependencies.

### What if the reader needs a binding inside the gap?

Change one operand in the preceding example. Binding 999 now computes `a499 = b0 + b498`. The last skipped definition supplies `b498`, the sum accumulated over the independent chain. The checker needs the **new type of `b0`** and the **unchanged binding of `b498`** at the same time.

The two incomplete versions fail in opposite ways. We ran these controls at 400 definitions, where the second operand is `b198`.

| Context used for the distant addition | What the hidden checker reported |
| --- | --- |
| Only the new context just after `b0` | One extra diagnostic on each of the four type changes. The gap operand was missing. |
| Only the context saved at the addition | The real error was missing on paste and redo. The old `b0` still had integer type. |
| Saved context with refreshed prefix bindings | The error appeared on paste and redo and cleared on both undos. |

**The elaborated trees agreed even when the diagnostics were wrong.** Comparing the two outputs separately caught both mistakes.

For the third version we started with the context at the distant addition. We used Hazel’s pattern checker to bind `a0` and `b0` there again with their original patterns and current types. That left the independent sum available. Both Adapton schedules checked just the first two bindings and the addition on each type change. They checked only the first binding on digit edits.

These are local arithmetic means in ms over the four type changes in each session. As above, **inside answer** sums the two passes inside the hidden binding. Compare methods within each size. We excluded both incomplete contexts from the timing table. Each method ran once per size, in the [same order as the single-input test](#sparse-replay).

| Definitions | Repair | Inside answer | Checking | Frame |
| --- | --- | --- | --- | --- |
| 400 | Prefix · walk | 124.2 | 136.7 | 427.3 |
| 400 | Prefix · jump | 1.9 | 18.8 | 323.5 |
| 400 | Standing · walk | 123.2 | 135.8 | 430.8 |
| 400 | Standing · jump | 1.8 | 19.7 | 324.9 |
| 400 | Nested DefStatics* | 19.3 | 31.4 | 330.3 |
| 1,000 | Prefix · walk | 718.8 | 750.8 | 1,117.2 |
| 1,000 | Prefix · jump | 2.6 | 39.8 | 392.6 |
| 1,000 | Standing · walk | 686.8 | 716.4 | 1,071.8 |
| 1,000 | Standing · jump | 2.5 | 36.0 | 372.0 |
| 1,000 | Nested DefStatics* | 33.6 | 61.4 | 417.1 |

At 1,000 definitions, Standing spent 2.5 ms inside `answer` with the jump and 686.8 ms with the walk. Nested DefStatics took 33.6 ms there. The corresponding waits for a frame were 372, 1,072 and 417 ms. The jump kept both inputs available without traversing the intervening chain. This example leaves the entire gap unchanged, so its saved bindings remain usable.

[Two-input protocol and checks](#two-input-replay) · [Action data including both incomplete contexts](two-inputs.jsonl.gz)

### Which `a0` does the addition read?

We renamed the 398th binding from `b198` to `a0` and updated its uses in the 400-definition example. Now `b0` still reads the first `a0`, but `a199 = b0 + a0` reads the nearer one. Pasting `.5` changes the first `a0` and `b0` to floats. The nearer `a0` remains an integer.

Restoring both prefix bindings in Prefix hid that integer. On paste and redo the hidden check reported **three diagnostics where a full check reported two**. The elaborated trees still agreed.

Before editing, we resolved each use to the nearest preceding definition. The addition reads bindings 2 and 398, so only binding 2 (`b0`) needed refreshing from the prefix. With this rule, Prefix and Standing matched the full diagnostics and elaboration on all seven actions each. Both visited bindings 1, 2 and 399 in each pass on type changes.

This checks correctness for a fixed chain. An edit that changes which definition a use refers to would require revisiting the index. Run [`python3 shadow.py`](shadow.py) on the [three recorded sessions](shadow.jsonl.gz) to verify the control and both repairs. The records use zero-based positions.

### What if a rename changes which binding is read?

The first two definitions are `let a = 1.5 in let a0 = 1 in`. Definition 399 computes `a + 1`. Delete the `0` in `a0` and the addition reads the nearer integer. Undo the deletion and it reads the outer float again. Redo the deletion, type `x` to rename the inner binding to `ax`, then undo and redo that rename. Each of the six edits switches the binding that supplies `a`. Neither definition changes type.

**A type change alone cannot tell us when to revisit the addition.** We gave both jump schedules the position of the reader in advance. Whenever definition 2 changed, they rechecked definition 399 in the current context just after definition 2. Hazel resolved the name anew. That context suffices here because no intervening definition binds `a` and the addition needs no other program input.

| Schedule | Checked per pass | Inside answer (ms) | Frame (ms) |
| ---: | ---: | ---: | ---: |
| Nested DefStatics* | 2 | 10.7 | 415 |
| Prefix walk | 399 | 127.3 | 525 |
| Prefix jump | 2 | 14.9 | 402 |
| Standing walk | 399 | 129.3 | 521 |
| Standing jump | 2 | 15.1 | 389 |

Standing’s jump reduced the mean time inside `answer` from 129.3 to 15.1 ms. The mean wait for a frame fell from 521 to 389 ms. Prefix showed a similar reduction. With one session per schedule, the small differences between Prefix and Standing are inconclusive.

The table gives arithmetic means over six actions in one 400-definition session per row, run in order. Work counts are per pass. Times in milliseconds sum both passes inside `answer` or measure the wait for the frame. Each method used the full parser. The walks checked definitions 2 through 400. The jumps checked 2 and 399. Both Prefix and Standing matched full diagnostics and elaboration on every action with either schedule.

\* **Nested DefStatics missed an unused-variable warning on all six actions.** It visited 401 entries per pass and analyzed two. Its elapsed times describe an incomplete result. When both definitions were named `a`, the outer one was unused. Otherwise the unused name was `a0` or `ax`. The type error appeared and cleared correctly, and the elaborated trees agreed.

Run [`python3 rename.py`](rename.py) on the [recorded replays](rename.jsonl.gz) to reconstruct the source hashes, verify the missing warnings and reproduce the table. The local driver used the same browser build as the sparse replay. We kept the number and order of definitions fixed throughout.

### Why did the unused-variable warning disappear?

DefStatics checks each definition with a hole in place of its body. [Hazel records the hole](https://github.com/hazelgrove/hazel/blob/d953a1abeb2a383742869804e91ff1b54dd2fd39/src/language/statics/Statics.re#L910-L919) because the missing expression might use a surrounding binding. The [unused-variable rule](https://github.com/hazelgrove/hazel/blob/d953a1abeb2a383742869804e91ff1b54dd2fd39/src/language/statics/Warning.re#L44-L48) then suppresses the warning.

We inspected the first two bindings after each rename, undo and redo. In both passes the warning was already absent from the individual definition's map and stayed absent in the combined map. Rechecking the same binding with a fresh hole reproduced the omission. Substituting a closed literal produced a warning for **both** bindings, including the one used later. This control isolates the effect of the hole. A correct repair needs information about uses in the actual body. We excluded the instrumented replay from the timing tables.

### Can the checker find the reader after a rename?

We ran the same six actions twice per schedule, placing `a + 1` at definition 199 in one program and 399 in the other. Only the program generator knew the target position. After each edit a browser routine walked the old and new parsed programs. It resolved each use to the nearest preceding definition and compared the two lists. The single changed entry identified the reader and which binding now supplied its input.

| Schedule | Reader | Scan (ms) | Inside answer (ms) | Frame (ms) |
| ---: | ---: | ---: | ---: | ---: |
| Prefix jump | 199 | 1.5 | 13.5 | 659 |
| Standing jump | 199 | 1.4 | 13.8 | 665 |
| Prefix jump | 399 | 1.2 | 15.6 | 424 |
| Standing jump | 399 | 1.0 | 15.5 | 398 |

Each row averages six actions in a single session, in run order. The scan ran once per action, outside the two timed passes inside `answer`. The wait for a frame includes the scan. All times are milliseconds. We kept the first action, which took over a second in both sessions at position 199. With one session per row and a fixed run order, we cannot attribute differences in frame time to reader distance.

The scan found the correct reader on **all 24 actions**. Each pass checked only the renamed binding and the reader. Diagnostics and elaboration matched the full check in both contexts. The cost of finding the reader still grows with the program. We scanned all 400 definitions and 399 uses in each tree. This test assumes a flat chain, unchanged right-hand sides and exactly one use whose binding changes.

Run [`python3 discovery.py`](discovery.py) on the [warning and discovery records](discovery.jsonl.gz) to verify all four warning observations per binding, the resolved positions, the edits and the timings.

### Can a name index avoid the second scan?

We kept two ordered lists per name, one for definitions and one for uses. Renaming the second binding removes its position from the old name’s list and inserts it in the new one. For each name we look for uses after the edit through the next definition of that name. That definition’s own right-hand side still sees the preceding binding.

The index inspected **two binder names and one use** on each edit. We located the changed binder by walking from the start, so a late edit can still require a long search. The index uses arrays, where inserting or removing a definition can shift other entries. Parsing still processes the whole program.

| Schedule | Reader | Build | Maintain index | Scan both trees |
| ---: | ---: | ---: | ---: | ---: |
| Prefix jump | 199 | 2.7 | 1.1 | 183.5 |
| Standing jump | 199 | 1.9 | 1.5 | 178.1 |
| Standing jump | 399 | 1.3 | 0.9 | 173.9 |
| Prefix jump | 399 | 1.3 | 1.4 | 179.9 |

Times are in milliseconds. Build measures one initial index construction. The last two columns give **total time for 768 lookups per method**, excluding construction. After each of six real edits we used the same pair of parsed trees to replay the edit and its inverse 16 times per batch. We discarded one warm-up batch per method, then alternated which method went first over four measured pairs. Some short batches fell below the timer resolution. This measures repeated lookup on warm inputs and does not establish a frame-time improvement.

Both methods identified the same changed use and the same old and new binders in every replay. After each real edit we compared all 399 resolutions and all 400 binder names with a fresh scan. The full diagnostic and elaboration checks passed for both schedules at both reader positions. [Replay the graph](graphs.html#index199-0-0) or run [`python3 indexed.py`](indexed.py) on the [recorded sessions](indexed.jsonl.gz). The index lives outside the DCG. Either checker could use it.

### Does the cell comparison repeat on a laptop?

For the cell comparison we replayed the original 400-definition chain once on a laptop. The table again shows mean **checking / frame** in ms for the three forward edits to the first literal, with the visible checker first. Compare the four assignments within this run. The browser and hardware differ from the hosted runs.

| DefStatics / DefStatics | DefStatics / Standing | Standing / Standing | Standing / DefStatics |
| ---: | ---: | ---: | ---: |
| 57.9 / 400 | 9.2 / 356 | 29.6 / 411 | 67.8 / 404 |

The mixed assignment with Standing in the hidden cell again had the lowest checking time. The fixed run order and three successive edits leave the frame estimates sensitive to noise. [Local samples](local-cells.json) · [Replay instructions](#local-replay)

### How much does scheduling contribute?

We kept DefStatics in the visible editor. Inside the hidden cell we compared **Prefix**, the ordinary repair schedule, with **Standing**, which keeps a demand active and processes pending steps in order. Both used the same binding slots, parser, scope check and saved body. We ran the same 400-definition example in both orders on the laptop.

Each timing pair gives **checking / frame** in ms across the two cells. Each row averages the three forward edits at each location in one session. Read adjacent rows as a pair.

| Run | Hidden scheduler | Start | End |
| --- | --- | --- | --- |
| 1 | Prefix | 10.2 / 337 | 18.6 / 535 |
| 1 | Standing | 10.0 / 336 | 19.8 / 541 |
| 2 | Standing | 10.4 / 338 | 20.4 / 532 |
| 2 | Prefix | 10.2 / 355 | 19.0 / 536 |

**Neither scheduler consistently checked early edits faster.** The small difference changed direction when we reversed the order. Prefix checked the final edits faster in both pairs, but the frame times favored a different scheduler in each pair. Two pairs cannot establish a reliable timing advantage.

Each early edit recorded two evaluations in either mode. Both detected that the first binding still exported the same scope and reused the saved result for the remaining definitions once per edit. Appending `x` to make the literal invalid and undoing that edit each recorded 401 evaluations and no cutoff. These observations support keeping the nested reuse even if the scheduler changes.

This replay measures whole-editor checking on the original chain. The nested experiment above times work inside `answer` separately and tests changes to exported types. [Scheduling data and checks](#scheduling-replay)

### Why did a cache hit send repair down the whole chain?

In the [browser build](https://github.com/hazelgrove/hazel/blob/81084cc0e006f96624f411afa1b98a31e926cf62/.github/workflows/measure-undo.yml#L11-L38), [Hazel's context](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/language/statics/Ctx.re#L46-L56) stores a list. Extending it shares the earlier entries. [Variable lookup](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/language/statics/Ctx.re#L124-L131) scans from the newest entry. The [Adapton step](https://github.com/hazelgrove/hazel/blob/81084cc0e006f96624f411afa1b98a31e926cf62/.browser17/schedule.py#L48-L63) reads its predecessor’s result, which includes the whole context. There is no hash trie or DCG edge for an individual variable lookup in this experiment.

We changed the first integer three times in a chain of 400 definitions. Each edit left its type alone. Each checker pass could stop propagating at the first binding. With several bindings in the first chunk, the loop still ran the next binding. A cache hit there replayed the map writes and built a new step result. The prototype explicitly treats distinct step objects as changed. The next chunk therefore ran too.

We replayed each recorded partition with one change. For a later binding with matching checker arguments, the identical incoming information map and an empty output list in slots mode, the checker reused the saved step object. The existing first-binding cutoff still delivered the edited information to the editor through its separate map update. This rule is specific to the fixed chain and its single edit site.

| K | Schedule | First chunk widths | Visits before | Visits with saved step |
| ---: | ---: | ---: | ---: | ---: |
| 0 | Prefix | 1 + 1 | 2 | 2 |
| 0 | Standing | 1 + 1 | 2 | 2 |
| 1 | Prefix | 2 + 4 | 800 | 6 |
| 1 | Standing | 2 + 4 | 800 | 6 |
| 3 | Prefix | 9 + 27 | 800 | 36 |
| 3 | Standing | 17 + 1 | 401 | 18 |
| 5 | Prefix | 14 + 9 | 800 | 23 |
| 5 | Standing | 9 + 21 | 800 | 30 |

Counts cover both passes per digit edit. Each column repeated exactly for all three edits. Both versions checked two bindings. Every other visit was a cache hit. K sets a threshold on symbol levels. Each schedule drew its own boundaries, so compare the two versions within a row. Only the two initial chunks ran after the change. The viewer below shows the original single-binding configuration.

Pasting `.5`, undoing, redoing and undoing again still checked all 800 positions each time. Both passes matched fresh diagnostics and elaboration throughout. The [counted replays](chunks.json.gz) and [audit](chunks.py) measure work, with no timing claim.

### Can the context tell us which expression to recheck?

We tested this question separately in native OCaml using the [Adapton library pinned by the browser build](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/src/hash_trie.ml). The small checker records the binder and type of each operand, its result type and an error count. Integer addition reports a float operand and still returns integer type. This rule comes from the [arithmetic example](https://github.com/Adapton/adapton-ml/blob/f9d9d5429b8ce5a980d08f63e5b73b3a933924d0/experiments/typecheck.ml#L55-L66). The pilot omits Hazel's parser, elaborator and editor.

Each definition extends either a list or a persistent hash trie. A trie node has a name derived from the definition site and its path. A lookup reads the selected child at each branch and the selected spelling at the leaf. The expression checker has its own memoized call inside the loop. A writer can therefore rerun while the expression it publishes stays cached.

**Changing the type of a distant operand.** In the two-input example, definition 1 changes from integer to float. Definition 2 copies it. Definition 399 adds that copy to an independent integer. The table counts loop positions visited during one repair, including the final expression as position 401. K controls cuts between definitions. D is the number of hash bits used to select a leaf.

| K | List | D0 | D3 | D6 | D9 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 401 | 400 | 87 | 12 | 5 |
| 1 | 401 | 400 | 187 | 25 | 6 |
| 3 | 401 | 401 | 347 | 151 | 34 |
| 5 | 401 | 401 | 397 | 245 | 121 |

The list rechecked all 401 expressions. Every trie configuration rechecked exactly definitions 1, 2 and 399. At K0 and D9, the other two visits were definitions 33 and 226. Their writers ran with cached expression results. At D0 all spellings share a leaf. Projecting the lookup by spelling still saved expression checks, while the writers read the entire leaf. Greater depth also costs space. The empty D9 trie allocates 1,023 cells before the first definition.

**Why renaming can still visit the suffix.** At K0 and D9, renaming the second definition to shadow the first visited 399 positions. A branch stores a count of distinct keys. Shadowing changed that count at the root, which every subsequent writer read. Keeping counts only at the root and leaves still visited 399 positions. A lookup-only version that omitted all branch counts visited 23. It cannot answer a map-size query from the root. In a separate edit that made a missing name visible, the same three layouts visited 399, 32 and 32 positions. These two edits each rechecked only the distant reader in the trie.

**Checks and limits.** The [records](scope.tsv.gz) and [audit](scope.py) cover 1,440 demands including repeated list controls. Each of four programs ran at four K settings, five context choices and three count policies. Each run built once, demanded again without edits and applied four edits. We compared every operand resolution, result type, error count and final visible binding with a fresh backward scan. The tests include replacing a binder with a new identity at the same type, restoring a shadowed name and restoring absence. No clean demand visited a position. We repeated the sweep with identical records.

The client writes one trie version per definition and one result cell per expression. Input edits replace a fixed slot. Counts exclude edit submission and validation. This component test establishes which work the graph avoided. Startup, memory, batched publication, arbitrary insertions and end-to-end Hazel crossover remain open.

### Can a lookup wake a distant Hazel step?

Yes, for the two-input program with fixed names. We changed the browser adapter so that a variable lookup in Hazel’s binding checker reads the named Adapton cell for the visible binder. A persistent nine-bit hash trie maps spellings to those handles. The trie paths are ordinary JavaScript objects outside the graph. Each binding cell stores Hazel’s variable entry, including its identity and type. We checked each lookup against Hazel’s list lookup, including the extra scope used to test for recursion.

**A type change now runs three steps per pass.** Pasting `.5` changes the type at definition 1. Definition 2 copies that value into `b0`. The addition at definition 399 reads `b0` and `b198`. In [Prefix](graphs.html#nametrie-0-0) and [Standing](graphs.html#nametrie-1-0), the recorded steps were 1, 2 and 399. Moving the addition to [definition 199](graphs.html#neartrie-0-0) moved the dependency and the third evaluation with it. The driver supplied no reader position to the repair algorithm. In the [earlier direct call](graphs.html#twoinputs-1-0), the driver supplied that position and the distant DCG step stayed idle.

A separate control shows why both changes matter. Checking cached reads through the trie while publishing the full context at every step still visited 400 positions per pass, even though only three binding checks ran. The selective version keeps the original spine output stable. It sends updated entries through binding cells and applies changed information-map writes separately to the editor answer. A reawakened reader sees the new bindings overlaid on its saved context.

**Validation and limits.** Each of the three [captured sessions](lookup.json) used three digit edits, a paste, undo, redo and undo. Digit edits evaluated step 1 alone in each pass. The four type transitions repeated the three-step path. Diagnostics and elaboration matched a fresh check in both passes after every edit. [Trace checks](graphs.py) verify the actual edges and evaluation order. The observations cover this generated flat program with unique, fixed binder names, one binding per chunk and edits to the first literal. The browser adapter does not yet track renames, missing-name dependencies or edits to multiple sites. The saved intermediate contexts have not been validated for other editor consumers. Lookup comparisons ran inside the experiment, so these runs establish no speedup.

### Does selective repair repay startup in the browser?

We replayed the same two-input program in the instrumented Hazel editor. The visible editor always ran DefStatics. For the two checks inside the hidden `answer`, we used nested DefStatics, Prefix with the context trie, or Standing with the same trie. In the first order we ran these methods left to right. We reversed that order in the second run. Each session started in a new browser context. This comparison uses the local prototypes on one laptop.

We pasted 400 definitions, appended the digits 2, 3 and 4 to the first integer, pasted `.5`, then used undo, redo and undo. The three digit edits kept the type. The four remaining edits changed it. Every type transition rechecked three bindings in each pass with every method. DefStatics visited the whole sequence. The [trie replay](graphs.html#nametrie-0-0) shows how the distant addition ran without visiting the intervening steps.

**Time inside the hidden answer.** Each measurement sums both passes in milliseconds. Paste is the initial cost. Digit and type are the mean costs per edit in their respective groups. Edits sums all seven updates. Total includes the paste. Lead gives the first edit after which the cumulative cost stayed strictly below DefStatics through the end of that run. A lead at zero starts on the paste.

| Order | Method | Paste | Digit | Type | Edits | Total | Lead |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | DefStatics | 75.1 | 9.4 | 19.0 | 104.2 | 179.3 | — |
| 1 | Prefix | 113.1 | 2.7 | 2.1 | 16.6 | 129.7 | 4 |
| 1 | Standing | 109.9 | 2.3 | 2.4 | 16.4 | 126.3 | 4 |
| 2 | Standing | 109.7 | 3.0 | 2.1 | 17.5 | 127.2 | 5 |
| 2 | Prefix | 151.2 | 2.4 | 2.1 | 15.6 | 166.8 | 7 |
| 2 | DefStatics | 65.1 | 8.7 | 19.5 | 104.2 | 169.3 | — |

**Time until the editor refreshed.** The same calculation now runs from keydown through the frame recorded after the result refresh. This includes paste handling, syntax preparation, the visible editor, the hidden checks, debounce and rendering. Application launch, cursor positioning and pauses between actions are excluded. Totals are sums of those waits.

| Order | Method | Paste | Digit | Type | Edits | Total | Lead |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | DefStatics | 10,129.8 | 348.6 | 329.3 | 2,363.0 | 12,492.8 | — |
| 1 | Prefix | 10,194.1 | 346.3 | 321.8 | 2,326.0 | 12,520.1 | none |
| 1 | Standing | 10,833.2 | 339.9 | 326.9 | 2,327.4 | 13,160.6 | none |
| 2 | Standing | 10,690.1 | 345.1 | 323.8 | 2,330.6 | 13,020.7 | none |
| 2 | Prefix | 14,248.0 | 334.1 | 317.0 | 2,270.1 | 16,518.1 | none |
| 2 | DefStatics | 9,943.3 | 334.7 | 327.4 | 2,314.0 | 12,257.3 | — |

**The two measurements give different answers.** The trie saved 86.7–88.6 ms of hidden checking over seven edits. With paste included, Standing pulled ahead inside the checker at edit 4 in the first order and edit 5 in the second. Prefix pulled ahead at edits 4 and 7. The second Prefix run led for only the final observation, by 2.5 ms.

At the frame, Prefix saved 37 and 44 ms over the seven updates. Standing saved 36 ms in one order and cost 17 ms more in the other. Neither schedule recovered its initial wait within the trace. In the slowest session, the second Prefix paste took 14.25 s. The first 13.59 s elapsed before the editor recorded the edit. We retained that session. The data cannot attribute the startup difference to the trie.

[Session records](browser-cost.json.gz) · [Audit and cumulative calculations](browser_cost.py)

We used the [pinned session build](https://github.com/hazelgrove/hazel/actions/runs/52132792769), Playwright 1.55 and Chromium 140 on AC power. Both trie schedules used one binding per chunk and nine routing bits. Timing runs disabled graph capture, the list lookup oracle and fresh result comparisons. Shared profiling hooks remained active. A separate validation session per method checked both passes against fresh diagnostics and elaboration after each edit. All sessions checked the program text after each action. The original post-run script applied a trie counter assertion to DefStatics. We restricted that assertion to the trie schedules and revalidated all nine saved sessions. The timed code and observations were unchanged. The two orders share a browser process. They show sensitivity to run order and variation between sessions. They cannot establish a typical user wait or a general crossover.

### What happens over a longer editing session?

We extended the seven-edit trace by twelve more redo and undo pairs at the same literal. This gives 31 completed edits, including 28 type transitions. The first three digits preserve the type. This is a test of repeating a known change in an open editor. It samples very little of the variation in ordinary typing. The editor always finished refreshing before the next action.

**Wait for a refreshed frame, in milliseconds.** Each row is one browser session. Edits excludes the initial paste. Total includes it. Lead uses the same sustained criterion as the shorter study. Order 1 starts with DefStatics. Order 2 ends with it.

| Order | Method | Paste | Edits | Total | Lead |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | DefStatics | 10,209 | 9,819 | 20,028 | — |
| 1 | Prefix | 10,230 | 9,334 | 19,564 | 2 |
| 1 | Standing | 10,604 | 9,404 | 20,008 | 30 |
| 2 | Standing | 10,447 | 9,352 | 19,799 | 12 |
| 2 | Prefix | 10,416 | 9,359 | 19,775 | 10 |
| 2 | DefStatics | 10,306 | 9,823 | 20,128 | — |

![Cumulative milliseconds saved against nested DefStatics including the initial paste in each order.](session-cost.svg)

Prefix finished 465 and 353 ms ahead of DefStatics. Standing finished 20 and 330 ms ahead. The lead began at different edits in each order. Standing took until edit 30 in the first run. A 20 ms margin on a 20 second session is too small to rank implementations reliably. Each trace here started with a new paste. Extending the earlier seven-edit *sequence* did not preserve its original startup costs.

**An already open program.** Removing the paste from these same recordings makes the two orders look more alike. Over all 31 edits Prefix saved 485 and 463 ms, and Standing saved 415 and 471 ms. These are sums of the observed waits. A reader who pauses for a check after each edit would experience small savings on many separate occasions.

![Cumulative milliseconds saved against nested DefStatics for edits only in each order.](warm-cost.svg)

**Where the wait went.** These means cover the 28 type changes in each session. Edit runs from keydown to the editor history marker. Wait runs from there until the hidden check starts. Inside sums both passes inside `answer`. Wrapper covers the rest of the hidden cell calculation. Visible is the visible cell calculation. Frame runs from the refresh notification to the second animation-frame callback. Total includes the small gaps between cells and refresh. The trace records callbacks rather than a physical screen update.

| Order | Method | Edit | Wait | Inside | Wrapper | Visible | Frame | Total |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | DefStatics | 10.7 | 234.4 | 16.7 | 8.2 | 9.2 | 33.4 | 312.6 |
| 1 | Prefix | 8.3 | 234.7 | 1.9 | 14.2 | 10.1 | 27.1 | 296.4 |
| 1 | Standing | 9.2 | 234.7 | 1.8 | 13.9 | 10.1 | 29.5 | 299.3 |
| 2 | Standing | 9.9 | 234.6 | 1.8 | 13.6 | 10.0 | 28.1 | 297.9 |
| 2 | Prefix | 10.1 | 234.5 | 1.8 | 13.4 | 10.2 | 27.9 | 297.9 |
| 2 | DefStatics | 10.0 | 234.6 | 18.7 | 8.7 | 10.3 | 31.5 | 313.7 |

The interval before checking accounted for roughly three quarters of the wait. A separate [timer probe](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/web/util/StaticsTiming.re#L100-L150) recorded a 225 ms delay request on each of the seven edits. The remaining interval includes scheduling and frame work. Within the hidden cell the trie saved about 15–17 ms per type change inside `answer`. The surrounding work cost about 5–6 ms more.

**Why did the initial paste take seconds?** In a separate Nested DefStatics probe we selected all the existing text and pasted. Hazel’s [boundary check](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/zipper/Parser.re#L221-L244) reported a possible merge with a neighboring token. The editor took the [character-by-character path](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/zipper/Parser.re#L63-L84). It spent 13.08 seconds there before finishing the paste.

We repeated the probe with the same clipboard contents, first pressing Backspace on the selection and waiting for the empty editor. The fast parser accepted the paste. The history marker arrived 73 ms after paste keydown. Both routes produced identical source text and the same diagnostics on the subsequent edits. These probes overlapped validation and excluded the preliminary deletion and pause. They identify different parser paths. They do not measure a controlled speedup.

[Action records](extended.json.gz) · [Checks and prefix calculations](extended.py)

### Can a paste replace the selection in one undo step?

We selected the entire 60-character starter program and pasted 400 definitions (7,964 characters). **Original** checked for a token merge while the selected text was still present. **Selected** ran the [same boundary check](https://github.com/hazelgrove/hazel/blob/6103a927accab1f916c0cec6c743e875be6dda06/src/haz3lcore/zipper/Parser.re#L17-L36) on a copy of the editor state with the selection removed. The actual paste remained a single edit. The original took the character-by-character path in every pair. The modified browser bundle used the linear parser each time.

We ran four pairs on the loaner on AC power with the balanced profile, alternating which version ran first. Each sample used a fresh headless Chromium 140 process, the same instrumented release bundle and nested DefStatics. Times below are milliseconds from paste keydown. Finish ends when the synchronous paste handler finishes its history update. Refresh includes the typing delay, checking and the second animation-frame callback. Browser startup, clipboard preparation, undo and redo are outside both intervals.

| Pair | First | Original finish | Original refresh | Selected finish | Selected refresh |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Original | 10,381.9 | 10,832.0 | 79.7 | 543.4 |
| 2 | Selected | 9,230.2 | 9,687.7 | 73.4 | 521.7 |
| 3 | Original | 9,554.1 | 10,239.8 | 83.0 | 555.5 |
| 4 | Selected | 9,550.5 | 10,119.0 | 78.8 | 649.6 |

Median refresh time fell from 10.18 seconds to 0.55 seconds. The median of the four original-to-selected refresh ratios was **18.5×**. Each paste reproduced the full expected program. One undo restored the starter text and one redo restored the paste. Diagnostic counts matched across all eight runs. This measures whole-program replacement in the pinned build. Replacing part of a token can still require the slower path.

[Eight paste records](paste.json) · [Verify both comparisons](replacement.py)

### Which edits benefit from the hybrid checker?

We returned to the [31-edit recordings](extended.json.gz) and excluded each session’s initial paste. The visible editor used DefStatics throughout. Only the checker inside the hidden answer varied. These are sums of keydown-to-refresh times in milliseconds for each group of edits. The two orders reverse the sequence of checkers.

| Order | Hidden checker | Three digit edits | 28 type changes |
| ---: | ---: | ---: | ---: |
| 1 | DefStatics | 1,066.2 | 8,752.5 |
| 1 | Prefix | 1,035.5 | 8,298.2 |
| 1 | Standing | 1,024.9 | 8,379.3 |
| 2 | DefStatics | 1,039.7 | 8,782.9 |
| 2 | Prefix | 1,017.0 | 8,342.4 |
| 2 | Standing | 1,009.8 | 8,341.9 |

Across the 28 type changes, Prefix saved about 454 and 441 ms against nested DefStatics. Standing saved about 373 and 441 ms. Standing finished the three digit edits first in both orders, but its lead over Prefix was only 11 and 7 ms in total. With two orders and a single repeated edit pattern, we cannot pick a general winner. Both schedules reduced the wait for type changes in an already open program. The separate paste experiment used DefStatics alone. To measure when each schedule recovers its setup cost, we need to replay the entire session with the faster parser.

We repeated all actions separately for validation with each method. Both passes matched fresh diagnostics and elaboration after every edit. All runs verified the text and final diagnostic counts. The same build, browser and comparison rules apply as in the shorter study. The validation run and the extra probes contribute no times to the tables.

### When does the hybrid checker pull ahead with faster paste?

We reran the complete 400-definition trace with the selection removed from the parser’s boundary check. All three methods used the linear parser for the initial paste. The visible editor kept DefStatics. We changed only the method used for the two passes inside the hidden answer. Each order ran three fresh editor sessions in one shared browser process on AC power. Order 1 ran DefStatics, Prefix and Standing. Order 2 reversed them.

**Read the table in milliseconds.** Paste covers replacement of the starter program. Edits sums the 31 later waits. Total adds both before rounding. Median describes a single later edit. Each wait starts at keydown and ends at the second animation frame after refresh. We excluded the pauses between actions. First gives the first edit with a strictly lower cumulative wait than DefStatics in the same order. Sustained gives the first such point that holds through edit 31. Zero means the paste alone. Saved is the final difference from DefStatics.

| Order | Hidden checker | Paste | Edits | Total | Median | First | Sustained | Saved |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | DefStatics | 529 | 9,739 | 10,267 | 308.8 | — | — | — |
| 1 | Prefix | 568 | 9,322 | 9,890 | 291.7 | 8 | 8 | +377.3 |
| 1 | Standing | 550 | 9,262 | 9,812 | 291.0 | 2 | 6 | +455.1 |
| 2 | Standing | 549 | 9,304 | 9,853 | 293.6 | 4 | 4 | +397.7 |
| 2 | Prefix | 591 | 9,384 | 9,975 | 297.9 | 13 | 13 | +276.0 |
| 2 | DefStatics | 504 | 9,747 | 10,251 | 308.7 | — | — | — |

![Cumulative milliseconds saved with linear paste, including all edits through the current point.](hybrid-cost.svg)

Standing finished first in both orders, saving 455 and 398 ms over DefStatics. It briefly led by just 0.2 ms after the second digit in order 1, fell behind on the next digit and stayed ahead from edit 6. In order 2 it stayed ahead from edit 4. Prefix saved 377 and 276 ms, with sustained leads from edits 8 and 13. Both schedules recovered their initial cost in each order. Two observations per method give little evidence about how often Standing would win on another run.

The timing sessions verified program text and diagnostic counts. Three additional sessions replayed the same edits with fresh diagnostic and elaboration checks for each hidden pass. Those sessions contribute no timings. The comparison covers repeated changes at one location in one program. It leaves open how the schedules behave when edits move between definitions.

[Session records](hybrid.json.gz) · [Recompute strict leads](hybrid.py) · [Shared replay checks](extended.py)

### Inside the demanded computation graph

[Open the interactive 3D replays](graphs.html). Pick a test, a schedule and an edit. Every point is a node in the browser’s Adapton store. An edge records a read, a write or a demand. Drag to rotate, zoom to separate adjacent nodes and step through the events to see which computations ran.

**The demand tree and the dependency chain serve different purposes.** Prefix uses the levels of the step names to split each range around a pivot. It recursively demands the left range, the pivot step and the right range. The tree can be uneven. Standing instead keeps the steps active and processes pending steps in order. Both use one definition per chunk here. Under either schedule, each step can still read the preceding step’s output. A tree above that chain does not shorten a change that propagates through every output.

Try these comparisons with the same 400 definitions.

- [Nested Prefix](graphs.html#precision-0-0) and [nested Standing](graphs.html#precision-1-0). Paste `.5` and both evaluate 400 steps in each pass. Prefix has 3,204 nodes and 3,998 live edges. Standing has 2,404 nodes and 2,400 edges. The two bands in each replay are separate passes through the hidden binding. No recorded edge links them.
- [Last use](graphs.html#experiment-0-0). The graph still contains the whole chain. Only four steps per pass run because later definitions cannot observe the changed type. [Move the last use](graphs.html#later_case-0-0) and the affected prefix grows to twelve.
- [Walk to the reader](graphs.html#sparse-0-0), then [jump to it](graphs.html#sparse-1-0). In the jump, the second step calls the distant checker directly. The checker visits three definitions per pass, but only two DCG steps execute. The direct call creates no demand edge. Likewise the [rename scan](graphs.html#discovery-0-0) runs outside the DCG.

The viewer covers 141 edits from 37 fresh instrumented sessions, separate from the timing runs. We enumerated the runtime store and live edges after each selected edit. Animation replays writes, dirty marks and evaluations in recorded order on that layout. We retained all nodes, including isolated ones, and shared identical snapshots in the export. [Check the traces](graphs.py) against the recorded store counts and the expected edges for each schedule. The viewer uses one representative size per benchmark family. DefStatics on its own has no Adapton graph.

### Where could Adapton help Hazel?

The [cell comparison](#does-the-cell-comparison-repeat-on-a-laptop) and the [browser crossover test](#does-selective-repair-repay-startup-in-the-browser) support keeping DefStatics in the visible editor while testing selective repair inside hidden checks. Compare nested DefStatics with an Adapton demand for each active consumer. Supply both with the same name-resolution information and require the same diagnostics, including unused-variable warnings.

To test the value of demand, vary how many hidden tests are open, close some and reopen them after edits. Count how often the same definition is checked under equivalent incoming contexts. Measure memory kept alive, time to resume a test and time to the next frame. Sharing is safe only when the relevant inputs agree. If DefStatics with the same dependency information matches those results with less retained state, the simpler implementation would be preferable.

### Where could this fail?

The experiments keep binding order fixed. The context trie records readers during checking, while the rename experiments update name resolution during the edit. The nested adapter targets this chain. We checked diagnostics and elaboration, and did not compare every intermediate editor map. Reusing the finished result can leave intermediate maps out of date. Insertion, removal of a definition and edits that revisit those maps need independent checks. The first edit after a cursor jump can still compare bodies structurally. These measurements establish no constant-time bound.

</details>

## Related work

Hazel’s [Modular Editors](https://github.com/hazelgrove/hazel/pull/2469) supply the DefStatics baseline. The [cell interface](https://github.com/hazelgrove/hazel/pull/3580) illustrates how the same program can appear in different contexts. [Adapton](https://adapton.org/) supplies demand-driven reuse. [Report 036](https://adapton.github.io/adapton-reports/036/) studies keeping a demand active across edits. Here the editor also has to prepare syntax, maintain hidden tests and display diagnostics. Those costs can change which implementation reaches the frame first.

## Reproduction and implementation notes

Read the [measurement protocol](MEASUREMENT.md) before extending these comparisons. Start with the [agent reproduction guide](REPRODUCE.md) and [experiment kit](experiments-037.tar.gz). The kit contains the pinned session bundle, browser drivers, recorded partition inputs, native client and checksums. Run `python3 reproduce.py verify` after extracting it, then follow the setup and smoke-test instructions. Run `python3 reproduce.py four-way --tag compare` for the main comparison, including both shared variants and the warning probes. The historical workflows below describe how the original artifacts were produced.

### How the parser keeps the body

The [focused driver](https://github.com/hazelgrove/hazel/blob/8c6cd82f91a147a3745b8bff45bb2c813a0c83e3/.browser17/cost37.py) instruments Hazel’s compiled JavaScript. After checking the outermost let frame, empty left side and shared right siblings, it runs this code.

```javascript
var focus=[0,z[1],[0,z[2][1],0],z[3],z[4]];
var rhs=Sc(focus,5)[1],root=old.term;
if(rhs[1][0]!==root[1][2][1][0])return b7F(editor);
var value=[0,[16,root[1][1],rhs,root[1][3]],root[2]];
```

> The new focus has no parents. A changed expression constructor sends Hazel back to the full parser. Otherwise the new let points at the saved body, `root[1][3]`.

### Nested timings

These are the [controlled replay](nested.json) results for the unmodified schedules. Each entry gives **time inside `answer` / total checking / frame** in ms. Each mean covers six digit edits or eight type changes across the two orders. The intervals overlap.

| Definitions | Type of a0 | Whole expression | Nested DefStatics* | Prefix | Standing |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 400 | Same | 33.7 / 44.4 / 367 | 5.3 / 16.0 / 342 | 1.3 / 11.9 / 337 | 1.0 / 11.6 / 335 |
| 400 | Changed | 37.1 / 49.4 / 1,014 | 5.2 / 16.3 / 892 | 147.1 / 160.0 / 1,035 | 148.9 / 160.0 / 1,019 |
| 1,000 | Same | 154.3 / 179.2 / 540 | 11.8 / 41.9 / 470 | 2.2 / 27.6 / 419 | 2.1 / 27.3 / 429 |
| 1,000 | Changed | 147.4 / 169.8 / 512 | 13.0 / 36.8 / 383 | 919.7 / 947.4 / 1,305 | 899.1 / 926.6 / 1,279 |

### Returning the nested result

DefStatics analyzes each definition with a temporary hole for its body. The [nested driver](https://github.com/hazelgrove/hazel/blob/d953a1abeb2a383742869804e91ff1b54dd2fd39/.browser17/cost37.py) returns the final expression’s type to the enclosing binding. Here is the essential step with descriptive names.

```javascript
const info = rootInfo.slice()
info[6] = terminalInfo[6]
info[5] = expected
info[13] = RP(context, expected, info[6])
```

> The wrapper needs the type of the whole chain. The first item alone describes a let whose body was a hole. This adapter is specific to the generated chains.

### Runs and checks

Use the [session build](https://github.com/hazelgrove/hazel/actions/runs/52132792769) and [workflow](https://github.com/hazelgrove/hazel/blob/8c6cd82f91a147a3745b8bff45bb2c813a0c83e3/.github/workflows/measure-undo.yml) with each pinned driver below. The workflow serves the js_of_ocaml bundle locally and runs `.pw/bin/python -u .browser17/cost37.py` with Playwright 1.55.0 and Chrome on GitHub-hosted Linux. The 2,500-definition job used Chrome 159.0.8154.58 on Ubuntu 26.04.

| Experiment | Driver | Actions run | Samples |
| --- | --- | --- | --- |
| Small chains | [58643942](https://github.com/hazelgrove/hazel/blob/5864394269b44f0fa28bc23e4a778fd5b84ff749/.browser17/cost37.py) | [52181300515](https://github.com/hazelgrove/hazel/actions/runs/52181300515) | [focused.json](focused.json) |
| Main | [8c6cd82f](https://github.com/hazelgrove/hazel/blob/8c6cd82f91a147a3745b8bff45bb2c813a0c83e3/.browser17/cost37.py) | [52181905681](https://github.com/hazelgrove/hazel/actions/runs/52181905681) | [focused.json](focused.json) |
| Matched | [7b0ec532](https://github.com/hazelgrove/hazel/blob/7b0ec5322af4ab3e17db50fe6895b830bc0606a4/.browser17/cost37.py) | [52182191836](https://github.com/hazelgrove/hazel/actions/runs/52182191836) | [matched.json](matched.json) |
| Extended | [a0e9ac69](https://github.com/hazelgrove/hazel/blob/a0e9ac696ddd6b58eee2e81fe3ff298980205a19/.browser17/cost37.py) | [52181976444](https://github.com/hazelgrove/hazel/actions/runs/52181976444) | [focused.json](focused.json) |
| Phases | [865f5150](https://github.com/hazelgrove/hazel/blob/865f515029f198c3878fff85a40f261aa8510d92/.browser17/cost37.py) | [52185891384](https://github.com/hazelgrove/hazel/actions/runs/52185891384) | [phases.json](phases.json) |
| Nested | [d953a1ab](https://github.com/hazelgrove/hazel/blob/d953a1abeb2a383742869804e91ff1b54dd2fd39/.browser17/cost37.py) | [52190026283](https://github.com/hazelgrove/hazel/actions/runs/52190026283) | [nested.json](nested.json) |
| Cells | [bec24fe2](https://github.com/hazelgrove/hazel/blob/bec24fe26f2838c3482a51f7fcac3802726fa101/.browser17/cost37.py) | [52186320229](https://github.com/hazelgrove/hazel/actions/runs/52186320229) | [cells.json](cells.json) |

The [nested workflow](https://github.com/hazelgrove/hazel/blob/d953a1abeb2a383742869804e91ff1b54dd2fd39/.github/workflows/measure-undo.yml) runs Original, Ordinary, Standing and Nested DefStatics on one runner and the reverse on another at each size. All sessions include after-frame audits. Each order runs once, so machine effects and order effects are confounded. The [development pilot](https://github.com/hazelgrove/hazel/actions/runs/52189752350) used the edit category to limit the shortcut. The reported driver lets the scope comparison decide on every edit. One extra parse request arrived after we read the counter and before the audit. We included its successful check.

The small-chain and main jobs cover 400–1,000 and 1,500–2,500 definitions respectively. Those jobs and the matched comparison audit first, then reverse the order for timing, running ordinary DefStatics first and focused Standing last. The phase job runs Standing, DefStatics with the redundant parse skipped, then DefStatics. The cell job runs both Standing, Standing only in the hidden cell, Standing only in the visible cell, then both DefStatics with stable and original wrapper IDs. Each uses one audited pass. These earlier comparisons have no independent repeats or confidence intervals. The main and matched JSON files include individual samples. History pools four undo and redo actions separately from forward edits.

We check source hashes, key sequences, action kinds and diagnostic counts across sessions. Three actions in the matched run at 2,000 definitions refreshed twice, all at the end of the program. Counts agreed. We retained all measured time. Unpack one artifact per size into its own directory. From this report directory, run the following commands with Python 3 and Pandoc.

```bash
python3 focused.py test*/ > focused.json
python3 focused.py match*/ > matched.json
python3 phases.py why*/ > phases.json
python3 cells.py swap*/ > cells.json
python3 nested.py sessions-chain*-forward/ sessions-chain*-reverse/ > nested.json
python3 render.py
```

Name the directories `testN` for the main and extended runs, `matchN` for matched inputs, `whyN` for phases and `swapN` for cells, replacing N with the size. [Focused checks](focused.py) · [Phase checks](phases.py) · [Cell checks](cells.py) · [Nested checks](nested.py). Keep the artifact names for the nested directories.

### Local replay

The laptop ran Ubuntu 24.04 on an Intel Core i7-1165G7 with 16 GB of RAM and AC power. We used Playwright 1.55.0 with its Chromium 140.0.7339.16 headless shell. The [Cells driver](https://github.com/hazelgrove/hazel/blob/bec24fe26f2838c3482a51f7fcac3802726fa101/.browser17/cost37.py) selects that browser when Google Chrome is absent from PATH. We used the same build, policy order and audits as the hosted cell experiment. All five sessions agreed on source hashes and diagnostic counts across 12 actions, including the invalid edit and its undo. All 48 cell comparisons and 165 focused parse checks passed. We keep the measurements separate from the hosted series.

From a clean directory with Python, GitHub CLI and Playwright's Linux system dependencies available, cache the following inputs once. The build artifact may expire.

```bash
rev=bec24fe26f2838c3482a51f7fcac3802726fa101
gh run download 52132792769 -R hazelgrove/hazel -n session-build
echo '4a81c95e1027288f0b75c9fe6f4d1637498ffd25d6f16afab591aac1fc04f9cf  bundle.tgz' | sha256sum -c -
for file in measure.py cost37.py; do
  gh api "repos/hazelgrove/hazel/contents/.browser17/$file?ref=$rev" \
    -H 'Accept: application/vnd.github.raw+json' > "$file"
done
python3 -m venv .pw
.pw/bin/pip install playwright==1.55.0
.pw/bin/playwright install chromium --only-shell
```

For each run use a fresh directory because the driver instruments the JavaScript in place. Set `report` to the absolute path of this report directory. The server listens only on the loopback address.

```bash
(
  set -e
  mkdir swap400 swap400/site
  cd swap400
  tar xzf ../bundle.tgz -C site
  python3 -m http.server 8123 --bind 127.0.0.1 --directory site >serve.log 2>&1 &
  server=$!
  trap 'kill "$server"' EXIT
  sleep 1
  kill -0 "$server"
  GAP=65 CASE=chain400 ../.pw/bin/python -u ../cost37.py >browser.log
  python3 "$report/cells.py" . >local-cells.json
)
```

To check the published means without running Hazel, decompress [the recorded rows](local-rows.jsonl.gz) into `swap400/rows.jsonl` and run `python3 cells.py swap400` from the report directory.

### Last-use replay

This local diagnostic adapts the [nested driver](https://github.com/hazelgrove/hazel/blob/d953a1abeb2a383742869804e91ff1b54dd2fd39/.browser17/cost37.py). Use its session build and `chain400` with `GAP=65`. Run Prefix, Standing and NestedDS in that order, then in reverse in a fresh browser. Keep the driver’s suffix, two passes, type assertions and checks of the fully elaborated cells. Only the Adapton modes use the new rule.

Before the paste, number the generated bindings from zero. Scan each right-hand side for its earlier `aN` and `bN` names. Record the greatest reader index for each binder, including the final expression at index 400. Use the defining index for an unused name. This preparation is outside the measured edits and relies on unique names and unchanged reads. The following pseudocode describes the change to the binding loop.

```javascript
let through = -1
for (const i of repairedPrefix) {
  collectMapEdits(previous[i], current[i])
  if (!sameType(previous[i], current[i]))
    through = Math.max(through, lastRead[i])
  if (i >= through && i < finalBinding && guardsHold(i)) {
    patchSavedMapsWithAllCollectedEdits()
    return previousStepOutput(i)
  }
}
```

> A changed type moves the stopping point to its last reader. At that reader, a new type change can move it farther. The final expression can force a full repair.

The local patch requires consecutive steps starting at zero, both operation logs at each step and the expected chain length. It retains the seed, expected input and binder checks. At step zero it also requires the original scope comparison. At later steps it compares the exported type of each repaired binding and uses the last-reader test in place of whole-context equality. It removes the previous entries and applies the new entries to both saved maps. The unchanged-body and expected-type checks still guard reuse of the finished answer.

Run `python3 last_use.py` to [check the saved samples](last_use.py), or supply the two `rows.jsonl` files in run order. All 84 cell comparisons and 216 focused parse checks passed. We retained 2 additional refreshes. For the [later-read check](later-read.jsonl.gz), change just the indicated right-hand side in the generator before computing the last uses. Run Prefix then Standing. The audit checks the 14 additional actions separately, including all 28 cell comparisons and 72 focused parse checks. We exclude those actions from the timing table.

The modified driver is staged locally in a Hazel checkout. Its SHA-256 digest for the original chain is `e53a6e9318b702d39cc9b3a457151ed4f7e50547c768d2e7575d262c551befff`. The linked upstream driver implements the whole-environment control.

### Sparse replay

The [nested driver](https://github.com/hazelgrove/hazel/blob/d953a1abeb2a383742869804e91ff1b54dd2fd39/.browser17/cost37.py) supplies the browser workload and reference checks. This local experiment extends the last-use patch. In the [chain generator](https://github.com/hazelgrove/hazel/blob/d953a1abeb2a383742869804e91ff1b54dd2fd39/.browser17/measure.py), replace `b1 = a1 + b0` with `b1 = a1` and replace the last constant `a199 = 1` or `a499 = 1` with `a199 = b0 + 1` or `a499 = b0 + 1`. Use the same seven edits, browser, gap and session build as in the last-use replay.

Before loading the editor, record each binding’s readers and each expression’s inputs. Allow a jump only when the binding has one later reader beyond the next position and the reader’s only variable input is this binding. Here the reader can run in the context just after `b0` because it needs no names from the gap. The following sketch shows the extra work before the ordinary stopping test.

```javascript
if (reader === through && reader > current + 1 && sameSeed) {
  const result = checkBinding(savedReaderSyntax, currentScope, currentMap)
  requireSameExportedType(result, savedReader)
  collectMapEdits(savedReader, result)
  rememberWrites(reader, result)
  through = current
}
```

> The prototype stops the experiment on missing reader state, incomplete map edits or a changed reader export. A general implementation would need a fallback. It would also need to maintain the index across changes to references and binding identity. Index construction and initial loading are outside the edit timings.

At 400 definitions the order was Prefix walk, Prefix jump, Nested DefStatics, Standing jump and Standing walk. At 1,000 the order was reversed. This leaves order and size confounded. The experimental driver is staged locally in Hazel with SHA-256 `c7115040a68162ccb3ebc32fde73c2b4e2fce9652a1dadf91cd3f2d1ec059940`. Both Adapton paths recorded the zero-based positions on every pass, including the direct call. The cost of recording those positions is included in the times.

Run `python3 sparse.py` to [audit](sparse.py) the [recorded rows](sparse.jsonl.gz). Check both passes, including positions and evaluation counts for Adapton and visits and reanalysis counts for DefStatics. All 140 cell comparisons and 340 focused parse checks passed. Each action refreshed once.

### Two-input replay

Use the [sparse replay](#sparse-replay) with `a199 = b0 + b198` or `a499 = b0 + b498`. The changed binding must have a single distant reader whose other operand comes from the intervening chain. The index checks both inputs before enabling the jump. Only the context used to check the distant addition changes in the following sketch.

```javascript
let scope = savedReader.incomingScope
for (const binding of repairedPrefix) {
  scope = bindPattern(scope, binding.originalPattern, binding.currentType)
}
const result = checkBinding(savedReaderSyntax, scope, currentMap)
```

> The updated context is temporary. No intervening binding changes, and all binding names are unique.

The [data](two-inputs.jsonl.gz) begin with two 400-definition Prefix jump sessions. The first uses the prefix context alone and the second uses the saved reader context unchanged. The [audit](two_inputs.py) requires the specific diagnostic differences shown above and checks both controls against the successful Prefix jump session. The ten measured sessions follow in the same order as the single-input experiment, once per size and method.

Run `python3 two_inputs.py` from the report directory. The measured sessions passed 140 cell comparisons and 340 focused parse checks. The local Hazel driver extends the [nested client](https://github.com/hazelgrove/hazel/blob/d953a1abeb2a383742869804e91ff1b54dd2fd39/.browser17/cost37.py) and has SHA-256 `53795fad66a857e6e6b6da6742aaddd20d9eb5abac1a733515f7fe08fc9b5967`.

### Scheduling replay

This local diagnostic used the same session build, [Cells driver](https://github.com/hazelgrove/hazel/blob/bec24fe26f2838c3482a51f7fcac3802726fa101/.browser17/cost37.py), laptop, browser and actions as the local replay. We changed the outer loop to run only `Prefix-ReuseSlotsCutTailIdentityPartialUserDS` then `Standing-ReuseSlotsCutTailIdentityPartialUserDS` in trial zero, with audits on. We launched a fresh browser for the reverse order. Each session used a new browser context. Prefix selects mode 1 and Standing selects mode 2.

We added two counters to the compiled bundle through the driver. We cleared them before each action and counted calls to the repair callbacks that enter `cTk(t)` and `bRi(c);return x(0)`, respectively. The `dispatch` pair records those counts in that order. We kept this instrumentation in both modes. Each action entered the selected callback once. These counts identify the path taken. They do not measure time inside the scheduler.

[Raw rows in run order](scheduling.jsonl.gz) · [Audit and aggregation](scheduling.py). Run `python3 scheduling.py` from this directory to check the recorded sessions and print their means. With fresh samples, pass the two `rows.jsonl` paths in run order. All 48 hidden-cell comparisons and 132 focused parse checks passed. The four sessions agreed on the source and diagnostic counts after each action.
