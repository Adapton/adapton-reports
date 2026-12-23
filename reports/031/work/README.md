# Report 031 merge-sort replay

The implementation repositories own both executable clients and their drivers. Run tools/report030/work/run.py at the corresponding pinned revision. Download replay.log from each work job into separate directories. From reports/031 run

    python3 work/analyze.py ml path/to/ocaml/replay.log
    python3 work/analyze.py rs path/to/rust/replay.log
    python3 work/analyze.py
    python3 work/tables.py

To reuse the archived results run just the last two commands. Each JSON line records check or time, seed, rotation index, method and trace. The methods are adapton, structural (OCaml) or incremental (Rust) for structural equality, physical for identity and packed for the OCaml structural integer control. The packed control is an adapter experiment. Only the original clients carry the Report 022 rating.

A time trace has 129 cumulative nanosecond readings beginning with the first demand. Subtract adjacent timestamps for an edit. P95 is the sorted value at zero-based floor(0.95 times the number of samples). In the edit explorer and conditional medians, take the median over rotations at each seed and edit first. Keep setup and all controls in the same job per language.

A check trace contains 128 records in order after the opening verification. Each record lists the edited slot (zero based), merge calls, items emitted, published copies, leaf input slots scanned, run cutoff tests, equal runs, engine value comparisons and allocated bytes. Inapplicable counters are stored as zero. Match a record by seed and edit index. Its timing comes from a separate process. The full independent ordering check runs after the counters are read.

## Rust storage controls

Run python3 tools/report030/work/storage.py in the pinned Rust checkout. Use python3 work/storage.py path/to/storage.log here to import the resulting ALLOC lines. Run python3 work/storage.py without arguments to validate storage.jsonl against rs.jsonl. The earlier runner and this job used different processors. The storage experiment includes its own original and peer timings.

Each bytes record holds up to 32 demands beginning at the given offset, with opening demand at zero. The first eight values have the same meaning as in the original check. Ignore the sentinel slot on the opening demand. The last field is an array.

- Positions 0 through 5 give total requested bytes at remaining sites, initial merge buffers, merge growth, merge shrink, leaf processing and publication buffers. Each request has one tag.
- Positions 6 through 12 give request count, resize count, total resize target bytes, moved resizes, merge shrinks, moved merge shrinks and positive capacity increases including fresh allocations.
- Positions 13 and 14 give net change and highest increase above the starting outstanding bytes for the window. Sum the changes from the opening demand through the last edit for ending size above baseline. This uses allocation layouts and treats a resize as a single change. The library may internally use more memory.

The starting baseline excludes prepared inputs. Counters cover building and demanding the graph, then each single edit and demand. Oracle checks and output are outside these windows. The ns records are cumulative timestamps from separate uninstrumented builds. The rotation field runs from 0 to 4.

## Compound names and compact entries

The OCaml and Rust jobs each emit SYMBOL records with client, seed, rotation and data. Import the two job logs separately from reports/031 with python3 work/names.py ml names.log and python3 work/names.py rs compact.log. To analyze the archived files run python3 work/names.py. Rebuild their two tables using python3 -c 'from work.names import tables; tables()' with PYTHONPATH=work.

Nonnegative rotations store 129 cumulative nanosecond readings. Negative rotations store diagnostics, including the opening demand at zero. OCaml rotation -1 has 129 records containing new Nat, Text, Call, Tag counts, bytes hashed for symbols and total OCaml allocated bytes. Rust uses the storage format with offset = -1 - rotation and appends a four-element constructor count array. The Rust opening slot is a sentinel. Sum the first six allocation buckets to recover the complete request volume. These traces exclude the inputs common to every client. Neither a symbol construction nor a merge count describes all graph work.

## Compiled and bound matrix clients

From the pinned adapton-ml checkout, follow tools/report031/README.md. Save the two resolved.log files under separate directories and run python3 work/resolved.py A/resolved.log B/resolved.log from reports/031. Omit the arguments to validate archived data and regenerate the result tables. The script requires every size, side, seed, client and rotation. It checks that the Adapton variants reclaim and create the same number of edges at each step.

LINK rows contain dimension, side, seed, client, rotation and a trace. Rotation -1 contains 33 diagnostic samples, beginning with the opening demand. Each lists symbol-table lookups for slots, reclaimed edge records, new edge records, symbol constructions and OCaml allocated bytes. The table averages samples after the opening. The other five rotations contain elapsed nanoseconds. The first two numbers are durations for preparation and binding. They are already included in the following 33 cumulative readings. Subtract both from the first reading to obtain the first demand alone. Subtract the first reading from the last to obtain repairs. Compute medians within each seed across rotations, then across seeds.

## Matched child puts

Use the paired replay commit linked in Reproduction. Run python3 work/puts.py A/resolved.log B/resolved.log from reports/031 to import the two job logs. Omit arguments to validate the archive and rebuild the table. Keep only Bound and Fixed diagnostics and rotations 10–19. The original five-way comparison above uses its earlier pinned commit. This test leaves matrix generation, omission and restoration, demand, fresh oracle and schedule unchanged. Each timed pair alternates starting position by seed and repetition. The diagnostic rows for Fixed append matching shortcuts and full installations. The first sample includes binding and opening. Exclude it from the per-edit means. Report decimal kB. Compute each timing median within seed then across seeds. Compare paired seed medians to count wins.

## Matrix trace layouts

Use the layout replay commit linked under Reproduction. From reports/031 run python3 work/layout.py A/layout.log B/layout.log to import both jobs, or python3 work/layout.py to validate the archive and regenerate the table. All four clients use Bound and ordinary puts. Each has one diagnostic rotation (-1) and eight timing rotations (0 through 7) in the resolved replay format. Validate identical slot lookups, reclaimed and fresh edge counts and symbol counts on every step. The implementation job also checks all entries against Fresh and compares serialized histories for seed 12345. Compute opening and edit allocation means separately in decimal MB and kB. For each timing metric take the median of eight rotations within each seed, then the median across seeds. Count paired wins before the second median. Inputs, omission and restoration, full product demand, oracle and timing boundaries match the bound-slot experiment.

## Spatial inlining of complete edges

Use the inline edge replay revision linked in Reproduction. Run python3 work/arena.py A/arena.log B/arena.log from reports/031, or omit the paths to validate the archive and rebuild the table. The same K3 inputs, one omission or restoration, one product demand and integer oracle apply. Separate reruns Both from the preceding experiment. Packed changes the edge storage and reverse reader representation together. No matched-put shortcut is enabled. The owner table and trace reservations are inside opening time.

Each LINK row gives dimension, side, seed, build, rotation and payload. Rotation -1 uses Performance counters. The five fields from the layout study are followed by edge signals, alignments, readers scanned, repair checks and reevaluations. Every field except allocated bytes must match across builds at every step. Check all output entries outside timing. The jobs compare complete histories with ordinary Adapton on the first seed. Clean rotations 0 through 11 use Timing mode, with each order twice. Use the same timing payload, units and within-seed then across-seed medians as the layout table. Allocation describes bytes allocated, not retained size or peak memory.

## Direct operations on packed traces

Use the direct operation commit in Reproduction. Run python3 work/direct.py A/direct.log B/direct.log from reports/031. Omit both arguments to validate direct.jsonl and rebuild the table. Its first eight records give the tag "size", side, build, generated engine source bytes and native executable bytes. All other records use the inline edge format above. The diagnostic replay and correctness obligations are unchanged. All four builds run the same K3 client. Direct and Packed have the same trace layout and reverse reader representation.

For each seed, rotate the four builds using the offsets 0, 1, 3, 2, adding the seed and round modulo four. Each build occupies each position three times and follows each other build three times over twelve rounds. Compute opening, repairs and total separately in each run. Take medians across rounds then seeds for each table entry. Count paired wins on the seed medians before aggregation. Report relative savings as the median across size, side and seed of 100 × (1 − Direct / comparator).

## Specializing operations for separate edges

Use the separate operations commit in Reproduction. Run python3 work/direct.py --separate A/separate.log B/separate.log from reports/031 to import both logs or python3 work/direct.py --separate to validate separate.jsonl and rebuild this table. The script without --separate still reproduces the preceding experiment.

The four builds in rotation order are Separate, Unrolled, Packed and Direct. The inputs, cuts, single omissions and restorations, whole product demand, fresh oracle, counters, log fields, timing boundaries and balanced schedule are unchanged from Direct above. Ordinary Adapton runs separately for history comparison. Check work counts against Separate at every step. Compare Unrolled to Separate, Direct to Packed, and Unrolled to Direct using within-seed medians. The first two comparisons measure the bundle of optimizations available for each representation. The third compares the two resulting implementations. The generated code differs between representations, so it cannot establish how much time a single operation costs.

## Passing a failed check to reevaluation

Run the three jobs documented in tools/fusion031 of the implementation revision linked in Reproduction. From reports/031 use python3 work/fusion.py A/fusion.log B/fusion.log scope/fusion.log to import the logs, or python3 work/fusion.py to validate both archives and regenerate the three tables. This study keeps the Report 030 polished inner computations and their original drivers. Only the dense product receives the experimental engine change.

The matrix replay repeats the K3 omission and restoration workloads on both sides. It uses the balanced four-client schedule described above in order Adapton, Separate, Fused, Incremental. The peer label means Incremental. The first ten diagnostic fields follow the inline edge format. Next come aligned repairs, gets, forces, puts, reuses, normal cell loads in get, entries to force_inner, forwarded reads, forwarded forces, passed checks and failed checks. The peer has no Adapton counters. Check that logical counters agree between Separate and Fused and that forwarded observations exactly replace loads and entries. Check all serialized histories in the jobs. Compute paired changes within each seed after taking the median over 12 balanced rotations. Allocation is the mean over the edits and excludes the opening. Measurements include the forwarding record and frame. No diagnostic checks are in the timed runs.

The untimed scope rows give spelling count, schedule, seed, client and all 128 edits. Each step lists index, edited position, changed output entries, changed type signs, repair checks, aligned edges, aligned repairs, reevaluations, followed by pass/fail pairs for get, force and put. Type is the sign of a use's binding ID. A declaration always has zero output. Classify by comparing all uses with the preceding demand. Count passing checks directly from the action-specific counters. General and Bespoke process the same edits. Keep them separate when counting workloads. Do not add both to get the number of distinct edits.

### Confirming completion in the scope checker

Run the [alignment workflow](https://github.com/Adapton/adapton-ml/actions/runs/51233000403) at 7bf371aa0f34d9ff713af29ef432ff8965d691e4. Each runner calls `python3 tools/align031/align.py CASE` with one, eight or reach. One used a Xeon Platinum 8370C, eight an EPYC 9V74 and reach a Xeon 6975P-C. Keep the original single.ml and scope.ml programs and omission/restoration schedules. The timed builds use elapsed nanoseconds from Mtime. Ten cyclic shifts of a balanced order place each client in each position once per seed. The peer is the same Incremental client for both environments. A session includes the first demand and all 128 edit/demand pairs. Verification and history capture are separate.

From this directory run `python3 align.py one.log eight.log reach.log` with the three artifact logs, or `python3 align.py` with the archived endpoints. ALIGN gives case, seed, rotation, client, variant and cumulative opening and final nanoseconds. CHECK gives case, seed, client, variant, totals from the last ten STEP fields in scope-checks.jsonl, then skipped unit comparisons, child scans, parent scans and signals. History equality, same checks and the slow path at every shortcut are tested before timing. These variants only run in temporary source trees.

The signed matrix pilots use separate [OCaml](https://github.com/Adapton/adapton-ml/actions/runs/51233219559) and [Rust](https://github.com/Adapton/adapton-rs/actions/runs/51233393202) tests. Look for SIGNED in the test logs. Columns are seed, strategy, multiplications, signals, checks, successful edge alignments, fully aligned repairs and reevaluations. Exclude opening and the targeted masked sequence. Alternate the edited side, replace one entry, demand, restore it and demand again. Counts include no timings. The three seeds are 17, 42 and 73. Each draw yields zero with probability 24/32 and a signed unit with probability 6/32 before fixing the masked row.
