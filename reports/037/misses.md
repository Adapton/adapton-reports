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

