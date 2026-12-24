# Applying Report 33 fixed edges to reversal

[Run](https://github.com/Adapton/adapton-ml/actions/runs/51586348553) ·
[Driver](https://github.com/Adapton/adapton-ml/blob/073fec35f3022c5a00e71e043d7bc7811d7eba46/tools/report030/browser_reversal_edges.py) ·
[Client](https://github.com/Adapton/adapton-ml/blob/073fec35f3022c5a00e71e043d7bc7811d7eba46/tools/report030/polished/fixed_reversal.ml)

The [fixed tree](../wired/README.md) supplies the baseline. Keep the same
K10 chunk boundaries, full eager output and 128 alternating removals and
restorations on 50,000 generated values. Seed 12345 removes occurrence
11351, restores it, then starts the next pair at 31566. The comparison
uses three seeds and eight cyclic rotations per seed in each backend.
No fresh crossover or new polish grade is inferred.

Bound pre-resolves input, thunk and destination slots and keeps output
handles. Fixed adds in-place trace replay. Both embed the engines from
scope_links.py without the scope client. No engine in src changes.
The original engine already checks identical edges before replacing an
array. The comparison with Bound asks how much bypassing that check and
the trace buffer saves. Neither variant uses direct single-reader signals.
Incremental uses map and map2 with the same splits as before.

Each separate check requires all item identities, order and chunk lengths
to agree and exactly one reversal per edit. Both experimental engines
check 268 nodes and 267 edges at every demand. Fixed checks the identity
of each opening trace array and edge and verifies all edges have settled.
An empty leaf is outside this fixed trace contract.

Run tools/report030/browser_reversal_edges.py in the linked environment.
Preserve Chrome, CHECK, WEB, NATIVE_CHECK, NATIVE and SPACE lines in
samples.txt. From the parent directory run
`python3 leaves/reduce.py --edges` then `python3 reduce.py`.
Use the [same memory protocol and trace units](../leaves/README.md).
The additional engine modules are loaded in all clients. Absolute heap
sizes cannot be compared with the previous job.
