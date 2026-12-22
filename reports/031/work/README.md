# Report 031 merge-sort replay

The implementation repositories own both executable clients and their drivers. Run tools/report030/work/run.py at the corresponding pinned revision. Download replay.log from each work job into separate directories. From reports/031 run

    python3 work/analyze.py ml path/to/ocaml/replay.log
    python3 work/analyze.py rs path/to/rust/replay.log
    python3 work/analyze.py
    python3 work/tables.py

To reuse the archived results run just the last two commands. Each JSON line records check or time, seed, rotation index, method and trace. The methods are adapton, structural (OCaml) or incremental (Rust) for structural equality, physical for identity and packed for the OCaml structural integer control. The packed control is an adapter experiment. Only the original clients carry the Report 022 rating.

A time trace has 129 cumulative nanosecond readings beginning with the first demand. Subtract adjacent timestamps for an edit. P95 is the sorted value at zero-based floor(0.95 times the number of samples). In the edit explorer and conditional medians, take the median over rotations at each seed and edit first. Keep setup and all controls in the same job per language.

A check trace contains 128 records in order after the opening verification. Each record lists the edited slot (zero based), merge calls, items emitted, published copies, leaf input slots scanned, run cutoff tests, equal runs, engine value comparisons and allocated bytes. Inapplicable counters are stored as zero. Match a record by seed and edit index. Its timing comes from a separate process. The full independent ordering check runs after the counters are read.
