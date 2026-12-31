# Adapton benchmarks, papers and backlog

[Live benchmark dashboard](https://adapton.github.io/adapton-reports/benchmarks/) · [Frozen Report 22](https://adapton.github.io/adapton-reports/022/#inventory) · [Paper comparison](#reading-the-earlier-experiments) · [Release plan](#how-the-benchmark-suite-grows-with-each-release) · [Backlog](#backlog) · [Papers](#papers) · [Design patterns](https://adapton.github.io/adapton-reports/design-patterns/)

Follow a workload name for its measurements. Grades apply to a particular implementation, input distribution, edit and demand contract. A component can be useful even when it has no standalone crossover. Retired rows preserve earlier results.

**Well polished** requires a sustained crossing before edit 10, ideally by edit 1, in addition to the **Polished** checks for startup, cumulative gains, bounded edits, one demand root and repair costs. **Evidence** has measurements with open questions. **Constraint** names an obstacle. **Audit** needs a review of the existing experiment. **Planned** awaits an implementation and **Unassessed** carries no grade in that port.

**Family** means a paper evaluates the operation or algorithm in some form. **Related** means a different workload or a shared technique. **Open** means we have yet to verify a paper match. The links do not imply identical edit sequences, data structures, or reproduced speedups.

When comparing results, record the [Adapton mode](TERMINOLOGY.md), observed outputs, read schedule and baseline. A grade for one root does not automatically extend to a second view. The Anderson studies separate [workload coverage](https://adapton.github.io/adapton-reports/039/#coverage), [one-worker comparison](https://adapton.github.io/adapton-reports/040/), [Demanded and Standing](https://adapton.github.io/adapton-reports/041/) and [batch publication](https://adapton.github.io/adapton-reports/042/).

<!-- inventory -->

### Sorting

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [listtree-list](https://adapton.github.io/adapton-reports/001) | Component | Audit | Unassessed | Related · [Names][names] level trees. Standalone conversion open. |
| [listtree-tree](https://adapton.github.io/adapton-reports/001) | Component | Audit | Unassessed | Related · [Names][names] level trees. Standalone conversion open. |
| [Reverse chunked list](https://adapton.github.io/adapton-reports/022/#reverse) | Whole benchmark | Well polished | Evidence | Family · [CEAL][ceal], [compiler][compiler], [Names][names] and [SAC][sac] reversal. |
| [mergesort-list](https://adapton.github.io/adapton-reports/012) | Whole benchmark | Evidence | Unassessed | Family · [Adapton][adapton], [CEAL][ceal], [compiler][compiler], [Traceable][trace] and [Large data][large] merge sort. |
| [mergeSort-tree · First chunk](https://adapton.github.io/adapton-reports/027/#first) | Whole benchmark | Polished | Polished | Family · [Adapton][tr] varying sorted demand. Exact cutoffs differ. |
| [mergeSort-tree · 10%](https://adapton.github.io/adapton-reports/027/#filter) | Whole benchmark | Polished | Polished | Family · [Adapton][tr] varying sorted demand. Exact cutoffs differ. |
| [mergeSort-tree · 25%](https://adapton.github.io/adapton-reports/027/#filter) | Whole benchmark | Polished | Constraint | Family · [Adapton][tr] varying sorted demand. Exact cutoffs differ. |
| [mergeSort-tree · 50%](https://adapton.github.io/adapton-reports/027/#filter) | Whole benchmark | Polished | Constraint | Family · [Adapton][tr] varying sorted demand. Exact cutoffs differ. |
| [mergeSort-tree · Full demand (100%)](https://adapton.github.io/adapton-reports/027/#prefix) | Whole benchmark | Polished | Evidence | Family · [Adapton][adapton], [CEAL][ceal], [compiler][compiler], [Traceable][trace] and [Large data][large] merge sort. |
| [quickSort-tree · Full demand (100%)](https://adapton.github.io/adapton-reports/027/#quick) | Whole benchmark | Evidence | Evidence | Family · [Adapton][tr], [compiler][compiler], [Traceable][trace] and [CEAL][ceal] quicksort. |
| [Array block sort](https://adapton.github.io/adapton-reports/013/#verification) | Retired benchmark | Evidence | Unassessed | Related · [Large data][large] blocked sorting. |
| [Removal and prefix demand](https://adapton.github.io/adapton-reports/012/#removals) | Whole benchmark | Evidence | Unassessed | Family · [Adapton][tr] varying sorted demand. Exact cutoffs differ. |
| [Rust Report 95 comparison](https://github.com/Adapton/adapton-rs/tree/main/tools/report95) | Reference | Audit | Unassessed | Open · internal comparison. |
| [Mrope mergesort · corrections](https://adapton.github.io/adapton-reports/045/#width) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Mrope mergesort · arrivals](https://adapton.github.io/adapton-reports/045/arrivals.html#arrivals) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |

### Type checking

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [typecheck](https://adapton.github.io/adapton-reports/002) | Whole benchmark | Constraint | Unassessed | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [typecheck-rename-8](https://adapton.github.io/adapton-reports/002/#rename) | Component | Constraint | Unassessed | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [typecheck-rename-17](https://adapton.github.io/adapton-reports/002/#rename) | Component | Constraint | Unassessed | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Single-name scope · General](https://adapton.github.io/adapton-reports/026/#movie) | Whole benchmark | Polished | Evidence | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Single-name scope · Bespoke](https://adapton.github.io/adapton-reports/026/#movie) | Whole benchmark | Polished | Evidence | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Eight-name scope · General](https://adapton.github.io/adapton-reports/026/#paired) | Whole benchmark | Polished | Evidence | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Eight-name scope · Bespoke](https://adapton.github.io/adapton-reports/026/#paired) | Whole benchmark | Polished | Evidence | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [typecheck-scope](https://adapton.github.io/adapton-reports/011) | Whole benchmark | Audit | Unassessed | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [General chunking and trie widths](https://adapton.github.io/adapton-reports/011) | Whole benchmark | Evidence | Unassessed | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Direct binding reads](https://adapton.github.io/adapton-reports/003) | Whole benchmark | Evidence | Unassessed | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Hazel General and Bespoke](https://adapton.github.io/adapton-reports/017) | Whole benchmark | Evidence | Unassessed | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Hazel rename and scope](https://adapton.github.io/adapton-reports/004) | Reference | Audit | Unassessed | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Hazel sparse traversal and gaps](https://adapton.github.io/adapton-reports/007) | Reference | Audit | Unassessed | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Hazel summaries and browser replay](https://adapton.github.io/adapton-reports/009) | Reference | Audit | Unassessed | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Standing scope diagnostics](https://adapton.github.io/adapton-reports/036/#setup) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Hazel incremental statics](https://adapton.github.io/adapton-reports/037/#experimental-setup) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |

### Engine

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [Live DCG and obsolete readers](https://adapton.github.io/adapton-reports/015/#readers) | Component | Audit | Unassessed | Related · [Adapton][adapton] invalidation. Exact counter experiment open. |
| [Loop.reduce and trie paths](https://adapton.github.io/adapton-reports/019) | Component | Audit | Unassessed | Related · [Names][names] reduction. Trie diagnostic open. |
| [Direct signaling counts](https://adapton.github.io/adapton-reports/020/#costs) | Component | Audit | Unassessed | Related · [Adapton][adapton] invalidation. Exact counter experiment open. |

### Search

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [FIFO command replay](https://adapton.github.io/adapton-reports/020/#qbench) | Component | Evidence | Unassessed | Related · [Queues][queues] FIFO structures. Command replay open. |
| [Gnome Dig BFS](https://adapton.github.io/adapton-reports/020/#bfs) | Retired benchmark | Constraint | Unassessed | Family · [Traceable][trace] BFS on graphs. |
| [BFS on distinct boards](https://adapton.github.io/adapton-reports/020/#unique) | Component | Constraint | Unassessed | Family · [Traceable][trace] BFS on graphs. |
| [BFS · editable quadtree](https://adapton.github.io/adapton-reports/022/#rejoin) | Whole benchmark | Evidence | Unassessed | Family · [Traceable][trace] BFS on graphs. |
| [Dijkstra · editable quadtree](https://adapton.github.io/adapton-reports/022/#priority) | Whole benchmark | Evidence | Unassessed | Family · [Traceable][trace] Dijkstra. Distance and hop experiments differ. |
| [A* · editable quadtree](https://adapton.github.io/adapton-reports/022/#priority) | Whole benchmark | Constraint | Unassessed | Family · [Incremental A*][astar] changing paths. Different update algorithm. |
| [A* on a fork](https://adapton.github.io/adapton-reports/020/#levels) | Retired benchmark | Evidence | Unassessed | Family · [Incremental A*][astar] changing paths. Different update algorithm. |
| [Weighted A* comparisons](https://adapton.github.io/adapton-reports/020/#comparisons) | Whole benchmark | Constraint | Unassessed | Family · [Incremental A*][astar] changing paths. Different update algorithm. |
| [Dijkstra proposal trace](https://adapton.github.io/adapton-reports/020/#dijkstra) | Component | Evidence | Unassessed | Family · [Traceable][trace] Dijkstra. Distance and hop experiments differ. |
| [Split distance and hop](https://adapton.github.io/adapton-reports/020/#hop) | Component | Constraint | Unassessed | Family · [Traceable][trace] Dijkstra. Distance and hop experiments differ. |
| [Demand-driven distances · multiple agents](https://adapton.github.io/adapton-reports/022/#multi) | Whole benchmark | Evidence | Unassessed | Related · [Dynamic APSP][apsp] maintains all pairs. |
| [Directed transitive closure](https://adapton.github.io/adapton-reports/022/#closure) | Whole benchmark | Evidence | Unassessed | Family · [Dynamic closure][closure]. Related · [Large data][large] bounded reachability. |
| [Allocation sites · successive deletions](https://adapton.github.io/adapton-reports/022/#sites) | Whole benchmark | Evidence | Unassessed | Related · [Points-to][pta]. Seed and copy constraints only. |
| [Two gnomes and all pairs](https://adapton.github.io/adapton-reports/020/#two-gnomes) | Planned | Planned | Unassessed | Related · [Dynamic APSP][apsp] maintains all pairs. |

### Spatial

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [Quadtree construction · uniform](https://adapton.github.io/adapton-reports/024/#fused) | Whole benchmark | Well polished | Evidence | Related · [Point sets][points] dynamic spatial subdivision. |
| [Quadtree construction · clustered](https://adapton.github.io/adapton-reports/024/#fused) | Whole benchmark | Well polished | Evidence | Related · [Point sets][points] dynamic spatial subdivision. |
| [Quadtree hits and intersections](https://adapton.github.io/adapton-reports/018) | Component | Constraint | Unassessed | Open · no verified matching intersection workload. |
| [Nearest neighbors and lazy buckets](https://adapton.github.io/adapton-reports/018) | Component | Evidence | Unassessed | Family · [Distance browsing][near] incremental nearest neighbors. |
| [Geo19 insert and remove](https://adapton.github.io/adapton-reports/019) | Component | Evidence | Unassessed | Related · [Point sets][points] dynamic spatial subdivision. |
| [Geo19 move, replace and swap](https://adapton.github.io/adapton-reports/019) | Component | Audit | Unassessed | Related · [Point sets][points] dynamic spatial subdivision. |

### Geometry

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [QuickHull · earlier global iterator](https://adapton.github.io/adapton-reports/021/#clouds) | Retired benchmark | Constraint | Unassessed | Family · [SAC][sac], [CEAL][ceal], [compiler][compiler] and [Names][names] QuickHull. See [ΔML][delta] for CIRCLES. Input laws and output construction differ. |
| [QuickHull · chunked y-coordinates](https://adapton.github.io/adapton-reports/021/#heights) | Stale component | Constraint | Unassessed | Family · [SAC][sac], [CEAL][ceal], [compiler][compiler] and [Names][names] QuickHull. See [ΔML][delta] for CIRCLES. Input laws and output construction differ. |
| [QuickHull · isolated pivots · Gaussian](https://adapton.github.io/adapton-reports/022/#no-append) | Whole benchmark | Well polished | Unassessed | Family · [SAC][sac], [CEAL][ceal], [compiler][compiler] and [Names][names] QuickHull. See [ΔML][delta] for CIRCLES. Input laws and output construction differ. |
| [QuickHull · isolated pivots · uniform disk](https://adapton.github.io/adapton-reports/022/#no-append) | Whole benchmark | Well polished | Unassessed | Family · [SAC][sac], [CEAL][ceal], [compiler][compiler] and [Names][names] QuickHull. See [ΔML][delta] for CIRCLES. Input laws and output construction differ. |
| [QuickHull · isolated pivots · circle](https://adapton.github.io/adapton-reports/022/#no-append) | Whole benchmark | Constraint | Unassessed | Family · [SAC][sac], [CEAL][ceal], [compiler][compiler] and [Names][names] QuickHull. See [ΔML][delta] for CIRCLES. Input laws and output construction differ. |
| [QuickHull iterator · Gaussian](https://adapton.github.io/adapton-reports/021/#pivot-stream) | Whole benchmark | Evidence | Unassessed | Family · [SAC][sac], [CEAL][ceal], [compiler][compiler] and [Names][names] QuickHull. See [ΔML][delta] for CIRCLES. Input laws and output construction differ. |
| [QuickHull iterator · uniform disk](https://adapton.github.io/adapton-reports/021/#pivot-stream) | Whole benchmark | Evidence | Unassessed | Family · [SAC][sac], [CEAL][ceal], [compiler][compiler] and [Names][names] QuickHull. See [ΔML][delta] for CIRCLES. Input laws and output construction differ. |
| [QuickHull iterator · circle](https://adapton.github.io/adapton-reports/021/#pivot-stream) | Whole benchmark | Constraint | Unassessed | Family · [SAC][sac], [CEAL][ceal], [compiler][compiler] and [Names][names] QuickHull. See [ΔML][delta] for CIRCLES. Input laws and output construction differ. |
| [QuickHull · recursive destinations](https://adapton.github.io/adapton-reports/023/#quickhull-play) | Whole benchmark | Evidence | Unassessed | Family · [SAC][sac], [CEAL][ceal], [compiler][compiler] and [Names][names] QuickHull. See [ΔML][delta] for CIRCLES. Input laws and output construction differ. |

### Linear algebra

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [Dense matrix multiplication · edit A](https://adapton.github.io/adapton-reports/022/#matrix-scale) | Whole benchmark | Well polished | Unassessed | Family · [GEMM][gemm] dense product. [Names][names] executes multiplication in IMP. |
| [Dense matrix multiplication · edit B](https://adapton.github.io/adapton-reports/022/#matrix-scale) | Whole benchmark | Well polished | Unassessed | Family · [GEMM][gemm] dense product. [Names][names] executes multiplication in IMP. |
| [Sparse matrix multiplication](https://adapton.github.io/adapton-reports/022/#matrix-scale) | Whole benchmark | Evidence | Unassessed | Family · [SpGEMM][sp] sparse × sparse. Related · [Large data][large] matrix–vector iteration. |

### Logic and dependencies

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [Tabled Datalog · Share](https://adapton.github.io/adapton-reports/035/#logic-status) | Whole benchmark | Evidence | Unassessed | Related · [Dynamic closure][closure]. Acyclic tabled queries. |
| [Tabled Datalog · Swap](https://adapton.github.io/adapton-reports/035/#logic-status) | Whole benchmark | Evidence | Unassessed | Related · [Dynamic closure][closure]. Acyclic tabled queries. |
| [Tabled Datalog · Hidden](https://adapton.github.io/adapton-reports/035/#logic-status) | Whole benchmark | Evidence | Unassessed | Related · [Dynamic closure][closure]. Acyclic tabled queries. |
| [Tabled Datalog · Switch](https://adapton.github.io/adapton-reports/035/#logic-status) | Whole benchmark | Evidence | Unassessed | Related · [Dynamic closure][closure]. Acyclic tabled queries. |
| [Moving forest · named sites](https://adapton.github.io/adapton-reports/035/#forest-replay) | Component | Evidence | Unassessed | Related · [Names][names]. Dynamic predecessors. |
| [Moving forest · stable tree](https://adapton.github.io/adapton-reports/035/#forest-root) | Whole benchmark | Evidence | Unassessed | Related · [Names][names]. Dynamic predecessors. |
| [Moving forest · Indexed K3](https://adapton.github.io/adapton-reports/035/#forest-submission) | Whole benchmark | Well polished | Unassessed | Related · [Names][names]. Dynamic predecessors. |
| [Moving forest · Compact K3](https://adapton.github.io/adapton-reports/035/#forest-compact) | Whole benchmark | Well polished | Unassessed | Related · [Names][names]. Dynamic predecessors. |

### Simulations

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [Water table](https://adapton.github.io/adapton-reports/038/#model) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |

### Anderson circuits

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [List contraction](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [BST filter](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Local material](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Global light](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Clustered RC](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Scattered RC](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Random RC](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Forest cut/link](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Nearest mark](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Mixed path](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Connectivity](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [MSF insertion](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Minimum cut](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Two-respecting cut](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [List splice](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Forest roots](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [LCA](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Bipartite window](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Cycle-free window](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Greedy tree](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Randomized tree](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |

### Anderson clients

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [String fingerprint](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Spellcheck](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Comb blocks](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Ordered tree moves](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Changing forest links](https://adapton.github.io/adapton-reports/039/#coverage) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Component root lookup](https://adapton.github.io/adapton-reports/040/#setup) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Blocked observations](https://adapton.github.io/adapton-reports/041/#setup) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Batched publication](https://adapton.github.io/adapton-reports/042/#setup) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |

### Demand

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [Market switch](https://adapton.github.io/adapton-reports/043/#switch) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |

### Sequences

| Experiment | Role | OCaml | Rust | Earlier work |
|---|---|---|---|---|
| [Mrope reduction](https://adapton.github.io/adapton-reports/044/#sum-size) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |
| [Mrope filtering](https://adapton.github.io/adapton-reports/044/#filter-size) | Whole benchmark | Unassessed | Unassessed | Open · literature review pending. |

### Browser OCaml (js_of_ocaml)

| Experiment | Browser grade | Earlier work |
|---|---|---|
| [Reverse chunked list](https://adapton.github.io/adapton-reports/028/#reverse) | Evidence | Family · [CEAL][ceal], [compiler][compiler], [Names][names] and [SAC][sac] reversal. |
| [mergeSort-tree · Full demand (100%)](https://adapton.github.io/adapton-reports/028/#sort) | Evidence | Family · [Adapton][adapton], [CEAL][ceal], [compiler][compiler], [Traceable][trace] and [Large data][large] merge sort. |
| [Single-name scope · General](https://adapton.github.io/adapton-reports/028/#scope-general1) | Evidence | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Single-name scope · Bespoke](https://adapton.github.io/adapton-reports/028/#scope-bespoke1) | Evidence | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Eight-name scope · General](https://adapton.github.io/adapton-reports/028/#scope-general8) | Evidence | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Eight-name scope · Bespoke](https://adapton.github.io/adapton-reports/028/#scope-bespoke8) | Evidence | Related · [Type rules][types] §6 incremental checking. Different language and scope edits. |
| [Quadtree construction · uniform](https://adapton.github.io/adapton-reports/028/#quad) | Evidence | Related · [Point sets][points] dynamic spatial subdivision. |
| [Quadtree construction · clustered](https://adapton.github.io/adapton-reports/028/#cluster) | Evidence | Related · [Point sets][points] dynamic spatial subdivision. |
| [Moving forest · Indexed K3, large](https://adapton.github.io/adapton-reports/035/#forest-submission) | Well polished | Related · [Names][names]. Dynamic predecessors. |
| [Moving forest · Compact K3, medium and large](https://adapton.github.io/adapton-reports/035/#forest-compact) | Well polished | Related · [Names][names]. Dynamic predecessors. |

<!-- end inventory -->

## Reading the earlier experiments

| Source | Covered here | Candidates below |
|---|---|---|
| [Traceable Data Types][trace], §6, Tables 2–4 and Figures 11–13 | BFS and Dijkstra, plus comparisons with merge sort and quicksort. Our quadtree searches answer a route query. The paper returns all distances from one source. | Single-source distance maps, heapsort, dot product, list intersection, Huffman construction, interval stabbing, Graham scan and kinetic hulls |
| [Functional Programming for Dynamic and Large Data][large], §8 | Merge sort. Our reduction component is related to the blocked list experiments. The matrix benchmark is a different computation from PageRank. | Map, parity partition, modular reduction, word count, PageRank, connected components and two-hop reach estimates |
| [CEAL][ceal], PLDI 2009, Table 1 | Reverse, quicksort, merge sort and QuickHull | Filter, map, minimum, sum, planar diameter, distance between convex objects, expression trees and tree contraction |
| [Self-Adjusting Computation with Delta ML][delta], AFP 2008, published 2009, §§4–6 | QuickHull is a subroutine in the worked CIRCLES example. | Interactive diameter with independent drawing and geometry dependencies |
| [Compiling Self-Adjusting Programs with Continuations][compiler], ICFP 2008, Table 1 and ray tracer | The related compiler evaluation includes reverse, both sorts and QuickHull. | Filter, map, minimum, sum, diameter and ray tracing |

The last two rows distinguish the ΔML tutorial from the empirical compiler paper. The graph closure and IMP proposals below extend the reading list. The 2014 social-circle experiment estimates a count within two hops. Full directed closure answers exactly which vertices are reachable at any distance.

## How the benchmark suite grows with each release

After the near-term graph and static-analysis experiments, use the following sequence for v8. Repeat it for each subsequent standard. Promotion is a review of the best available examples at the time of release. Keep established tests, document replacements and leave exploratory workloads in the reports until their contracts are clear.

1. **Start with the literature and choose the release cohort.** For each release, identify an application domain or behavior the suite still misses. Look first at the [published benchmark comparison](#reading-the-earlier-experiments). Record what the original experiment demanded and which assumptions our version changes. Favor additions that teach users something new. Freeze a dashboard snapshot and review whole benchmarks graded Well polished or Polished in at least one implementation. Keep OCaml and Rust performance grades independent. Record the exact input, distribution, edit schedule, stopping condition and output demand for every variant.
2. **Complete the Rust ports and finalize the OCaml and Rust histories.** Start with a small deterministic fixture per contract. Specify symbol generation, level cuts, memoized recursion, action order, invalidation, alignment, repair and final demand. Include the initial answer, an edit and restoration. Check outputs and histories separately. Resolve the first divergent event and document any permitted equivalence in the proposed standard. A later Rust crossover alone need not disqualify a faithful Rust implementation.
3. **Port to Lean for semantics.** Replay identical fixtures and compare answers and event histories with OCaml and Rust under the same rules. Collect neither timing nor space measurements in Lean.
4. **Document the pitfall before release.** Include a small reproducer, the expected history and a practical remedy or limitation in the design notes. For example, in [directed closure](https://adapton.github.io/adapton-reports/022/#closure) two reevaluations can conceal an entire ring traversal. Pair graph counts with rows processed. Conversely, 207 signals can lead to just one reevaluation when two routes support the same answer.
5. **Open the next standard PR** in [adapton-consensus](https://github.com/Adapton/adapton-consensus). Include the experimental histories, port revisions, replay commands, expected answers and comparison results. Identify unresolved divergences and exclusions. Keep timing studies and grades linked to the dashboard.

### Proposed first cohort

| Workload from Report 22 | Contract worth preserving |
|---|---|
| Reverse chunked list | A direct input edit, stable intermediate chunks and one full output demand |
| mergeSort-tree | Keep first chunk, 10%, 25%, 50% and full demand separate. Check that suffixes outside demand stay unforced according to the chosen lookahead rule. |
| Functional type checking | Both General and Bespoke, each with one and eight names. Include shadowing and compare each layout with its own counterpart in the other ports. |
| Quadtree construction | Guarded, fused publication with both a bucket update and a collapse followed by restoration |
| QuickHull | Isolated pivots with destination passing on Gaussian and disk samples. Include a pivot deletion. |
| Dense matrix multiplication | An A edit and a B edit at fixed dimensions, with one binary demand tree |

### Additional small history candidates

These exercise specific behavior. They retain their current performance grades.

- **Directed closure.** Pair removal of a redundant shortcut with removal of an essential arm in the same diamond. The former changes dependencies without changing the relation. Include a ring to check positive-length self-reachability.
- **Sparse matrix multiplication.** Delete the final contribution to an output coordinate, then restore it. Check sparse membership and omission of zeros independently of dense arithmetic.
- **Editable-quadtree Dijkstra.** Remove one of two equal-cost alternatives. Check whether distance and next-hop observations invalidate different dependents.

## Backlog

**Language work starts with static semantics.** Use [the functional type checker][tc] as the first case and points-to analysis for editable IMP as the second. Both answer editor questions before the program runs. The first graph experiment isolates the reachability problem needed by the second case. Neither requires a running IMP interpreter.

We already study incremental evaluation by hand when we write a benchmark against adapton-ml or adapton-rs. In each implementation we can choose the incremental seams, the places where a small change should stop propagating. A library implementation gives us a way to test those decisions one at a time. Record what the programmer knew at each seam and what we learned only by measuring. That distinction matters for a compiler.

These are proposed experiments. The structural probe has counts, but the entire editing workflow still needs a benchmark.

### Two editor benchmarks for static semantics

[Report 26](https://adapton.github.io/adapton-reports/026/) asks how much static information survives an edit to a typed functional program. Its counterpart for a pointer language asks which allocation sites each pointer **may** refer to after a source edit. Both start with named syntax and end with facts an editor can display. The functional example follows bindings and shadowing. Pointer assignments can send information around a cycle and back to an earlier use.

| Editor question | Existing type checker | Proposed IMP points-to analysis |
|---|---|---|
| What changed? | A definition or binding | An allocation or pointer assignment |
| What does a use show? | Its binding and type information | A set of possible allocation sites |
| What can stop repair? | The same relevant binding or type | The same set of reachable sites, even if its supporting paths changed |
| What should the DCG reveal? | Which later definitions depend on a changed binding | Which pointer facts lost their last justification |

#### Directed transitive closure · next experiments

[First OCaml sweep](https://adapton.github.io/adapton-reports/022/#closure) · The current implementation combines local strongly connected components and a binary demand tree. [Successive deletions](https://adapton.github.io/adapton-reports/022/#sites) compare both orientations and propagation from allocation sites. Next, handle insertions that introduce new cycles and connect copy constraints to editable IMP syntax.

Sources — December 21 graph discussion and [Krommidas and Zaroliagis][closure]. Compare with [the two-hop estimate][large] and our [distance queries](https://adapton.github.io/adapton-reports/022/#multi).

- Start with a directed graph of named vertices and edges. Demand the full nonempty-path relation through a single binary tree over chunked rows of reachable vertices. A query for just one source would be a separate benchmark.
- Use chains, diamonds, cycles and two strongly connected regions joined by one edge. Delete and restore an edge with an alternative path, then the only bridge. In the latter case many answers really change.
- Keep cyclic dependencies in the input graph. Try an acyclic sequence of memoized doubling rounds, unioning each relation with its composition until stable. A fresh traversal per source supplies a reference. Compare with a fresh bitset closure as well.
- Verify the entire relation separately. Count changed pairs alongside signals, reruns and rewritten chunks. Distinguish a large semantic change from a failure to reuse unchanged rows.

#### Points-to analysis for editable IMP

Sources — December 21 static-semantics proposal, [Report 26][tc] and [Lu et al.][pta]. The latter studies demand-driven CFL reachability. Our first experiment uses a smaller flow-insensitive, inclusion-based language. It can run before the interpreter exists.

```text
p := new()    // allocation site A
q := new()    // allocation site B
q := p        // copy edge p → q
r := p        // a second route to r
r := q
```

The editor displays the union of possible targets across the program. Initially r has {A, B}. Removing r := p leaves {A, B} via q. Then removing q := p leaves {B}. A repaired analysis has to remember the loss of the direct edge even though the first edit leaves the displayed answer unchanged. Restoring either route brings A back.

- Give statements, variables and allocation sites persistent identities. Translate an allocation into a seed fact and each copy into a directed edge. Include the seed variable itself when propagating its sites. Preserve duplicate statements as distinct sources of support.
- Start with one demand root for the full variable-to-sites map, a bounded-degree level tree and chunked sets. Keep the caret query as a separate demand contract. Rebuild with a fresh worklist for comparison.
- Test removal of the last seed feeding a cycle. Mutually supporting copies cannot justify a site on their own. Check a diamond, duplicate assignments, a bridge and a cycle against the fresh least fixed point.
- Add indirect loads and stores in a second stage. New alias facts can induce new copy edges. Removing the statement that justified an edge must also retract any unsupported consequences.
- For a replay, place syntax on the text plane, source chunks below, and constraints and inferred sets above. Show changed justifications separately from changed values. Report peak repair counts and changed facts per edit.

### Graph experiments from the papers

| Candidate | Source | Experimental challenges |
|---|---|---|
| BFS and Dijkstra · all destinations from one source | [Traceable][trace] §6 | Preserve distance ties, handle unreachable nodes and demand the complete dictionary. Compare single-edge and bridge edits on the same graphs. |
| Undirected connected components | [Large data][large] §8 | Keep component labels comparable across runs. Separate label churn from real splits. Compare single-edge edits with the paper’s vertex deletions. |
| Two-hop social circles | [Large data][large] §8 | Reproduce fixed-seed sketches and grouped edge edits. Handle deletion of the witness for a maximum. Check against exact small neighborhoods and report error. |

### Additional experiments from the papers

| Candidate | Source | Experimental challenges |
|---|---|---|
| Map and filter | [CEAL][ceal], [compiler][compiler], [Large data][large] for map | Time each separately. Preserve output chunk identities when a filter drops the boundary element. |
| Parity partition | [Large data][large] | Demand both output trees through one root and test migration between them. |
| Minimum, sum and modular sum | [CEAL][ceal], [compiler][compiler], [Large data][large] | Separate removal of a unique minimum from deletion of a tied value. Compare ordinary sum with sum modulo 100 under the same edits. |
| Word count | [Large data][large] | Keep token boundaries stable across edits and test skewed frequencies and last occurrences. |
| Heapsort | [Traceable][trace] | Separate queue repair from demanding the sorted stream. Stabilize equal priorities. |
| Vector dot product | [Traceable][trace] | Keep component pairs aligned. Specify reduction order and floating-point agreement. |
| List intersection | [Traceable][trace] | Preserve output order under duplicates and remove only the final support for a key. |
| Huffman tree | [Traceable][trace] | Break ties consistently and measure how far frequency changes move the tree. |
| Interval stabbing | [Traceable][trace] | Order coincident endpoints and queries for half-open intervals. Maintain all query counts through one root. |
| Graham scan | [Traceable][trace] | Reuse the QuickHull distributions. Distinguish repair of the sort from repair of the scan stack. |
| Kinetic hulls | [Traceable][trace] Fig. 13 | Start in 2D before the 3D experiment. Handle simultaneous events and compare equal simulation horizons. |
| Point-set diameter and CIRCLES | [CEAL][ceal], [compiler][compiler], [ΔML][delta] | Reuse the hull. Separate recoloring from changing geometry and removing a winning endpoint. |
| Distance between convex objects | [CEAL][ceal] | Track the closest features, including ties, overlap and loss of a witness. |
| Expression trees and tree contraction | [CEAL][ceal] | Measure leaf changes and structural edits separately. Preserve contraction identities and compare balanced and skewed trees. |
| Ray tracing | [compiler][compiler] | Separate local object changes from lighting changes. Demand a tiled image and check occlusion and reflections. |

### Matrix products with editable dimensions

Source — December 21 discussion of fan-out and [Report 22’s structural probe](https://adapton.github.io/adapton-reports/022/#matrix-demand). [Names][names] motivates persistent identities.

- Replace the fixture’s full axis scan with direct handles and local level-tree updates. Keep a separator stable when its original item disappears and measure the cost of accumulating empty separators.
- Maintain one root and at most two recursive child demands per branch. Measure input reader fan-out separately from outgoing demand edges.
- Insert and delete both old and new rows of A and columns of B. Test a paired insertion in the shared dimension separately, since it can change the entire product.
- Charge preparation and edits, verify row and column order, and compare with fresh dense and sparse implementations. Record the largest number of renamed tiles and the worst repair.

### Sparse matrix–vector iteration and PageRank

Source — [Chen, Acar and Tangwongsan][large], §8. This gives a closer comparison with their graph workload than matrix–matrix multiplication.

- Generate graphs with a documented degree distribution. Handle dangling vertices and changing normalization after an edge edit.
- Separate fixed iteration count from convergence to a tolerance. Check numerical agreement and demand the vector through a single tree root.
- Measure how far the change spreads per iteration, including highly connected vertices, against a fresh sparse iteration.

### Two agents in one editable world

Source — [Report 20’s two-gnome proposal](https://adapton.github.io/adapton-reports/020/#two-gnomes), [the distance batch](https://adapton.github.io/adapton-reports/022/#multi) and [dynamic all-pairs experiments][apsp].

- Advance both agents from the same snapshot. Define tie-breaking and collisions, then apply both actions together.
- Compare distant agents with overlapping searches. Distinguish the pairs actually demanded from a fully materialized all-pairs answer.
- Keep scene edits and agent decisions identical across clients. Identify the first edit where one agent invalidates the other’s route.

### Later · compiling incremental evaluation

Source — December 21 discussion of static semantics and library implementations, [design patterns](https://adapton.github.io/adapton-reports/design-patterns/) and [the ICFP compiler paper][compiler].

A generic interpreter sees the same loop form in a merge and in a type checker. Their reuse boundaries depend on different data. A merge can resume at a named output boundary if the two input cursors agree. A checker can stop propagating when the relevant bindings agree. A compiler could exploit these facts if it can infer them or receive them as annotations. Preserve the hand-written versions as references for that experiment.

- **Choose one recurring pattern.** Start with a named divide-and-conquer call and chunk-local loop. Record the stable symbol, the continuation state, the dependencies that justify reuse and the output demand contract.
- **Separate semantics from tuning.** Establish which identities, projections and equality tests preserve the answer. Sweep local level thresholds and measure active chunks separately for each runtime. Keep K and layout tunable when static information is insufficient.
- **Check generated code against the library version.** Compare answers and selected DCG histories on identical edits. Then measure startup, sustained crossing, per-edit speedup and peak repair counts against each language’s own fresh implementation. Look for changes in graph shape even when timings agree.

#### Deferred comparison · IMP interpreter

Source — [Incremental Computation with Names][names], IMP evaluation, and the December 21 discussion of the matrix benchmark. The current matrix experiments execute native multiplication. The interpreter would take the program itself as editable input.

- Start with a small loop and the paper’s matrix program. Separate changes to program text, such as swapping initializations, from changes to input data.
- Give syntax, store locations and dynamic loop iterations stable identities. Check that inserting a statement preserves reuse without confusing two executions of the same syntax.
- Demand the final observable store through one bounded-degree tree. Compare against a fresh interpreter executing the same program, with store preparation charged to both.
- Check final values and selected DCG histories separately from timing. Include an edit that changes the loop trip count.

## Papers

- [ΔML][delta] — Acar and Ley-Wild, *Self-Adjusting Computation with Delta ML* (AFP 2008, LNCS 5832, 2009).
- [Compiler][compiler] — Ley-Wild, Fluet and Acar, *Compiling Self-Adjusting Programs with Continuations* (ICFP 2008).
- [Closure][closure] — Krommidas and Zaroliagis, *An Experimental Study of Algorithms for Fully Dynamic Transitive Closure* (ESA 2005).
- [Points-to][pta] — Lu, Shang, Xie and Xue, *An Incremental Points-to Analysis with CFL-Reachability* (CC 2013).

- [SAC][sac] — Acar et al., *An Experimental Analysis of Self-Adjusting Computation* (2009).
- [CEAL][ceal] — Hammer et al., *CEAL: A C-Based Language for Self-Adjusting Computation* (2009).
- [Adapton][adapton] — Hammer et al., *Adapton: Composable, Demand-Driven Incremental Computation* (2014). See also the [technical report][tr], Figure 13, for varying demand.
- [Names][names] — Hammer et al., *Incremental Computation with Names* (2015). Distinguish collection algorithms from programs run inside IMP.
- [Large data][large] — Chen, Acar and Tangwongsan, *Functional Programming for Dynamic and Large Data with Self-Adjusting Computation* (2014).
- [Traceable][trace] — Acar et al., *Traceable Data Types for Self-Adjusting Computation* (2010).
- [Type rules][types] — Erdweg et al., *A Co-contextual Formulation of Type Rules and Its Application to Incremental Type Checking* (2015).
- [Queues][queues] — Okasaki, *Purely Functional Data Structures* (1996 dissertation).
- [Incremental A*][astar] — Koenig and Likhachev, NeurIPS 2001.
- [Dynamic APSP][apsp] — Demetrescu, Emiliozzi and Italiano, *Experimental Analysis of Dynamic All Pairs Shortest Path Algorithms*.
- [Point sets][points] — Acar et al., *Parallelism in Dynamic Well-Spaced Point Sets* (2011).
- [Distance browsing][near] — Hjaltason and Samet, *Distance Browsing in Spatial Databases* (1999).
- [GEMM][gemm] — Goto and van de Geijn, *Anatomy of High-Performance Matrix Multiplication* (2008).
- [SpGEMM][sp] — Buluç and Gilbert, *Parallel Sparse Matrix-Matrix Multiplication and Indexing: Implementation and Experiments* (2012).

[delta]: https://software.imdea.org/~rleywild/publications/afp08/afp08.pdf
[compiler]: https://software.imdea.org/~rleywild/publications/icfp08/icfp08.pdf
[tc]: https://adapton.github.io/adapton-reports/026/
[closure]: https://www.ceid.upatras.gr/webpages/faculty/zaro/pub/conf/C41-esa2005-dyn-tc.pdf
[pta]: https://www.cse.unsw.edu.au/~jingling/papers/cc13.pdf
[sac]: https://www.cs.cmu.edu/~guyb/papers/ABBHT09.pdf
[ceal]: https://www.cs.umd.edu/~hammer/pldi09/pldi09.pdf
[adapton]: https://matthewhammer.org/adapton/
[tr]: https://www.cs.tufts.edu/~jfoster/papers/cs-tr-5027.pdf
[names]: https://www.cs.tufts.edu/~jfoster/papers/nominal-adapton.pdf
[large]: https://doi.org/10.1145/2628136.2628150
[trace]: https://www.cs.cmu.edu/~blelloch/papers/ABLT10.pdf
[types]: https://www.pl.informatik.uni-mainz.de/files/2019/04/cocontextual-type-checking.pdf
[queues]: https://www.cs.tufts.edu/~nr/cs257/archive/chris-okasaki/dissertation.pdf
[astar]: https://papers.neurips.cc/paper_files/paper/2001/file/a591024321c5e2bdbd23ed35f0574dde-Paper.pdf
[apsp]: https://www.diag.uniroma1.it/demetres/experim/dsp/dsp.pdf
[points]: https://home.ttic.edu/~cotter/projects/dynamic_wsp/papers/parallel_spaa11.pdf
[near]: https://www.cs.umd.edu/~hjs/pubs/incnear2.pdf
[gemm]: https://www.cs.utexas.edu/~flame/books/ACMTOMS.pdf
[sp]: https://people.eecs.berkeley.edu/~aydin/spgemm_sisc12.pdf

## Maintaining the index

Maintain [the live catalog](reports/benchmarks/catalog.json) following the [dashboard guide](reports/benchmarks/README.md). Preserve Report 022 as a historical snapshot. Run `python3 tools/update_benchmarks.py` to regenerate the tables and `python3 tools/update_benchmarks.py --check` to detect drift. Add literature matches in the script. Edit the backlog and bibliography here.
