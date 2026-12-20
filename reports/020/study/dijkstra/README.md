# Repairing Dijkstra by priority and destination

> **Before reuse for polish** — Record time at every deletion and restoration. Sample edges across the grid. Report 022 uses a short ordered prefix for diagnosis only. Include auxiliary index work. See the [workload guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md).

Use OCaml 5.3.0, Python 3 and [adapton-ml e8ee5d4](https://github.com/Adapton/adapton-ml/commit/e8ee5d4915668745a8e7253fe51c49997ae66a23). Export ML as the absolute path to that checkout. From this directory run

    bash run.sh 100 400 1000 > raw.csv
    MODREF=1 bash run.sh 100 400 1000 > mod.csv
    WITNESS=1 bash run.sh > witness.csv
    VALIDATE=1 bash run.sh
    python3 summary.py

The source is vertex 0. Consecutive vertex IDs fill rows of width floor(sqrt(n)), with a partial last row when needed. All horizontal and vertical neighbors share an undirected edge. Draw independent costs from 1 through 16, or use unit costs. Delete and restore each edge in generator list order, repairing after each operation. The static client drains the priority queue on every demand. For equal distances the smaller destination and then smaller predecessor come first. The traced client stores the resulting extraction order in a set and a separate index per destination. Strictly positive costs ensure every proposal sorts after its generating visit. This specialization needs no general time-order maintenance. The output is an array of distances with max_int for unreachable vertices.

The ordinary client uses persistent Set and Map as strict continuation arguments. It skips already settled queue entries locally. Engine argument equality can distinguish two trees with equal contents but different shapes. The trace client uses standard Engine.memo for outgoing proposals keyed by vertex with the exact distance argument. OCaml maintains both indexes, retracts obsolete proposals, and schedules changed keys. Graph edits update both adjacency cells before repair. The driver assumes simple graphs with positive integer costs small enough to avoid overflow. It does not implement the full ΔML framework.

CSV columns, no headers, CPU microseconds

    raw.csv
    n,seed,unit,mode,rep,edges,initial,mean_update,critical_deletions,tied_deletions,losing_deletions,total_labels_changed_on_delete,visits,trace_revisions,gets,signals,reevaluations
    mod.csv
    n,seed,unit,counted,edges,initial,mean_update,gets,signals,reevaluations,misses
    witness.csv
    n,seed,unit,critical_deletions,chosen_tie,spare_tie,losing_deletions

Read counters only from check or counted=true. They span deletion and restoration together, except the deletion-only columns. Use timing rows only for time. Graph generation and answer checks are excluded. Fresh and Trace alternate order over four runs. The ordinary client has one timing run per seed. Unit-cost graphs are identical for all seeds. Timing repetitions there measure system variability only. Timings are CPU samples on a shared machine. The membership and min operations on both indexes are included in Trace time. Engine counts cover engine calls only. Trace revisions count insertions and removals of directed proposals. The separate validation mode compares with Bellman–Ford on 4,720 updates, including disconnected graphs.

The witness audit classifies deletions on the unedited graph. With positive costs a shortest incoming edge whose cost ties another can be removed without changing any label. Only its destination can lose its chosen immediate predecessor. An undirected graph lets us interpret a predecessor toward source 0 as a step toward goal 0. This classification is separate from the timed distance query.
