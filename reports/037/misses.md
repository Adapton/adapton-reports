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

**The early edit dominates.** On the 400-definition chain, Standing spent 54.6 ms checking an edit at the end and 30.5 seconds checking one at the beginning. Ordinary prefix repair took almost the same time in both positions. DefStatics needed 63.0 ms and 51.8 ms respectively. Even the small advantage in final-expression statics disappears by the time the frame arrives.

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

Standing changes scheduling but leaves the accumulated context and map in the dependency chain. For the next experiment, count how many later definitions actually change their exported types and how much time goes into comparing or rebuilding their inputs. Try tracking only the names read by each definition and updating the editor map separately. Require equivalent diagnostics, scopes and elaboration before treating this as a replacement.

[Integration](https://github.com/hazelgrove/hazel/blob/81084cc0e006f96624f411afa1b98a31e926cf62/.browser17/schedule.py) · [Early-edit driver](https://github.com/hazelgrove/hazel/blob/392ea8854ea679d90a2e69a0bd3c394d8d8fec62/.browser17/early.py) · [Validated replay](https://github.com/hazelgrove/hazel/actions/runs/52139483031) · [Session data](hybrid.json) · [Edit-location data](early.json). Run `python3 misses.py hybrid --standing` and `python3 scale.py early --standing` with the corresponding artifacts in separate directories.
