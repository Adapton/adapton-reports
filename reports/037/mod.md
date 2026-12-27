### Where can we compare the browsers?

**DefStatics improved its own branch’s mean forward time by 3.8% and mixed-session CPU by 8.6%.** For the evaluator, dot product and grouping programs we confirmed identical starting source, keys, source hashes and diagnostic counts across branches at every checkpoint. We explicitly enabled compositional checking for both tutorial cells on #2469 and checked that the instrumented path ran. Other auxiliary calls may still use whole checking.

The requested pause was 65 ms. Forward is mean active time per forward action. Mixed and CPU are mean seconds per complete session. The last two columns are median milliseconds per burst. Each dev-based row covers 15 sessions and each Modular Editors row covers 12.

| Build and mode | Forward ms | Mixed s | CPU s | Whole burst ms | Last key ms |
|---|---:|---:|---:|---:|---:|
| dev | 392 | 6.03 | 9.36 | 633 | 325 |
| dev with Adapton 225 | 387 | 4.37 | 8.49 | 631 | 327 |
| dev with Adaptive | 267 | 3.04 | 8.21 | 509 | 210 |
| Modular Editors whole | 427 | 6.59 | 6.48 | 706 | 357 |
| Modular Editors DefStatics | 411 | 6.31 | 5.93 | 664 | 348 |

Adaptive had the shortest waits. DefStatics had the lowest measured CPU per session. **The cross-branch ranking is descriptive.** Builds, runners, instrumentation, parser, editor and scheduler differ. One Chrome process exited during a dev sample and one during Adaptive. Within a branch the controls are more informative. Neither the history shortcut nor adaptive timing requires a change to DefStatics. The decisive experiment would put both checkers behind the same scheduler and editor interface.

### Why the larger inputs are separate

The [larger Modular Editors run](https://github.com/hazelgrove/hazel/actions/runs/52075693449) illustrates the risk of counting unlike work. After correction, the branch reported 170 user errors on ADTs, 108 on polymorphism and 28 on colors, compared with 5, 0 and 0 on dev. The first two even retained a literal question mark before the correction. Within that branch the same input and diagnostic counts matched between policies. DefStatics reduced aggregate active time on the color case from 157.3 to 123.1 seconds across four sessions. This is an error-recovery observation. We exclude these three cases from the cross-branch table.

[Branch build](https://github.com/hazelgrove/hazel/actions/runs/52071310777) · [Successful replay](https://github.com/hazelgrove/hazel/actions/runs/52076383519) · [Driver](https://github.com/hazelgrove/hazel/blob/c21205e500761b268ee180d1ac8f0052ddad2fff/.browser17/modular_sessions.py) · [Cross-check script](matched.py) · [Matched measurements](matched.json) · [Branch measurements](modular.json) · [Larger inputs](modular-stress.json). The initial build produced a usable bundle but its original browser driver failed. The replay fixed instrumentation, editor focus and data collection. Run `python3 matched.py original-rows modular-rows > matched.json` with the original fixed timer run and successful replay. The branch records broader statics intervals than dev. In its JSON, unused delay and definition counters are placeholders. Do not compare those fields across branches.
