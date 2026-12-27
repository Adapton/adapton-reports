### Does the checker enable the shorter delay?

**The timer alone explains most of the isolated-edit saving.** In a separate four-arm [control run](https://github.com/hazelgrove/hazel/actions/runs/52075762341) the same three programs ran at 65 and 140 ms, with four rotated trials. Each arm includes 24 sessions and 48 bursts. The timer-only arm keeps dev’s checker and history behavior. The combined arm adds both History and Adapton. This experiment cannot separate those two changes from each other.

| Policy | Spaced ms | Whole burst ms | Last key ms | Burst CPU s | Early | Mixed s | Mixed CPU s |
|---|---:|---:|---:|---:|---:|---:|---:|
| dev | 419 | 1547 | 458 | 118.78 | 14 | 224.92 | 287.66 |
| dev + timer | 322 | 1998 | 420 | 164.36 | 114 | 206.53 | 324.54 |
| Adapton 225 | 417 | 1572 | 450 | 118.59 | 16 | 183.07 | 272.67 |
| Adaptive | 323 | 1957 | 423 | 156.97 | 105 | 174.60 | 302.22 |

Compared with Adapton 225, Adaptive saved 4.6% of mixed active time and used 10.8% more mixed CPU. The burst CPU premium was 32.4%. The largest problem was the 140 ms pause, where the combined arm completed 77 early refreshes against 8 for Adapton 225. These runs argue for **keeping the fixed delay as a control and withholding the current adaptive policy from default use**. A useful follow-up would lengthen the delay during sustained bursts and test whether it preserves isolated-edit gains.

The median final post-collection heap was 122.3 MiB on dev, 150.2 with the timer alone, 116.8 for Adapton 225 and 147.4 for Adaptive. Different timings can leave different live editor state. These are snapshots, not a bound on retained graph memory. One process exited outside bursts in Adaptive. [Driver](https://github.com/hazelgrove/hazel/blob/da921fd9549694ef589e57910cbbe08717853d31/.browser17/debounce_sessions.py) · [Control measurements](control.json). The run reuses the instrumented dev release built for the standalone rule experiment. Apply `summarize.py` to the six control artifact folders.

### What happened when we tried Gnome World?

**The standalone files exposed a compatibility problem.** We pasted [Folk.hz](https://github.com/matthewhammer/hazeljs-examples/blob/dc4751e10b580e98f58d5226b8d3071190a434c1/world/rules/Folk.hz) and [Plan.hz](https://github.com/matthewhammer/hazeljs-examples/blob/dc4751e10b580e98f58d5226b8d3071190a434c1/world/rules/Plan.hz) into the same tutorial harness with a trailing sequence and hole. The source retained the hole marker before `true`. After correction, Folk still had 354 user errors and Plan had 121. Neither recorded any definition-memo requests. The source import, language version and missing application environment are potential contributors. We did not isolate their individual effects.

For completeness, these are **error-recovery timings only** for four requested pauses and four rotated trials per file, 64 bursts per policy. The observed median gaps exceed a second. The scripts could not sustain the target cadence on these inputs.

| Policy | Gap ms | Whole burst ms | Last key ms | Burst CPU s | Early | Repeats |
|---|---:|---:|---:|---:|---:|---:|
| dev | 1220 | 14455 | 2898 | 1987 | 516 | 26 |
| dev + timer | 1194 | 14491 | 4056 | 1961 | 505 | 40 |
| Adapton 225 | 1178 | 14381 | 4047 | 1979 | 509 | 40 |
| Adaptive | 1166 | 14296 | 3528 | 1953 | 472 | 33 |

The [Gnome World run](https://github.com/hazelgrove/hazel/actions/runs/52070993302) saved all 128 sessions. The Folk 25 ms job was cancelled after writing its 16 rows. We validated all eight artifacts locally with the same summary script. [Aggregates](gnome.json) · [Input driver](https://github.com/hazelgrove/hazel/blob/07385013575eff63f98fbc630c704646675f7931/.browser17/debounce_sessions.py). No game performance claim follows from these timings.
