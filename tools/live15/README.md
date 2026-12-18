# Report 015 · The cost of a live DCG

From the reports repository root, run `python3 tools/live15/report.py` and
`python3 tools/make_report_site.py _site`. The first command validates all 32
series and creates a standalone page. Neither command needs a port checkout.

## Reproduce the probes

Use Linux, Python 3.12, Node 24 and the [compiler setup for 012](../ms12/README.md).
Start with the [012 pins](../ms12/sources.json) in separate scratch checkouts.
Use these revisions for the four listed trees. The source files read by the
drivers were checked against these revisions.

| Directory under $U | Repository | Revision |
| --- | --- | --- |
| promote-py | Adapton/adapton-py | ab50b26cce280117ffe43446537085dc30ce851f |
| promote-ts | Adapton/adapton-ts | 88d0215333c860579447d35539a8bbd2d14a0015 |
| ports/jl | Adapton/adapton-jl | f6621ec4a5d26968c62e4ee20ac0458d0b97af3e |
| fumola | Adapton/Fumola | daf6822fe8d9c21b8d0194f995958f686c8e679d |

Set U to the absolute parent directory of these checkouts. Put the remaining
ports in `$U/ports/{ml,rs,lean,swift,scala,ex,hs,rkt,mo}`. Use paths without spaces.
Build TypeScript into dist and install the Elixir and Julia project dependencies.
The wrappers assume Bash and a fresh scratch directory D. Put the Scala 3 compiler,
runtime and ujson dependency jars in D, set G to the GHC installation with bin
and lib directories, and place Lean under `$U/compiler/lean-*/` or adjust the
two paths in builds.sh. Install Wasmtime for Python and Memray 1.21.0.
Use the Fumola nightly toolchain or the equivalent feature-enabled Rust build
used here (Rust 1.90 with RUSTC_BOOTSTRAP=1 in the scratch build). Fetch the Rust
port dependencies first for the offline Cargo invocation.

```bash
export H="$PWD/tools/live15"
export D="$(mktemp -d)"
export U G
# Prepare the compiler dependencies in D before the following commands.
for key in ml rs; do bash "$H/core.sh" "$key"; done
for key in lean fum; do bash "$H/builds.sh" "$key"; done
for key in py ts swift scala jl; do bash "$H/managed.sh" "$key"; done
for key in hs ex rkt; do bash "$H/other.sh" "$key"; done
bash "$H/motoko.sh"
bash "$H/history.sh" > "$D/history.txt"
diff -u "$H/history.txt" "$D/history.txt"
```

The probes replace the JSON files in raw. Each row stores edit count, nodes,
live internal edges, inactive reader entries, memory bytes, allocation counter
in bytes, collector time counter in ns, window total in ns, and nearest-rank
p50, p95, p99 and maximum in ns. The last five fields are zero at initialization.
A counter of -1 means unavailable. Differences use adjacent readings. Collector
times exclude explicit checkpoint collections. Counts and timings include
instrumentation as described in the report. Run without Python optimization
so that correctness assertions remain enabled.

## Checks and experimental builds

The rotating run changes then restores x0, then x1 through x7 and repeats.
The one-leaf run always chooses x0. Each run uses one graph through all edits.
Every driver checks the result. Python additionally checks three re-evaluations
per edit at the checkpoints. Each checkpoint must have 15 nodes and 14 edges.
The mode excludes Here edges. An engine with direct removal reports zero
inactive readers by construction. OCaml, Rust and Motoko inspect their lazy
removal structures. The counters cannot detect arbitrary other retained objects.

* The Lean patch uses an empty rule stack as an opt-in switch in the scratch
  evaluator. At top level the unused demand ID is zero, outside the allocated
  range. The normal derivation mode still uses the initial open top rule.
* The Fumola patch roots targets separately. The CENSUS diagnostic verifies the
  reader sources and reports names, edges and root count before deferred cleanup.
  A separate pass validates 10,001 demands. Space runs measure child peak RSS,
  including the launcher, for each full prefix. The timed pass prints only after
  each timer stops.
* Motoko runs as a single WASI invocation. Original and patched runs check
  output on every edit. The separate history test enables the sink, compares
  SHA-256 over the tagged records in order, and records the count and hash in
  history.txt. It covers the initial demand and 32 edits in each case. Only
  this patch has paired history evidence in this report. The other local
  changes are experimental and have no conformance claim.
