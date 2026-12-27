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
