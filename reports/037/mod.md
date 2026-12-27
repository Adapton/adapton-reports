### What happens with the same editor and timer?

**DefStatics finished all 12 paired mixed sessions sooner than either alternative.** On the three repository examples, Adapton reduced measured statics work by 20% relative to the whole checker. DefStatics reduced it by 40%. The difference between DefStatics and Adapton was 6.7 ms of statics work and 7.2 ms from last key to diagnostics per forward action.

This comparison uses one release of [Modular Editors 6103a92](https://github.com/hazelgrove/hazel/tree/6103a927accab1f916c0cec6c743e875be6dda06), with three modes selected in fresh Chrome contexts. Each program ran on one runner, rotating the modes over three trials with a requested 65 ms pause. The timer and history implementation are identical. No adaptive delay or validated undo shortcut is active. The Adapton arm uses ordinary named memos around the branch’s value and type binding rules in the whole checker. It leaves body checking and scope completion in Hazel. The DefStatics arm selects the compositional path for both tutorial cells. Auxiliary editor checks remain enabled.

The evaluator, dot product and grouping programs contribute 81 forward actions and nine mixed sessions per arm. The statics column sums intervals around the editor’s statics calculation, including auxiliary calls, then averages over forward actions. This is broader than the earlier Statics.mk timer. Last key is a mean across those same actions. Mixed and CPU are per-session means. Heap is median final JS heap after collection.

| Mode | Statics ms | Last key ms | Mixed s | CPU s | Heap MiB |
|---|---:|---:|---:|---:|---:|
| Whole | 33.17 | 345.81 | 6.50 | 6.28 | 75.66 |
| DefStatics | 19.86 | 330.66 | 6.25 | 5.73 | 75.41 |
| Adapton | 26.55 | 337.82 | 6.37 | 5.88 | 76.84 |

The statics gap was consistent across the three programs. The mixed-session advantage over Adapton was about 2%. The sample is small. One Chrome process exited during an Adapton dot-product action, so CPU can undercount. All arms completed one refresh per burst without intermediate or repeat completions. Across 18 bursts per arm, median first-key to final frame was 687 ms for Whole, 664 ms for DefStatics and 706 ms for Adapton.

| Forward statics by program | Whole ms | DefStatics ms | Adapton ms | Adapton hits / requests |
|---|---:|---:|---:|---:|
| Evaluator | 31.80 | 20.03 | 25.27 | 189 / 216 |
| Dot product | 30.03 | 17.45 | 25.87 | 162 / 189 |
| Grouping | 37.69 | 22.10 | 28.51 | 297 / 336 |
| Generated chain | 15.21 | 9.29 | 14.33 | 2,700 / 2,727 |

**Why can nearly every request hit and still lose?** The separate chain contains 100 definitions. We change the final literal in `b49 + 5`, leaving the definitions untouched. At forced refreshes the Adapton counters recorded 2,700 avoided evaluations out of 2,727 requests. Hazel still walks the enclosing lets, requests the answers and completes each scope. The measurements do not identify which step dominates. A useful next test is to count and time those steps separately, then try retaining a complete prefix result at a stable boundary. Preserve the body-dependent warnings and diagnostics when reusing it.

All 648 recorded actions matched the reference for each program on keystrokes, source hash and both cells’ diagnostic counts. We also checked the compositional path markers and memo counters. This is evidence for these end-of-program edits. It does not validate arbitrary edits or equivalence of the full type maps.

[Chrome jobs and artifacts](https://github.com/hazelgrove/hazel/actions/runs/52116280306) · [Integration](https://github.com/hazelgrove/hazel/blob/092b5393cafc52901b1cc8fec584c6c876a2638b/.browser17/equal.py) · [Driver](https://github.com/hazelgrove/hazel/blob/092b5393cafc52901b1cc8fec584c6c876a2638b/.browser17/matched.py) · [Analysis](compare.py) · [Results by program](equal.json). Unzip each job into its own folder under `rows`, then run `python3 compare.py rows > equal.json`.

### Earlier comparison across branches

**DefStatics improved its own branch’s mean forward time by 3.8% and mixed-session CPU by 8.6%.** For the evaluator, dot product and grouping programs we confirmed identical starting source, keys, source hashes and diagnostic counts across branches at every checkpoint. We explicitly enabled compositional checking for both tutorial cells on #2469 and checked that the instrumented path ran. Other auxiliary calls may still use whole checking.

The requested pause was 65 ms. Forward is mean active time per forward action. Mixed and CPU are mean seconds per complete session. The last two columns are median milliseconds per burst. Each dev-based row covers 15 sessions and each Modular Editors row covers 12.

| Build and mode | Forward ms | Mixed s | CPU s | Whole burst ms | Last key ms |
|---|---:|---:|---:|---:|---:|
| dev | 392 | 6.03 | 9.36 | 633 | 325 |
| dev with Adapton 225 | 387 | 4.37 | 8.49 | 631 | 327 |
| dev with Adaptive | 267 | 3.04 | 8.21 | 509 | 210 |
| Modular Editors whole | 427 | 6.59 | 6.48 | 706 | 357 |
| Modular Editors DefStatics | 411 | 6.31 | 5.93 | 664 | 348 |

Adaptive had the shortest waits. DefStatics had the lowest measured CPU per session. **The cross-branch ranking is descriptive.** Builds, runners, instrumentation, parser, editor and scheduler differ. One Chrome process exited during a dev sample and one during Adaptive. Within a branch the controls are more informative. Neither the history shortcut nor adaptive timing requires a change to DefStatics. The matched comparison above addresses this confound.

### Why the larger inputs are separate

The [larger Modular Editors run](https://github.com/hazelgrove/hazel/actions/runs/52075693449) illustrates the risk of counting unlike work. After correction, the branch reported 170 user errors on ADTs, 108 on polymorphism and 28 on colors, compared with 5, 0 and 0 on dev. The first two even retained a literal question mark before the correction. Within that branch the same input and diagnostic counts matched between policies. DefStatics reduced aggregate active time on the color case from 157.3 to 123.1 seconds across four sessions. This is an error-recovery observation. We exclude these three cases from the cross-branch table.

[Branch build](https://github.com/hazelgrove/hazel/actions/runs/52071310777) · [Successful replay](https://github.com/hazelgrove/hazel/actions/runs/52076383519) · [Driver](https://github.com/hazelgrove/hazel/blob/c21205e500761b268ee180d1ac8f0052ddad2fff/.browser17/modular_sessions.py) · [Cross-check script](matched.py) · [Matched measurements](matched.json) · [Branch measurements](modular.json) · [Larger inputs](modular-stress.json). The initial build produced a usable bundle but its original browser driver failed. The replay fixed instrumentation, editor focus and data collection. Run `python3 matched.py original-rows modular-rows > matched.json` with the original fixed timer run and successful replay. The branch records broader statics intervals than dev. In its JSON, unused delay and definition counters are placeholders. Do not compare those fields across branches.
