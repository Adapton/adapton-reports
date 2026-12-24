# Seven more polished OCaml cases in Chrome

[Ranked session, opening and repair times](results.md)

These are existing [polished or well-polished clients](https://adapton.github.io/adapton-reports/022/).
The [browser adapter](https://github.com/Adapton/adapton-ml/blob/dfa0faf64b20395985bf15d7a7d54f1d1e169d02/tools/report030/browser_more.py)
uses the checked-in Report 030 implementations. It runs the ordinary
OCaml engine against Jane Street Incremental. The private leaf and
single-reader trials are separate. No compiler specialization from
[Report 033](https://adapton.github.io/adapton-reports/033/) is assumed.

## Where does the ranking change?

For both quadtree distributions, Adapton finished ahead of Incremental
with physical operand reuse and behind the same Incremental code with
structural reuse on all three seeds. For clustered points, changing
that one reuse test cut Incremental repairs from 1,293.05 to 95.60 ms.
Adapton spent 187.00 ms on repairs. Physical identity can miss reuse
when an immutable subtree is rebuilt with equal contents. This control
changes the reuse test in the join cache, separate from the propagation
cutoff in the sorting client.

Matrix A and B sessions cost Adapton about 18% and 20% more than
Incremental. Reversal showed a larger gap at 42.35 versus 11.65 ms.
Both reversal clients omit one position in an immutable chunk and
demand the reversed result. Adapton maintains the conversion from a
list to a level tree, the reversed stream and the output tree.
Incremental builds a balanced reduction directly over watched chunks.
The measurement includes those different choices. The [tree shape control](topology/) compares both Incremental shapes with eager Adapton on the same edits.

## What is compared?

Each edit removes a scheduled item or restores it on the next demand.
All runs include setup and the first answer. The clock excludes input
generation and separate correctness checks. Read each case at its last
edit. Do not compare absolute times between runners.

* **Reversal** uses 50,000 items, K10 and 128 edits. Both clients
  demand a reversed structure. The check compares item order, chunk
  identity and lengths. The JavaScript adapter uses Int64 to preserve
  the generator's unsigned 32-bit product before reduction.
* **Dense multiplication** uses two 256 × 256 inputs, K3 and 32 edits
  to A or B. Both clients use the same tiled product, packing and
  schedule generation inside the clock. Check all entries against
  the full product adjusted for the one missing contribution.
* **Quadtree construction** uses 100,000 uniform or clustered points,
  K9 and 128 edits. Check the complete result by direct classification.
  Incremental caches immutable operands by join path. Its default test
  uses physical identity. The structural control also accepts equivalent
  subtrees. Adapton publishes named cells. Neither times a downstream
  spatial query.
* **QuickHull** uses 50,000 Gaussian or disk points, K7 and 32 pivot
  edits. Demand the full closed hull in the ordinary driver without
  successor readback. Adapton isolates pivots in its stream. Incremental
  uses bind and a result tree. The untimed monotone-chain oracle uses
  signed Int64 in place of the native C orientation primitive. Each
  coordinate is bounded by 700 million, so twice the square of the
  maximum difference fits. This substitution excludes the circle case.

## Reproduction

Use the [workflow](https://github.com/Adapton/adapton-ml/actions/runs/51478419975)
and its pinned [client sources](https://github.com/Adapton/adapton-ml/tree/dfa0faf64b20395985bf15d7a7d54f1d1e169d02/tools/report030).
Run `opam exec -- python3 -u tools/report030/browser_more.py disk`
or substitute gaussian, reverse, uniform, clustered, A or B. The
release profile uses OCaml 5.4.1, js_of_ocaml 6.4.1 and Incremental
v0.17.0. Each client runs on a new Chrome page. The same compiled
script selects the client within a case. For seeds 12345–12347, check
every answer and require matching schedules before timing. Rotate each
client through every starting position twice. The text files record
the Chrome version, CHECK removal schedules and WEB cumulative readings
in nanoseconds converted from the browser clock. The unit does not
imply nanosecond precision. Run `python3 reduce.py` to rebuild the tables.

The runs measure JavaScript execution in isolation. They omit DOM work,
the Hazel application, package loading and space measurements. The
original polish grades are not reassessed at these sizes.

## Matched reversal follow-up

The [three-client run](https://github.com/Adapton/adapton-ml/actions/runs/51482492324)
uses [browser_eager.py](https://github.com/Adapton/adapton-ml/blob/50a9af89e1cdd272d6c6b3f2ee9efc8536a445d8/tools/report030/browser_eager.py)
with no arguments. It records six rotations per seed in eager-50000.txt.
Compare within this run. The original two-client run had four rotations.
The eager client builds a level tree directly and uses one reduce_up to
write the mirrored output. It assumes full demand and fixed input topology.
The check requires one thunk miss per gap and 5n − 3 graph nodes for
n nonempty chunks at the first answer. Incremental uses a balanced tree,
so the experiment still includes differences in tree shape.
