# Split distance and first move

> **Before reuse for polish** — Keep synthetic start changes separate from recorded game timelines. Include the next-hop demand, matching fresh baseline and every edit. See the [workload guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md).

Use OCaml 5.3.0 and export ML as the absolute path to [adapton-ml e8ee5d4](https://github.com/Adapton/adapton-ml/commit/e8ee5d4915668745a8e7253fe51c49997ae66a23). Run the parent unpack.py from its own directory. In this directory run

    bash run.sh 6 actual >actual.csv 2>actual.log
    bash run.sh 5 scaled >scaled.csv 2>scaled.log
    python3 summarize.py

The first sweep included a separate counted pass at repetition zero, followed by the requested number of timing repetitions in rotating order. Use PHASE=timing or PHASE=check to run only the timing or counted correctness pass. No pass records DCG histories. Summary generation needs both kinds of row and one log per workload. Merge their CSV rows in any order, retaining only one log. Initial and update CPU times are microseconds across all jobs in one row. Ignore clocks for repetition zero and ignore counters for other repetitions.

    case,width,method,level,rep,build_us,updates_us,initial_nodes,initial_edges,gets,forces,signals,checks,reevaluations,misses,readers_scanned,puts,invalidated,settled,labels_changed,pages_written,exact,tests,distance_runs,untracked_candidates,hop_runs,tie_runs
    log: case,width,jobs,neither,hop_only,distance_only,both

The summary stores build, edits and total followed by fields from initial_nodes onward. The latter fields come from direct counters. Time includes grid copy, field and cells on build and applying precomputed deltas on update. Board decoding, source lists, diffs, static layouts, oracle answers and engine reset are outside. The source list is available to fresh search. Unit distances use a FIFO for construction and a priority set for repair. Newly open paths are processed before removals, then unsupported shortest paths are invalidated and filled from their live boundaries. A page is copied once per edit if any final distance in it changed. Each job has its own namespace. The engine is reset between methods.

Policy uses all 877 snapshots independently. Live groups them into 16 original trajectories. Scaled uses the start, goal and remote masks in ../scale/scale.ml, seeds 12345–12347. The blocked position alternates across 64 moves per seed. Width 224 includes only start and remote. These are controlled enlargements. The supplied snapshots give the gem-search choice before subsequent actions. Timing mode does not verify the answers in its measured windows.

Method keys: fresh is early-stopping reverse BFS, field is the repaired field with ordinary local query, joint and both use one thunk (exact or comparison), split and test use two (exact or comparison), named uses test in a namespace per gnome position. Test peeks at the underlying array to identify the candidate, then validates with projected reads. The hop query checks membership in the best layer. Only ties need a rank. Source order is ascending tile index. Each child takes the smallest (parent rank, exploration direction) then reverses that order, as Hazel prepends the new layer. Checks compare all distances after edits with a fresh field and both queried values with an independent early-stopping spread.

History is independent. Run bash history.sh to execute the K5 split-test policy edit and undo on seed 12345, tick 135, and compare the full serialized history to example.json. The fixture is a capture of this implementation for future regression testing. No cross-implementation match is implied.
