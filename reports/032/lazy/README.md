# Can a scope checker wait to trim?

[Session rankings and repair time by operation](results.md)

## What changed by edit 128?

Incremental had the lowest median session time in all six Chrome comparisons
and all six native comparisons. With the same lazy policy, Adapton took
18–35% longer in Chrome and 6–16% longer natively. Both implementations
checked identical slots within a policy. This comparison does not isolate
the cause of the remaining timing gap.

### Chrome after js_of_ocaml

Median cumulative milliseconds including opening and all 128 edits.
Each cell gives Adapton / Incremental. Lower is better.

| Base names | Edits | Plain | Immediate | Lazy |
|---:|---|---:|---:|---:|
| 64 | Nearby | 32.65 / 24.00 | 22.85 / 17.65 | 22.80 / 16.85 |
| 64 | Distant | 37.90 / 31.00 | 48.50 / 41.95 | 37.75 / 31.70 |
| 64 | Uses only | 16.95 / 11.85 | 43.65 / 33.60 | 28.35 / 21.20 |
| 512 | Nearby | 43.20 / 35.15 | 33.85 / 28.75 | 35.00 / 29.70 |
| 512 | Distant | 52.50 / 48.60 | 76.80 / 68.95 | 58.70 / 49.50 |
| 512 | Uses only | 18.15 / 13.50 | 55.55 / 49.55 | 32.95 / 27.70 |

At 512 names with distant uses, Adapton spent 23.95 ms on moves with
immediate trimming and 4.80 ms with lazy trimming. Removals fell from
16.35 to 2.75 ms. Some work shifted to binding edits, which rose from
12.30 to 25.35 ms. Adding uses still cost 18.70 ms against 2.40 ms
plain because a newly distant read can require immediate expansion.

### Native OCaml

At 64 names with distant uses, lazy trimming beat plain propagation in
both libraries. Adapton went from 22.73 to 19.33 ms and Incremental
from 21.96 to 18.09 ms. That advantage disappeared in Chrome. At 512
names the same native comparison was close in both libraries.

For frequent changes to nearby bindings, either trimming policy helped.
For stable bindings with changing reads, carrying the environment forward
was cheapest throughout. Before choosing a default for an editor, test a
mixed trace that includes a binding change after a long series of moves.

## Policy

Imagine moving the last use from chunk 7 back to chunk 3 and then undoing
the move. Immediate trimming discards the binding at the exit of chunk 3.
Undo must restore it through chunk 6. Lazy trimming keeps the old bound.
Both edits still update the use index and recheck the edited chunks.

* **Plain** carries every binding forward.
* **Index** publishes the exact limit from the current last-use index after every edit.
* **Lazy** uses the same index. It immediately raises a limit when a read
  requires it. A decrease queues the boundary once. The next edit that
  touches a binding recomputes each queued limit from the current index
  and publishes only changes. Both ends of a move settle before demand.

Both indexed policies retain a dense prefix through the largest extension
name read downstream. Keeping extra entries is safe here because the
environment is private and every downstream use is covered. The untimed
checks compare every answer with a flat resolver after every demand,
check exact index limits against a reverse scan and permit excess only
at queued boundaries. Both systems must rescan the same slots per edit
for each policy on both targets.

## Method and limitations

We reran the [moving-use workloads](../dynamic/README.md#workloads-and-controls)
with lazy trimming in place of the full rebuild. Each job measures all six
clients together on 50,000 fixed positions and 128 edits. Near and far
change a binding and restore it every round, so the last edit pays for
queued decreases. Uses changes only reads. That trace never flushes the
queue and can finish with excess retained bindings. It does not measure
the cost of a later binding change. No space measurements or source
position shifts are included. This isolates an editor operation relevant
to Hazel without running Hazel.

Use the [driver](https://github.com/Adapton/adapton-ml/tree/c45d5318c882ca90d0ff168b6aac8318037b95ca/tools/report030)
and [workflow](https://github.com/Adapton/adapton-ml/actions/runs/51421300791).
Run `opam exec -- python3 -u tools/report030/scope_dynamic.py 512 far`
with width 64 or 512 and scenario near, far or uses. The text files record
Chrome versions, check summaries, per-demand work and cumulative microseconds.
Run `python3 ../dynamic/reduce.py --lazy` here to validate coverage and
regenerate the tables. Each metric takes the median of six rotations within
each seed, then the median over seeds 17, 42 and 73. Compare policies within
the same job. Small differences can reflect timing noise.
