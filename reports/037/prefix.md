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

@@GAPS@@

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

Even removing every measured memo-dispatch cost could save only a fraction of the roughly 6.5 ms gap on the repository examples. The next useful measurement is to identify the expensive misses by binding and tutorial cell, particularly where the hidden tests wrap a changing implementation. The current profile cannot identify which binding dominates.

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