# Report 020 · Dig replay

> **Before reuse for polish** — A game trajectory may change several cells and the start together. Label it as replay. Use the scale study for isolated moves. See the [workload guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md).

The input is 877 calls of the gem branch of Dig.robot on the original level-zero trajectories for seeds 12345 through 12360. Stop at level change, game over or 1800 ticks. Each line after unpacking gives seed, zero-based tick, start cell, Hazel spread result (-1 for failure), and a 14 × 16 board in row-major order. A dot means allowed, # means risky, s means an otherwise allowed dig below a resting rock. Lowercase g marks a goal and uppercase G a goal on such a support. Coordinates are zero-based. The player can leave a risky start.

Use OCaml 5.3.0, Python 3 and the unmodified [adapton-ml engine](https://github.com/Adapton/adapton-ml/tree/2c62f8f766c1a0fae20022a06c857676d2e9dc0f/src). From a writable copy of this directory run in Bash, with a checkout at ML.

```sh
git clone https://github.com/Adapton/adapton-ml ML
git -C ML checkout 2c62f8f766c1a0fae20022a06c857676d2e9dc0f
mkdir engine
cp ML/src/{siphash,symbol,proj,history,engine}.ml engine/
(cd engine && ocamlopt -c siphash.ml symbol.ml proj.ml history.ml engine.ml)
ocamlopt -I +unix unix.cmxa -I engine engine/{siphash,symbol,proj,history,engine}.cmx search.ml -o search
python3 unpack.py
./search > run.txt
BFS=1 ./search > bfs.txt
python3 summarize.py
./search 1 0 11 > /dev/null
cmp history.json expected.json
```

To recapture or verify full choices use Node and the pinned generated Hazel program. The scripts instrument that build in memory and check decisions against the unmodified robot. The variant extends risky with a check for digging a nonempty cell immediately under a resting boulder. The replay always advances using the original choice. No game files change.

```sh
git clone https://github.com/matthewhammer/hazeljs-examples games
git -C games checkout dc4751e10b580e98f58d5226b8d3071190a434c1
node capture.js games/dig/compiled.js > check.txt
cmp snapshots.txt check.txt
node verify.js games/dig/compiled.js
```

The recorded run.txt and bfs.txt start with changed answers, followed by counters and raw milliseconds per batch (repetition, implementation, phase, ms). Phase zero builds and queries. Odd phases enable protection, even phases restore the original. Repetition zero warms up. Every timed batch is checked after stopping its timer. Each implementation starts each repetition with a reset and full major collection outside timing. The manual variant tracks one Boolean per snapshot and caches the previous answer. There is no cache indexed by policy value.

## Proposed deterministic kernel

Take rows 1, 0, 11 (zero-based) in that order. Set History mode. Create a Boolean cell named protect with value false, then one thunk per row named by its natural number. Force in order, put true and repeat, put false and repeat. All search data are immutable inputs or local scratch except protect. A* orders by (g+h,g,row-major index), uses four neighbors N E S W with cost one, and keeps the first predecessor on ties. Use minimum Manhattan distance to the original goals, including any newly forbidden goals. Skip stale queue entries. Only on a strict tentative improvement check admissibility. Read protect on every such s or G check, even if previously read. Return (distance,first cell) or (-1,-1).

Row 1 never reads protect. Row 0 reads it but returns the same answer. Row 11 changes from (5,102) to (7,115) and back. expected.json is an OCaml reference history, regenerated twice and compared byte for byte. Cross-port comparisons need normalized values and identities. This is a proposal, with no timing gate. It tests demand across independent searches. A later test should exercise changes inside a single search and remove obsolete dependencies.
