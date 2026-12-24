# Reversal with pre-established connections

[Run](https://github.com/Adapton/adapton-ml/actions/runs/51581822927) ·
[Driver](https://github.com/Adapton/adapton-ml/blob/1472bbf649f4af0cc151c0a0341124ac4f5ea42b/tools/report030/browser_reversal_wired.py) ·
[Client](https://github.com/Adapton/adapton-ml/blob/1472bbf649f4af0cc151c0a0341124ac4f5ea42b/tools/report030/polished/wired.ml)

This client experiment follows the [leaf study](../leaves/README.md).
Use the same 50,000 items, K10, full demand, 64 removal and restoration
pairs, three seeds, correctness checks and memory protocol. Seed 12345
removes position 11351 and restores it before removing position 31566.
The baseline here is independent memoization. No Fresh grade is inferred.

| Client | Connection strategy | Opening Adapton nodes |
|---|---|---:|
| Adapton memo | Each visited gap calls memo with the leaf block | 321 |
| Adapton fixed leaves | Each leaf thunk reads its editable cell. An additional static cell stores the thunk handle for reduce_up | 375 |
| Adapton fixed tree | Prebuild gap thunks too, replacing the static input tree with the reduction itself | 268 |
| Incremental | Map each variable and combine with map2 at identical splits | — |

The node assertions cover 54 chunks and 53 gaps. All Adapton variants keep
107 computation thunks and publish a named output tree. The fixed versions
assume immutable chunk boundaries. Neither changes the Adapton runtime.
Each uses ordinary get and force. Prebuilding handles can avoid a repeated
put, but re-evaluation can still record new edges.

Run tools/report030/browser_reversal_wired.py in the pinned workflow.
Save the Chrome, CHECK, WEB, NATIVE_CHECK, NATIVE and SPACE lines from
reversal.log in samples.txt. From the parent directory run
`python3 leaves/reduce.py --wired` then `python3 reduce.py`.
The four clients rotate eight times per seed in each backend. Compare
medians within this run. The earlier three-client measurements remain separate.
See the [sample schema](../leaves/README.md) for the measurements and limitations.
