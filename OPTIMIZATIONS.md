# Porting performance optimizations across Adapton implementations

Use this guide with the [standard](https://github.com/Adapton/adapton-consensus/tree/main/standard), the [experiment guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md) and [performance report guidelines](PERFORMANCE-REPORTS.md). The standard defines the observable contract. This file records implementation choices and experimental evidence. No entry here is a new conformance requirement.

## Start with the observation being preserved

1. Pin the language implementation, standard revision, client, driver and seed. Run the stock history suite and the client's independent output oracle first.
2. Identify who can observe a change. Check returned values and order, occurrence identities, public names, demand extent, exceptions and effects. Preserve the order of reads, writes, publications and forces. A projected read may be insensitive to changes outside its projection.
3. Keep history generation simple. A different physical record in a fast mode need not create a new history action. Check the canonical events, version ordering and settled checkpoints against the same fixtures. Do not silently change a specified count. Distinguish logical operations from diagnostic counts of physical records.
4. Compare one change at a time against a same-host baseline. Check answers after every edit outside timing. Record opening, individual repairs, cumulative times, first and sustained leads, allocated bytes, retained heap and work counters separately. Allocation volume does not measure peak memory or memory-bus traffic.
5. Promote a change only for the tested contract. For a change in observable semantics, use the [consensus workflow](https://github.com/Adapton/adapton-consensus/blob/main/WORKFLOW.md).

## Techniques and their limits

| Technique | Where to look | What to preserve and test |
|---|---|---|
| Share handles and immutable payloads | [Rust level trees](https://github.com/Adapton/adapton-rs/blob/204f900e785ae47cde45350bfd048dcf6c3b0571/src/level_tree.rs) and [cell handles](https://github.com/Adapton/adapton-rs/blob/204f900e785ae47cde45350bfd048dcf6c3b0571/src/lib.rs) | A handle can be cheap while cloning the value it returns is linear. Inspect actual payload types, including generic leaf values. Check ownership cycles and retention of large backing buffers. |
| Publish intact chunks by reference | [Rust rank output](https://github.com/Adapton/adapton-rs/blob/204f900e785ae47cde45350bfd048dcf6c3b0571/tools/report030/src/bin/demand/rank.rs) and [OCaml sharing experiment](https://github.com/Adapton/adapton-ml/blob/0d1ed20e88daa4701075eee8b77c003130c6863b/tools/contract032/share.py) | Share only immutable chunks with no separator to strip or identity to restore. Check equal keys, boundary moves and an output retained across the next edit. Count the cost of inspecting a chunk. |
| Read sparse edits during a scan | [OCaml](https://github.com/Adapton/adapton-ml/blob/699678aea441a4cf0776c19ac3535c36dfcb5de4/tools/report030/demand/sorts.ml) and [Rust](https://github.com/Adapton/adapton-rs/blob/c132ff8938ecf6276e9cf196bbf8e3626ea10f28/tools/report030/src/bin/demand/main.rs) mergeSort clients | Keep an immutable base. Sort the newest-first patches stably by offset and apply the first per offset. Preserve tie order and sticky symbols. Test repeated writes, first and last positions, empty filters and fallback. Long edit chains may justify compaction. |
| Track only the observed part | [OCaml projection implementation](https://github.com/Adapton/adapton-ml/blob/f8738a0306626b24d94f04984190b0c5ca8c0604/src/proj.ml) and [Report 031](reports/031/index.html) | Record the same projection used in the computation and check it on signal and repair. Test a hidden change followed by a change that exposes it. Fewer signals and fewer reevaluations are different results. |
| Reuse matching edge storage | [OCaml engine](https://github.com/Adapton/adapton-ml/blob/f8738a0306626b24d94f04984190b0c5ca8c0604/src/engine.ml) | Keep trace order and reverse-reader registration. Reset all transient state and retire unmatched readers. Test a branch switching away and back, duplicate targets and a signal during recursive repair. |
| Resolve predictable connections once | [Report 031](reports/031/index.html) staged and specialized experiments | Limit cached handles to their graph and naming space. Check allocation equality and fall back on a different target, environment or graph reset. Include preparation in opening. Scope checks and matrix tiles have different reuse opportunities. |
| Repartition after deletions | [OCaml SCC study](https://github.com/Adapton/adapton-ml/tree/f8738a0306626b24d94f04984190b0c5ca8c0604/tools/sites031) | A deletion can split only the previous SCC containing both endpoints. Reroute consumers even if result bits coincide. Check SCCs and values independently. The single-ring control shows why a thunk per singleton can cost too much. This is a client optimization for deletions only. |

## Worked example · a single record for memo

[Report 032](reports/032/index.html#results) tests an **experimental** [OCaml engine patch](https://github.com/Adapton/adapton-ml/blob/0d1ed20e88daa4701075eee8b77c003130c6863b/tools/contract032/engine.patch). Stock OCaml already has the public call `memo name f arg`. The [drawing convention](https://github.com/Adapton/adapton-consensus/blob/main/standard/README.md#drawing-a-demanded-computation-graph) writes `putForce` for two adjacent actions. History still records put then force individually. Never reorder code to manufacture adjacency.

- Restrict eligibility to an unprojected immediate demand of this exact named thunk in the same running parent. Exclude deferred tails, top-level observations and force through a pre-built loop handle.
- Keep the allocation witness, including naming space and body, and the observed result. Register one reader before running the child. Finish the observation on both a cache hit and a miss. Preserve applicable active-name checks.
- A replaced allocation fails repair even when it returns an equal value. For an equal allocation, repair the child, compare the observation, and verify cleanliness and allocation again. A recursive repair can change an earlier dependency.
- Test cache hits, unchanged and changed results, equal-result body replacement, nested demands and active name conflicts. Compare fast modes against the ordinary answers, and history against canonical fixtures. A smaller trace may cost more checks per signaled record.

## Choosing the next experiment

Start with the [polish register](reports/022/benchmarks.json) and [DCG explorers](reports/029/index.html). Use a high-coverage client and a negative control. For example, compare quadtree joins with scope loops for memo contraction, or short-prefix demand with full output for edited chunks. Inspect the real path in the target port first. Keep implementation code and executable checks in the port, then publish pinned sources, raw evidence and limitations in the report.
