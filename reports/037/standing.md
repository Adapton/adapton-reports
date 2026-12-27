The [new replay](https://github.com/hazelgrove/hazel/actions/runs/52071575279) holds the binding analysis fixed. Both schedules read a cell per input. General uses an incremental hash trie at K0 B1. Direct uses a slot for each distinct variable name and assumes fixed scope. Ordinary demand traverses the loop tree. Standing registers the steps in source order, then visits signaled steps on demand. Registration belongs in setup. The editor must rebuild or fall back when the order changes.

The generated cases have 400 definitions. Small sums and larger conditional sums keep an operand error local. A chain lets a type change propagate. At the beginning, middle and end we replace an integer with another integer, restore, replace with a float and restore. This fixed-order workload tests scheduling in isolation. It does not install Standing in the browser.

**Standing helped more at opening than during repair.** On the same engine across six paired comparisons, median setup fell 4.1–10.8% and median full-trace time fell 2.3–9.9%. Only the small General case had a lower median repair total. Its repairs fell from 3.25 to 2.60 ms and won seven of eight paired passes. For large Direct they rose from 3.93 to 5.83 ms, a 48% increase on a small base. That case still opened quickly enough to win all eight full traces. Repeated editing could change the ranking.

These are Node timings for Hazel compiled to JavaScript, in milliseconds. Setup includes the initial check and demand. Repairs sum six changes and six restores. Full includes both. Each column takes its own median across eight timed passes after one validation pass. The last column counts paired repair wins for Standing against ordinary demand with the same representation.

| Program | Checker | Setup | Repairs | Full | Repair wins |
|---|---|---:|---:|---:|---:|
| small | DefStatics | 36.70 | 46.00 | 83.27 | — |
| small | ordinary General | 62.58 | 3.25 | 66.59 | — |
| small | standing General | 57.46 | 2.60 | 60.02 | 7 |
| small | ordinary Direct | 31.55 | 1.25 | 32.78 | — |
| small | standing Direct | 28.15 | 1.28 | 29.83 | 3 |
| large | DefStatics | 243.95 | 97.98 | 344.29 | — |
| large | ordinary General | 160.52 | 6.52 | 169.71 | — |
| large | standing General | 153.95 | 7.70 | 160.06 | 4 |
| large | ordinary Direct | 129.57 | 3.93 | 133.80 | — |
| large | standing Direct | 118.34 | 5.83 | 122.48 | 2 |
| chain | DefStatics | 43.57 | 159.87 | 205.03 | — |
| chain | ordinary General | 66.57 | 76.38 | 143.73 | — |
| chain | standing General | 63.09 | 77.26 | 140.35 | 3 |
| chain | ordinary Direct | 36.47 | 35.23 | 71.77 | — |
| chain | standing Direct | 33.48 | 36.04 | 69.38 | 2 |

The schedules reran identical numbers of analyses at each step. General and Direct each performed 18 analyses over the local repairs and 416 on the chain. Standing can avoid traversal bookkeeping, but cannot eliminate the cascade. In this sample, the choice of binding representation had a larger effect on the chain than the choice of schedule.

**The DefStatics row measures a different output contract.** It maintains a merged map and checks global facts. The Adapton driver validates each local map against whole-program analysis for node types, error status and stale reads, excluding the enclosing let and synthetic hole. DefStatics runs its separate divergence check. Each method passed its checks on the first pass. The Adapton prototypes also get the edited definition index. The times do not establish how fast an editor maintaining all those global facts would be.

The [schedule driver](https://github.com/hazelgrove/hazel/tree/c551775ba924852fc735107f4ed9f7335658ce32/.browser17) adapts [Report 098’s source](https://github.com/hazelgrove/hazel/blob/003843e50c773cb4115891fb9c432ce5127b15d5/test/Test_StaticsAdapton.re) in a disposable [Report 017 checkout](https://github.com/hazelgrove/hazel/tree/47b795d0bcce1444548b96c45b125623852b95eb). It uses Adapton-ML f9d9d54 and DefStatics 6103a92 in separate builds on the same runner. The file named dev.log17 holds the historical harness with the new engine. It is **not** a measurement of today’s dev. Method order rotates within the Adapton build. The sample is small and sensitive to JIT compilation and garbage collection.

Run `python3 schedules.py schedules > schedules.json` on the unzipped schedules artifact. [Per-pass timings](schedules.json) · [Summary code](schedules.py).
