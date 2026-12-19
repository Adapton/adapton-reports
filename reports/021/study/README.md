# Reproduce Report 021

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
