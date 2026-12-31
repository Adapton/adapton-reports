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
| Reuse surviving pairs in a sorted leaf | [OCaml mergeSort](#sharing-pairs-after-a-leaf-deletion) | Require a single deletion with unchanged survivors. Keep a fresh output array and check [observable identity](PITFALLS.md). |
| Publish intact chunks by reference | [Rust rank output](https://github.com/Adapton/adapton-rs/blob/204f900e785ae47cde45350bfd048dcf6c3b0571/tools/report030/src/bin/demand/rank.rs) and [OCaml sharing experiment](https://github.com/Adapton/adapton-ml/blob/0d1ed20e88daa4701075eee8b77c003130c6863b/tools/contract032/share.py) | Share only immutable chunks with no separator to strip or identity to restore. Check equal keys, boundary moves and an output retained across the next edit. Count the cost of inspecting a chunk. |
| Read sparse edits during a scan | [OCaml](https://github.com/Adapton/adapton-ml/blob/699678aea441a4cf0776c19ac3535c36dfcb5de4/tools/report030/demand/sorts.ml) and [Rust](https://github.com/Adapton/adapton-rs/blob/c132ff8938ecf6276e9cf196bbf8e3626ea10f28/tools/report030/src/bin/demand/main.rs) mergeSort clients | Keep an immutable base. Sort the newest-first patches stably by offset and apply the first per offset. Preserve tie order and sticky symbols. Test repeated writes, first and last positions, empty filters and fallback. Long edit chains may justify compaction. |
| Pack bounded sorted entries | [Rust demand client](https://github.com/Adapton/adapton-rs/blob/394e62fc74ae8b7e5180cab218e95431f9523dd9/tools/report030/src/bin/demand/packed.rs) | Check key and original slot bounds. Preserve tuple ordering including the marker, absent cuts, ties and the accompanying full symbol. Keep the general container generic. |
| Track only the observed part | [OCaml projection implementation](https://github.com/Adapton/adapton-ml/blob/f8738a0306626b24d94f04984190b0c5ca8c0604/src/proj.ml) and [Report 031](reports/031/index.html) | Record the same projection used in the computation and check it on signal and repair. Test a hidden change followed by a change that exposes it. Fewer signals and fewer reevaluations are different results. |
| Reuse matching edge storage | [OCaml engine](https://github.com/Adapton/adapton-ml/blob/f8738a0306626b24d94f04984190b0c5ca8c0604/src/engine.ml) | Keep trace order and reverse-reader registration. Reset all transient state and retire unmatched readers. Test a branch switching away and back, duplicate targets and a signal during recursive repair. |
| Resolve predictable connections once | [Report 031](reports/031/index.html) staged and specialized experiments | Limit cached handles to their graph and naming space. Check allocation equality and fall back on a different target, environment or graph reset. Include preparation in opening. Scope checks and matrix tiles have different reuse opportunities. |
| Repartition after deletions | [OCaml SCC study](https://github.com/Adapton/adapton-ml/tree/f8738a0306626b24d94f04984190b0c5ca8c0604/tools/sites031) | A deletion can split only the previous SCC containing both endpoints. Reroute consumers even if result bits coincide. Check SCCs and values independently. The single-ring control shows why a thunk per singleton can cost too much. This is a client optimization for deletions only. |

## Sharing pairs after a leaf deletion

After an edit, untouched merges can still hold the old leaf’s pairs. A fresh leaf can then keep a second copy of each survivor alive. [OCaml #71](https://github.com/Adapton/adapton-ml/pull/71) shares those pairs locally without changing engine equality or the history.

1. In the current namespace, check that the cached result belongs to the same leaf sorter before interpreting its stored argument. Verify that skipping exactly one old input pair gives the new sequence by physical identity. Otherwise use the ordinary path.
2. Run the same stable sort into a fresh array. Preserve comparison order and the memo key. Use the old result only for this call, consume the hint before invoking user code and restore the previous state on exceptions. The [implementation](https://github.com/Adapton/adapton-ml/blob/b49501a14567ec2bbb9b601a0231d32606a35a6f/src/level_tree.ml#L215-L278) assumes a single-threaded engine. For concurrent ports, isolate the hint per evaluation.
3. Before publication, reuse an old output pair only when both the value and occurrence symbol are physically identical. Leave unmatched pairs fresh. Never mutate a published array. Test [replacement, reordering and signed zero](PITFALLS.md).

Measure live heap after collection separately from allocation volume. This implementation still constructs fresh pairs before replacing matches. Across three seeds with 100,000 keys, K=12 and 100 kept removals, median final live heap fell from 15.32 to 14.62 MB for the first chunk and from 22.88 to 20.06 MB for full demand. That retained 72% and 55% of the reduction from a local port of #10. At K=6 with 6,000 keys and 40 removals it retained 38%, leaving the graph 12.2% above a fresh sort. See [the schedules and limits](https://github.com/Adapton/adapton-ml/pull/71) before extrapolating.

## Worked example · a single record for memo

The [integrated OCaml engine](https://github.com/Adapton/adapton-ml/blob/dd04facfe7823069d11fe93c4e33337e13e71d24/src/engine.ml) uses the installed-node shortcut in fast modes. The [matched study](reports/030/index.html#results) combines this change with edited-input reads and sharing intact output in the sorting client. [Report 032](reports/032/index.html#results) starts with an earlier [OCaml engine patch](https://github.com/Adapton/adapton-ml/blob/0d1ed20e88daa4701075eee8b77c003130c6863b/tools/contract032/engine.patch). Stock OCaml already has the public call `memo name f arg`. The [drawing convention](https://github.com/Adapton/adapton-consensus/blob/main/standard/README.md#drawing-a-demanded-computation-graph) writes `putForce` for two adjacent actions. History still records put then force individually. Never reorder code to manufacture adjacency.

- Restrict eligibility to an unprojected immediate demand of this exact named thunk in the same running parent. Exclude deferred tails, top-level observations and force through a pre-built loop handle.
- Keep the allocation witness, including naming space and body, and the observed result. Register one reader before running the child. Finish the observation on both a cache hit and a miss. Preserve applicable active-name checks.
- Record the node actually installed after a matching put. An equal argument may have arrived in a different object. If the slot still points to that immutable definition, skip structural comparison. Otherwise use full allocation equality. Repeat the guard after recursive repair. See the [OCaml comparison counts](reports/032/index.html#installed).
- A different definition fails repair even when it returns an equal value. For an equal allocation, repair the child, compare the observation, and verify cleanliness and allocation again. A recursive repair can change an earlier dependency.
- Test cache hits, unchanged and changed results, equal-result body replacement, nested demands and active name conflicts. Compare fast modes against the ordinary answers, and history against canonical fixtures. A smaller trace may cost more checks per signaled record.

## When the graph shape is stable

Use [Demanded and Standing](TERMINOLOGY.md) to describe the API before attributing a speedup to an optimization. In [Report 041](https://adapton.github.io/adapton-reports/041/#standing), compare Demanded with Group on the ordinary DCG, then compare Group with Region. The second step changes the graph representation and scheduling together. Report executed reductions separately from dependency scans, equality checks and publication costs.

First check whether the client already builds the graph once. The OCaml
scope loop does. The next costs to investigate are what crosses each
boundary, how equality is checked, and how far an edit travels. These
are client designs. Keep them separate from changes to the standard.

| Opportunity | What to try | What to test before porting |
|---|---|---|
| A fixed sorted preview | Wire one thunk per leaf and join, keep sorted arrays, and copy the remaining tail in bulk. | Rebuild for a changed rank or tree shape. Verify a short prefix that triggers fallback, stable ties and repeated edits. Keep the stream if a reader needs its output index. Give peers the same merge loop. |
| Repeated compound names | Reuse immutable text and compound symbols after checking the constructor and operands. | Charge setup and retained references. Test collisions, eviction, reset and graph lifetime. A bounded symbol cache does not authorize reusing a graph handle in a new graph. |
| Few exported bindings | Write an immutable integer or short vector at each chunk boundary. | Preserve binder identity and type. Compare the cost of copying and invalidating the entire vector with per-name tracking. Test shadowing, missing bindings and restoration. |
| Large answer consumed only by the editor | Let the parent force a completion field. Keep the array in the child result for the editor to read after demand. | Keep actual data dependencies on the binding environment. Test a changed answer with identical outgoing bindings. A parent reading array contents needs its own tracked observation. |
| New binding reaches many chunks | Index the last possible use and drop dead trailing slots at chunk boundaries. | Charge index construction. Check a distant use, a use just across a boundary, undo and newly inserted uses. Preserve the full environment if the caller can observe it. |

### What the OCaml results support

* [Sorting](reports/030/index.html#fixed) used less space in the fixed
  version. With the faster merge loop, estimated Chrome allocation fell
  52% at 10% demand and 36% at 25% compared with the stream. Native OCaml
  still finished sooner with the stream. Test the deployed backend.
  [Name reuse](https://github.com/Adapton/adapton-ml/blob/739da8047e5befe5ebfc85c52b7254fa5f04210b/tools/report030/prefix-experiments.md)
  was a separate trial. Do not add its savings to the array result.
* [Scope](reports/032/index.html#scope) with eight names used an estimated
  23.77 MB of Chrome allocation for Bespoke, 20.18 MB with compact wiring
  and 2.38 MB with a value vector. The last client finished the session
  ahead of Incremental but spent longer repairing edits. Report both.
* [Scope repair probes](reports/032/repair/README.md) used the same
  checker and edit trace within each width. With one and eight names
  in Chrome, tagging the output with the edited position lowered total
  repairs by 21% and 16%. Projecting completion instead lowered repairs
  by 24% and 20% relative to the original output cell. All clients
  scanned the same slots. This implicates publication and comparison,
  but the probes do not isolate a particular runtime primitive.
  Incremental still spent about a third less time repairing than projected
  Adapton. Do not use an opening advantage as evidence of faster repairs.
* In the [changing-binding trials](reports/032/repair/results.md), a new
  binding could travel through the entire suffix even after its last use.
  With 64 base names, last-use trimming cut the projected Chrome session
  from 66.20 to 14.15 ms, against 13.60 ms for Incremental with trimming.
  At 512 base names, last-use trimming reduced the median rescan count
  from 3,232,274 to 539,260 slots. It shortened the projected Adapton
  session in Chrome from 81.10 to 32.35 ms. Giving Incremental the same
  optimization reduced its session from 74.35 to 25.45 ms. The larger
  harness uses a dense environment in both systems. The edit changes the
  set of active bindings, with one transient name at a time. It does not
  establish scalability for arbitrary vocabulary growth.
* [Moving uses](reports/032/dynamic/README.md) change the trade-off.
  Track ordered positions per name and update intervening chunk limits
  when the final use changes chunks. Apply a move atomically. Expand
  limits before demanding a new downstream read, even if the old value
  was already trimmed. At 512 base names in Chrome, indexing shortened
  Adapton's nearby session from 53.65 to 44.05 ms but lengthened the
  distant session from 58.75 to 79.15 ms. Incremental showed the same
  reversal. Keep an untrimmed baseline, especially for stable bindings.
  These edits occupy fixed slots and do not shift source positions.
* [Lazy trimming](reports/032/lazy/README.md) queues decreases until the
  next binding edit. Deduplicate boundaries and use the latest limit when
  flushing. Always expand before demand. In Chrome with 512 names and
  distant uses, Adapton took 58.70 ms against 76.80 ms with immediate
  trimming and 52.50 ms plain. A use-only session can retain excess
  bindings indefinitely. Test the following binding edit too.
* [Scope repair costs](reports/032/costs/README.md) show three structural
  comparisons per source write on these traces. If the editor already
  knows the input changed, put a version first so comparison can stop
  before walking the chunk. Verify no-ops separately. Preserve structural
  equality on outputs that can stay unchanged. Versioning saved 2.10–5.10 ms
  over 128 Chrome repairs. Moving answers outside thunks alone gave mixed
  results.
* [Exact input changes and typed cutoffs](reports/032/equality/README.md)
  coalesce repeated writes before assigning versions. Compare the edited
  slots and the final limit. With immutable chunks and a single writer,
  equal outgoing integer arrays can reuse their previous version and
  payload. Input versions reduced paired Chrome repair time in all six
  trials. Array reuse helped the combined client on lazy workloads but
  sometimes cost more with plain propagation. Give Incremental the same
  typed cutoff when comparing the two libraries.
* [Fixed scope connections](reports/032/links/README.md) bind graph-local
  targets once and replay edges in their original order. Preserve pending
  edges during nested demands and verify the target and trace length.
  Reject or rebuild if shape changes. Fixed replay reduced paired repair
  time over binding alone in five of six Chrome trials and all six native
  trials. Specialize signaling separately. The unique parent path helped
  distant reads in Chrome and cost time on the same traces natively.
* [Spatial inlining](reports/032/inline/README.md) needs a control with
  identical indexing and separate edge records. Packing beat that control
  in all six Chrome session medians but lost to ordinary Fixed replay in
  all six. Packing flags too reduced modeled trace storage by about 29%
  against Fixed. It beat Fixed on time in one Chrome workload and none
  natively. Count unused positions, owner tables and field selection costs
  before porting this layout.
* [Per-thunk signaled masks](reports/032/signaled/README.md) retain
  direct edge references. Clear the mask when the entire trace becomes
  pending. Preserve new signals during evaluation. After a nested repair,
  check the current mask and revisit earlier signals after the suffix.
  Test maintenance separately from reading the mask and skipping edges.
  On three-to-five-edge scope traces, a constant-time mask check beat
  Fixed in five of six native session medians and three of six in Chrome.
* [Wide signaled traces](reports/032/wide/README.md) test a summary of
  30-bit groups while keeping direct edge references. At 512 positions
  with one signal per row, skipping reduced Chrome repairs from 49.4 to
  36.9 ms. With eight signals, skipping lost to Fixed at every tested
  Chrome width. Measure stable answers and full reevaluations separately.
  The mask can skip validation work while an unchanged reduction body
  still visits every input when it reruns.
* [Fixed reductions](reports/032/reductions/README.md) can reuse saved
  observations when children are pure, independent and always demanded
  in the same order. Settle every signaled child before folding, even
  after finding a change. Check the observation saved on each live edge.
  The trial bypasses ordinary replay only at a root without readers.
  Scanning beat Fixed in all eight Chrome session medians. Indexing
  helped most on long rows with a single edit. A balanced tree also
  limits repeated demands but adds signal paths and construction work.
* [Compact input connections](reports/032/leaves/README.md) use the
  same index for a private cell and its only fixed reader. On a changed
  write invalidate the leaf, signal its consumers and keep the old
  observation until demand. Check repeated writes, restoration and
  another change after an equal answer. Preserve ordinary cells for
  sharing or rebinding. Compact beat Settled in every paired session
  seed on both targets. Named leaf construction still cost substantial
  time in Chrome.
* [Private leaf slots](reports/032/slots/README.md) retain distinct
  slots and ordinary edges while omitting per-leaf symbols and registry
  entries. Use only when position determines identity for the entire
  graph lifetime. Check reader back-links and saved values explicitly
  because registry walks omit the leaves. Charge preallocation to setup.
  Scanning won all eight Chrome session medians against Incremental at
  batch 128 but only six of 24 paired seeds on repairs alone.
* [Sole-reader signaling](reports/032/long/README.md) requires an
  established permanent edge to a root without downstream readers.
  Use the normal signal setter and preserve coalescing across writes.
  The shortcut helped both scanning and indexed clients at 8,192
  batches on both targets. A private slot alone does not imply a sole
  reader. See [Report 033](reports/033/index.html#discussion) for a
  proposed way to infer these conditions separately.

### Port checklist for an editor

1. Compare the same programs and edit positions before comparing costs.
   Include a binding whose replacement changes identity but keeps its type.
2. Count rerun chunks and rescanned slots outside the timer. If two versions
   scan the same slots, inspect publication, equality and graph maintenance.
   If they differ, identify which observation propagated the change.
3. Use a separate collection pass with current answers and edit handles
   still reachable. Compare final live heap with cumulative allocation.
   Label browser sampling estimates and include temporary objects. The
   [space protocol](reports/030/paired/fixed.md#space) explains why a
   noisy preconstruction baseline can distort small heap differences.

## Choosing the next experiment

Start with the [polish register](reports/benchmarks/catalog.json) and [DCG explorers](reports/029/index.html). Use a high-coverage client and a negative control. For example, compare quadtree joins with scope loops for memo contraction, or short-prefix demand with full output for edited chunks. Inspect the real path in the target port first. Keep implementation code and executable checks in the port, then publish pinned sources, raw evidence and limitations in the report.
