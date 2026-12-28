# What should Hazel reuse when you edit a program?

**Adapton implementation notes · Report 037 · Work in progress · Updated 28 December 2026**

[3D graph replays](graphs.html) · [31-edit trace](#what-happens-over-a-longer-editing-session) · [Browser crossover](#does-selective-repair-repay-startup-in-the-browser) · [Setup](#techniques-and-experimental-setup) · [Results](#results) · [Nested comparison](#what-if-every-checker-can-reuse-definitions-inside-the-hidden-tests) · [Last use](#can-we-stop-at-the-last-use) · [Sparse repair](#can-repair-skip-unrelated-definitions) · [Two inputs](#what-if-the-reader-needs-a-binding-inside-the-gap) · [Why the gap?](#why-does-focused-standing-check-an-early-edit-faster-wip) · [Conclusion](#conclusion) · [Reproduction](#reproduction-and-implementation-notes)

## Abstract

Hazel checks a student’s program on its own and inside hidden tests. Keeping unchanged syntax saves preparation work. Inside the tests, the best way to reuse type-checking work depends on the edit. When a literal keeps its type, ordinary Adapton repair and Standing can both reuse the rest of the program. When its type changes, DefStatics can follow the affected names. In a local experiment, tracking the last use of each name let Adapton stop early. Calling a distant reader’s checker directly also let Adapton skip the definitions in between. To do this safely in our examples, it had to combine the changed types with the names visible at the reader. Recording binding reads inside the graph let a distant reader wake on its own. In a short browser replay, this recovered the extra setup cost inside the hidden checker. DefStatics finished the shorter session first. Both trie schedules pulled ahead in longer sessions with repeated type changes. Most of the wait for an update came before checking started.

## Introduction

Suppose a student changes `let a0 = 1` to `let a0 = 12`. Every later sum might have a different value. The type checker has a simpler job. If later definitions still see `a0` as an integer, their typing decisions can stay the same.

There is a catch. The editor sees the definitions individually. The hidden tests see a binding that looks like `let answer = (student program) in …`. Even a tiny edit changes the right-hand side of that binding. Can Hazel keep the unchanged syntax and reuse the checking work **inside** `answer`? What changes if the student adds a decimal point and the sums now expect the wrong type?

## Techniques and experimental setup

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

We exclude opening, pasting and moving the cursor. This study compares incremental repairs in a new editor prototype. It measures neither startup nor a cumulative crossover against fresh checking.

## Results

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

**All 288 cell comparisons and 277 focused parse checks passed** across the preceding experiments. We compared each focused parse with a fresh whole parse, including syntax IDs, and checked the completion source and segment whenever reused. After each audited action we compared Standing with DefStatics on the same assembled term in each cell. This covered ordered diagnostic IDs, node kinds, complete marks and warning payloads, and the full elaborated trees.

At 400 definitions we also appended `x` to `1234` and undid it. Both checkers agreed as the additional errors appeared and cleared. We excluded those actions from the means. These traces produced no warnings. The [later-read check](#can-we-stop-at-the-last-use) below exercises nonempty warnings.

### What if every checker can reuse definitions inside the hidden tests?

This hosted comparison uses whole incoming environments for Adapton. The [local experiment](#can-we-stop-at-the-last-use) changes that stopping rule.

**The answer depends on whether the edit changes a type.** On digit edits, ordinary repair and Standing can both stop at the first definition. When the type changes, nested DefStatics can limit reanalysis to the few definitions that use the changed information.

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

## Discussion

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
| Forward | Nested DefStatics | 11.2 / 22.9 / 342.7 | 8.2 / 19.1 / 773.6 |
| Reverse | Nested DefStatics | 10.1 / 22.3 / 336.4 | 9.5 / 20.5 / 749.6 |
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
| 400 | Nested DefStatics | 20.0 | 33.1 | 333.6 |
| 1,000 | Prefix · walk | 704.2 | 734.4 | 1,077.9 |
| 1,000 | Prefix · jump | 1.6 | 39.1 | 384.3 |
| 1,000 | Standing · walk | 710.1 | 741.8 | 1,092.2 |
| 1,000 | Standing · jump | 1.7 | 40.7 | 388.4 |
| 1,000 | Nested DefStatics | 33.2 | 62.4 | 427.3 |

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
| 400 | Nested DefStatics | 19.3 | 31.4 | 330.3 |
| 1,000 | Prefix · walk | 718.8 | 750.8 | 1,117.2 |
| 1,000 | Prefix · jump | 2.6 | 39.8 | 392.6 |
| 1,000 | Standing · walk | 686.8 | 716.4 | 1,071.8 |
| 1,000 | Standing · jump | 2.5 | 36.0 | 372.0 |
| 1,000 | Nested DefStatics | 33.6 | 61.4 | 417.1 |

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

Across the 28 type changes, Prefix saved about 454 and 441 ms against nested DefStatics. Standing saved about 373 and 441 ms. Standing finished the three digit edits first in both orders, but its lead over Prefix was only 11 and 7 ms in total. With two orders and a single repeated edit pattern, we cannot pick a general winner. Both schedules reduced the wait for type changes in an already open program. The paste experiment used DefStatics alone, so it cannot tell us when either schedule would repay setup with the faster parser.


We repeated all actions separately for validation with each method. Both passes matched fresh diagnostics and elaboration after every edit. All runs verified the text and final diagnostic counts. The same build, browser and comparison rules apply as in the shorter study. The validation run and the extra probes contribute no times to the tables.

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

## Related work

Hazel’s [Modular Editors](https://github.com/hazelgrove/hazel/pull/2469) supply the DefStatics baseline. The [cell interface](https://github.com/hazelgrove/hazel/pull/3580) illustrates how the same program can appear in different contexts. [Adapton](https://adapton.org/) supplies demand-driven reuse. [Report 036](https://adapton.github.io/adapton-reports/036/) studies keeping a demand active across edits. Here the editor also has to prepare syntax, maintain hidden tests and display diagnostics. Those costs can change which implementation reaches the frame first.

## Conclusion

Keep unchanged syntax and expose the definitions inside the student’s program to the hidden checker. For a student typing more digits, ordinary repair and Standing can both reuse the finished body. When a type changes, track where that change can still matter. The last use tells us when repair can stop. A direct link to a reader can also avoid work on the way there. A reader can also keep an unchanged input from the gap if its saved context receives the right updates. A rename can change which binding supplies an input even when both types stay fixed. Comparing the two parsed programs finds the affected reader here. For this flat chain, a name index maintains the resolution across renames. Recording the lookup itself let the graph find the distant reader. That saved time inside the hidden checker. In the editor, repeated type changes eventually repaid setup in the longer runs. The initial paste changed when this happened, and the typing timer still accounted for most of the wait. The next comparison should compare all three hidden checkers with the faster paste path and give each the same name-resolution information.

## Reproduction and implementation notes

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

| Definitions | Type of a0 | Whole expression | Nested DefStatics | Prefix | Standing |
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
