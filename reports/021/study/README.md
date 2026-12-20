# Reproduce Report 021

> **Before reuse for polish** — Start with [the single pivot stream](scaling/README.md). local.sh merges arrays and is an alternative only. cloud.sh is the earlier global comparison. Remove a point, demand, restore that same point and demand again. The earlier strip, height, tournament and comparison scripts change coordinates. Preserve them for historical reproduction only. For per-action timing with both fresh controls see [paired.sh](../../022/study/paired.sh). See the [workload guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md).

Use OCaml 5.3.0, Python 3 and [adapton-ml e8ee5d4](https://github.com/Adapton/adapton-ml/commit/e8ee5d4915668745a8e7253fe51c49997ae66a23). From this directory run `ML=/absolute/path/to/adapton-ml bash run.sh`. Each run starts an empty graph and collects the complete closed output. A wrong answer stops the sweep. The driver writes run totals and a combined times.csv. The published per-workload time files have the same rows. Run `python3 summary.py` to regenerate data.json from either form. The report embeds that JSON in the script element with id measurements.

The CSV files have no header. All times are CPU microseconds.

    runs.csv
    seed,n,workload,level,rep,variant,initial_us,edits_us,signals,reevaluations,misses,checks,gets,puts,chunks,max_chunk

    times-*.csv
    seed,n,workload,level,rep,variant,cumulative_us_0,...,cumulative_us_128

Rep 0 counts edit work without history. Ignore its times. Reps 1–5 time the same sequence without history or counts. Zero counter fields in timing rows mean disabled. Fresh has no engine counts or chunks. The first answer includes construction from prepared input. Each later sample includes the edit and full output traversal. Clock sampling and the preceding edits’ equality checks are included. The run totals include the final equality check as well. Count totals sum three seeds. At each edit the plotted cumulative CPU time is the median across repeats for each seed and then the median across seeds. The last value in each time series supplies the reported final time.

The benchmark is adapted from Report 020's hull input generator and oracle. Small means alternating unit offsets to independently selected interior x positions. Jump replaces a height and extreme makes each new height a global maximum or minimum. At fixed x order the input chunk identities and lengths are shared by all seeds at a size and level. Counts exclude the build. The engine counts top-level reads even though it retains no top-level edges in performance modes.

## Output iterator and full demand

With the same compiler and checkout, run `ML=/absolute/path/to/adapton-ml bash iter.sh`. The script takes the shared input, oracle and geometric operations from quick.ml, adds the long-output arc, and links iterator.ml. Run `python3 iter_summary.py` to reproduce the tables.

    iterator.csv
    seed,n,workload,input_level,output_level,client,rep,vertices,initial_chunks,largest_chunk,build_us,clean_ns,edits_us,clean_forces,edit_forces,signals,reevaluations,checks,initial_nodes,initial_edges

Use rep 0 for counters and graph sizes only. The other five runs use Timing mode. Each clean time divides the total for 5,000 requests by 5,000. Build and edits demand complete results without flattening. The counter run exports after each demand to check the closed order and exact coordinates against gift wrapping, outside the recorded counters. This is a different contract from the original runs.csv experiment. The number of chunks and maximum length are computed from the initial oracle sequence and occurrence levels. Cons uses one record per point and ignores the output level field.

## Repair diagnosis

Run `ML=/absolute/path/to/adapton-ml bash repair.sh` in this directory. This uses the same prepared workloads as iter.sh, with input level 7. Flat and Tree call the original implementations. Narrow is a local copy of the Tree builder that passes only the next thunk in place of the entire chunk in the first recursive call. The forced leaf still contains the full output. The experiment leaves the library unchanged.

The script runs four passes.

1. History records the first three arc edits at each output level for seed 12345. The files arc-{0,2,4,6}.csv contain selected DCG events from these runs. Each row has seed, scenario, output level, client, edit, engine meta-time, phase, action, edge ID (0 for node events), source, target. Here is the observer. Force means a cached force began, possibly followed by repair. Miss is an uncached force. Begin, reuse and rerun mark the start and two outcomes of repair. Version is Add_node. Signals and alignments retain the original edge IDs. Setup, export and unrelated event types are omitted. Run e.g. `ML=/path/to/adapton-ml bash repair.sh 12345 256 arc 7 history 2 3` for a single file.
2. Performance with no history checks full answers after each count snapshot and saves repair-counts.csv. Columns match edit-samples.csv through demandReaders. Puts exclude the one external edit. The changed flag compares complete coordinates with the preceding answer.
3. Timing disables counters and history. repair-time.csv has seed, scenario, output level, client, repetition (0–8), CPU microseconds for all 128 edits. Runs rotate the client order. Timing excludes setup, clean warm-up and export.
4. probes.py inserts seven additional direct counters into disposable engine and benchmark copies. No timings come from these copies. probes.csv holds the five run identifiers through edit, then dirtyScan (individual edge tests inside any_signaled), repairForces (recursive force_slot entries on behalf of an existing edge), repairWalk (entries visited in repair's walk, including clean entries), championVisits and filterVisits (points scanned inside executed kernels), expanded (Hull tasks visited, including memo hits), and emitted (points appended to output buffers). The original counters must match the uninstrumented count run byte for byte.

The generated repair-counts.csv and probes.csv are local intermediates. repair_summary.py checks the previous iterator counts for both existing clients and compares selected event totals to the direct counts, reporting signal differences separately. It writes edit-samples.csv for the 36 traced edit/client combinations and repair-summary.csv for all 108 seed/level/workload/client combinations. Each summary row gives the median of nine times and totals over a single 128-edit count replay. The report takes the median of each column across the three seeds. Individual columns can have different median seeds.

## Farthest-point tournament

Run `ML=/absolute/path/to/adapton-ml bash tour.sh` with the same checkout and OCaml 5.3.0. The script builds two native executables. tour_build.py reuses the point generator, oracle, reduction and iterator, inserting tournament.ml inside the existing level-7 leaves. The ordinary level-tree joins stay in place. tour_run.ml fixes the consumer to Tree at output level 2. The arc generator matches iter.sh.

The count process runs first. The second executable omits the point probes and runs with engine counts and history disabled. Each of the eight settings occupies each timing position once per seed and workload. The level stays constant through a graph's lifetime. Every counted run verifies the ordered closed hull against gift wrapping after the build and after every edit, outside counter snapshots. Output export is excluded from the timing run.

The four headerless CSV files use these columns. In the filenames below, .log also denotes comma-separated text. Level -1 means the original scan. Levels 0 through 6 refine only the maximum reduction. Rep 0 contains counts, reps 1–8 contain CPU times in microseconds. Ignore times in count rows and the zero counters in timing rows.

    tour-count.csv and tour-timed.csv
    case,seed,level,rep,build_us,edits_us,nodes,edges,gets,forces,signals,checks,reruns,misses,alignedRepairs,puts,visits,leaderReads,newJoins,buildVisits,buildLeaves,largestLeaf,buildLeaderReads,buildJoins,buildLosingReads

    tour-count.log
    level,edit,x,gets,forces,signals,checks,reruns,misses,alignedRepairs,puts,visits,leaderReads,newJoins

    tour-timed.log
    case,seed,level,rep,cumulative_us_1,...,cumulative_us_128

The count log covers the first three arc edits for seed 12345. Nodes and edges cover the initial graph. Gets through newJoins are totals over the 128 edits including publication. Visits count candidate iterations in executed champion scans, excluding gap searches. Leader reads count exact height reads when a candidate takes the lead. A losing read is one of those reads for a point other than the final segment winner. Its unit is a point within a particular segment, so a point can contribute repeatedly. Joins count extra internal matches executed inside the original leaves. BuildLeaves counts executed terminal scans across all initial segments. The maximum and realized mean leaf sizes refer to those scans.

Run `python3 tour_summary.py` to verify count and timing consistency and regenerate tour.json, embedded as tournamentData in the report. The baseline counts are checked against repair-summary.csv. Each plotted point uses the median of the eight runs per seed and then the median across seeds. For even samples the median averages the two central values. Counts use the median across seeds. Build, edits and total are aggregated independently.
## Peek and verify

Run `ML=/absolute/path/to/adapton-ml bash peek.sh`. This uses the checkout above, quick.ml, iterator.ml and tournament.ml. The driver first exercises ties and undo. Then it runs a counted replay with gift wrapping after every demand, followed by 10 rotated timings per method and seed. Neither executable collects history. Use `python3 peek_summary.py` for the table and cross-checks against tour-count.csv. Recompute each cumulative point by taking the median over repetitions then over seeds.

    peek-count.csv and peek-timed.csv
    workload,seed,method,rep,build_us,edits_us,nodes,edges,gets,forces,signals,checks,reevaluations,misses,aligned,puts,readers_scanned,build_peeks,build_tests,build_exact,build_losing_exact,build_expansions,edit_peeks,edit_tests,edit_exact,reserved,reserved
    peek-timed.log
    workload,seed,method,rep,cumulative_us_1,...,cumulative_us_128
    peek-count.log
    method,point,gets,forces,signals,checks,reevaluations,misses,aligned,puts,readers_scanned,peeks,tests,exact,reserved,reserved

Use only times from timed rows and counters from count rows. Nodes and edges are measured at build. Engine counters span the 128 edits. Probe counts concern farthest-point selection only. The first-edit log is the arc, seed 12345. The scan and t5 controls use running leaders. Leaf and leaf5 verify local winners at levels 7 and 5. Segment verifies one winner across all surviving chunks. The tournament driver now clears its temporary list of exact reads between variants. We replayed the 72 count rows and retained the original Timing series.
## Matched tournament sweep

Run `ML=/absolute/path/to/adapton-ml bash levels.sh`. This reuses the peek driver, so keep peek_build.py, peek_run.ml and the same dependencies alongside levels.py. Methods scan0 through scan7 and peek0 through peek7 use the indicated local symbol threshold, with 7 retaining the original leaf. The 16 methods rotate over 16 timing positions. levels-count.csv, levels-count.log and levels-timed.csv have the corresponding peek schemas. Only endpoint timings are used. Run `python3 levels_summary.py` to check the controls against tour-count.csv and peek-count.csv and produce levels.json for lvData. Rows are indexed by workload, method and level.

    build_us,edits_us,total_us,mean_leaf,max_leaf,edges,build_exact,build_losing,gets,signals,checks,reruns,misses,peeks,tests,exact,total_us_12345,total_us_12346,total_us_12347

Leaf sizes use the matching tournament traversal, checked against the initial peek and exact counts. The first 16 fields are independent medians across seeds.

## Larger clouds and independent checks

Use the same ML checkout. Start with timing only. Each executable invocation uses its own graph and process. Sizes are counts of points, including endpoints. Inputs already have increasing x. This pilot uses seed 12345, uniform random integer heights in −10,000 through 10,000, level 7 input, level 6 Peek and Tree output at level 2.

    bash large.sh 10000 50000 100000 1000000
    CASE=small bash large.sh 10000 50000 100000 1000000

MODES can select time (Adapton), fresh (plain QuickHull) or chain (plain monotone chain). Run a separate counted check only after timing. No event history is collected in either phase.

    MODES=count bash large.sh 10000 50000 100000 1000000
    CASE=small MODES=count bash large.sh 10000 50000 100000 1000000

large.csv and nudge.csv supply the timing rows. Ignore the preliminary count rows in large.csv, which checked against monotone chain. verify.csv and nudge-check.csv are direct counted replays with linear verification. For a standalone history regression run bash large_history.sh. It compares all serialized events, node versions and edge records against large-example.json (32 points and two replacements). That fixture records this version’s behavior. It tests reproducibility, not independent semantic correctness or cross-language agreement.

    points,seed,case,edits,mode,leaves,longest_leaf,closed_length,initial_nodes,initial_edges,build_us,edits_us,peak_KiB,gets,forces,signals,checks,reevaluations,misses

Use clock and peak fields only from timing rows. Use graph and counter fields only from the direct count rows. Process high-water RSS includes input preprocessing. Construction includes the input tree and full first demand but excludes static names, data generation, diagnostic leaf statistics and initial coordinate export. Adapton demands the entire output tree after each edit. The two plain clients construct a closed list. No explicit export traversal is charged to Adapton.

## Paged heights and shuffled planar clouds

Use the ML checkout above. Run the timing commands first. The four sizes are 10000 50000 100000 1000000. Each invocation of the benchmark executable starts fresh. Height experiments retain the earlier fixed x order, seeds and height workloads. The scalar control uses the same driver and storage as before. K3, K5 and K7 partition height cells using local symbol levels, including both endpoints.

    bash heights.sh 10000 50000 100000 1000000 >height-time.csv
    MODE=count bash heights.sh 10000 50000 100000 1000000 >height-count.csv
    MODE=verify LEVELS="3 5 7" bash heights.sh 10000 50000 100000 1000000 >height-verify.csv
    bash height_history.sh
    python3 height_edges.py

The height driver records rows with these fields.

    n,case,height_level,phase,cells,longest,initial_nodes,initial_edges,build_us,edits_us,peak_KiB,gets,forces,signals,checks,reruns,misses,readers_scanned

−1 means scalar. Only use clocks and peak RSS in time rows, graph and counts in count rows. A verify row is emitted after all 129 closed answers pass the ordered linear check. The scalar data already had that check in verify.csv and nudge-check.csv. The history regression compares two separate raw fixtures byte for byte, then height_edges.py compares non-put records across them after translating indexed targets to point IDs. Versions, timestamps and edge IDs differ. The projected test, result, source name, logical target and status must agree.

The planar comparison uses 10000 points per seed. The three time files alternate execution order. The drivers reuse the same iterator and level-tree filters. cloud_build.py specializes the geometry and membership cells in a temporary directory. cloud.ml fixes the two x-extrema and shuffles input order. Each trial removes one of 64 distinct nonendpoints and restores it before proceeding. Projected heights stay fixed. The first filter reads an input membership array per level-7 leaf. The removal publishes a filtered array and restoration republishes the saved original. Fresh uses an active mask. Clock times include these changes and a complete demand each time. For plain execution the closed coordinate list is constructed. Adapton demands the output tree with no export in the timed path. Times exclude random generation, extreme selection, name construction, and oracle calls.

    bash cloud.sh 10000 >remove-time.csv
    MODE="fresh time" bash cloud.sh 10000 >remove-time2.csv
    bash cloud.sh 10000 >remove-time3.csv
    MODE=count bash cloud.sh 10000 >remove-count.csv
    MODE=verify bash cloud.sh 10000 >remove-verify.csv
    MODE=sample bash cloud.sh 10000 >geometry.csv
    bash cloud_history.sh | cmp cloud-history.txt -
    python3 analyze_cloud.py

Cloud CSV columns are

    n,seed,shape,phase,edits,build_us,remove_us,restore_us,hull_vertices,nodes,edges,initial_filter_visits,initial_retained,initial_pivot_visits,initial_expansions,first_drop,remove_counts...,restore_counts...
    counts: filter_visits,retained,pivot_visits,expansions,gets,signals,checks,reruns,misses,readers_scanned,forces

Each directional sum spans 64 actions. first_drop includes the two pivots, so subtract two to count interior eliminations. The three sample dumps report seed, shape, index, x, y, on_hull, chosen_for_removal, still_candidate and pivot. analyze_cloud.py checks the measurement grid and writes aggregate data. Only MODE=count instruments the filter and pivot kernels. MODE=verify checks the complete cyclic sequence against an independently sorted monotone chain, including every restoration. The small-history pass compares two serializations of the same 32-point instance per shape, then emits checksums in Gaussian, disk, circle order.

The circle generator uses a random phase and one randomly jittered angle per sector, then rounds to the integer grid. This protects spacing for the tested 10K inputs. Increasing n with the same radius can cause collinearities. Check that every point remains extreme before interpreting a larger circle run.

## Local QuickHull removal and restore

Same shuffled inputs and seeds as the planar experiment above. A fixed gap tree uses the rightmost maximum on ties. One integer per leaf selects the single excluded ID (−1 for none). Each leaf runs QuickHull, then internal nodes merge pairs of upper and lower chains. The plain static client uses exactly the same leaves, gaps and merge routine. Its depth column is unused. The level, distribution, seeds and timings identify each sample.

    for i in 1 2 3;do bash local.sh >local-$i.csv;done
    MODE=counts WORK=1 bash local.sh >work.csv
    MODE=check bash local.sh >local-check.csv
    MODE=trace SEEDS=12345 LEVELS=7 CASES=circle N=512 EDITS=2 bash local.sh | cmp local-history.json -
    python3 analyze_local.py

Timing rows give shape, seed, K, method, number of leaves, longest leaf, depth, build CPU µs and one CPU µs field per edit. Odd steps remove, even steps restore. The static and time rows both include layout construction. Check rows are only completion records. Work rows give shape, seed, K, leaves, longest leaf, depth, step, point, gets, forces, signals, checks, reruns, misses, reader visits, puts, chain entries processed by joins, and leaf input slots rescanned. Direct count-only and extended work rows agreed in all common columns. The fixture captures a single circle pair and is checked for repeatability. Only the current paired edit is supported. The result handle is a pair of fully computed arrays. A comparison of array values or a merge during repair can still take linear time.
