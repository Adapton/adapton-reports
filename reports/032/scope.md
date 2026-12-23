# Stable chunk order in the scope checker

This isolated comparison replays [Report 030’s scope workload](../030/paired/browser.md).
It does not run the Hazel editor. The new clients assume stable slots, chunk
order and a fixed vocabulary. They have no independent polish rating.

## Workload

The [driver](https://github.com/Adapton/adapton-ml/blob/bc125bcf132d264676ac4e6b286fd7099ca6d86a/tools/report030/scope_fixed.py)
uses the original [one-name](https://github.com/Adapton/adapton-ml/blob/bc125bcf132d264676ac4e6b286fd7099ca6d86a/tools/report030/polished/single.ml)
and [eight-name](https://github.com/Adapton/adapton-ml/blob/bc125bcf132d264676ac4e6b286fd7099ca6d86a/tools/report030/polished/scope.ml)
generators, check functions and verification scans. Start with the required
integer bindings, then draw uses and integer or Boolean declarations from
the original OCaml generator, with a declaration probability of one eighth.
Seeds are 17, 42 and 73. K9 cuts the 50,000 slots into 97 chunks containing
2 to 1,782 slots. Select a declaration, omit it, then restore it. Repeat
64 times. The first pair for seed 17 omits and restores zero-based slot
46872 for one spelling and 27954 for eight. The next omissions are 32710
and 48997. An edit changes one chunk's omission index via a direct handle.

Demand all answers after construction and every edit. Keep the chunked
result reachable without flattening it during timing. In a separate pass
check each use against its nearest preceding declaration, including both
slot identity and type. Check all 129 answers for each client and compare
programs, cuts and edit schedules across builds against native Fresh.
Fresh can reuse the prepared input but rebuilds the answer. It provides
the trace reference here. Its original timings remain in Report 030.

## Clients

* General and Bespoke build the standard Adapton loop over the chunks.
  General publishes a depth-one hash trie. Bespoke publishes direct cells.
* [Fixed General and Fixed Bespoke](https://github.com/Adapton/adapton-ml/blob/bc125bcf132d264676ac4e6b286fd7099ca6d86a/tools/report030/scope_fixed.ml)
  preserve the original step functions. One median-split tree of thunks
  uses dense numeric names. Each node forces its left child, runs a chunk
  and writes the outgoing environment before forcing its right child.
  This changes several aspects of loop construction together.
* Fixed values uses that tree and replaces the named exports with a single
  integer or an immutable array of eight binding values per boundary.
  Missing bindings come from the preceding environment. The result array
  is still published for every chunk. A change to one spelling can now
  invalidate a reader of the entire array.
* Incremental uses the original watched inputs, mapped checks and observed
  output tree. It stabilizes the graph after each edit.

## Measurements

[Linux workflow](https://github.com/Adapton/adapton-ml/actions/runs/51382141125)
with OCaml 5.4.1, Incremental v0.17.0, js_of_ocaml 6.4.1, Mtime 2.2.0 and
Playwright 1.55.0 and Chrome 159.0.8154.58. Use release builds and the standard JS flags. The native
clock is monotonic. Chrome uses performance.now in a new page per trial.
Browser intervals below the clock resolution can round to zero. Compare
within one build and name count. The host may vary between jobs.

Time starts after preparing the input and edits and before building the
client. Each of six methods occupies every position once per seed. Alternate
backend order between rotations. For each seed take the median across
rotations, then the median across seeds. Compute total repairs by subtracting
opening from the last cumulative timestamp in each rotation first. Separately
computed medians need not sum to the session median.

Use the [memory protocol](../030/paired/fixed.md#space) in independent jobs.
Retain the input, editor, demand and inspection closures so the current
answer is reachable. Live heap includes common runtime and input storage.
Read it after collection at opening and edit 128. Native allocation uses
the OCaml counter. Chrome allocation uses separate 4,096-byte interval
samples with collected objects included. Take the median of three pages per
seed for each Chrome memory metric and one native reading per seed.
Compare total heap within a backend. These observations do not measure
peak memory. Preconstruction heap readings varied even on the same input. We report total post-collection heap without subtracting that baseline. The session measurements cannot predict a long-running tab.

## Replay

Run each combination of width (1 or 8) and measurement (time or space)
in a clean checkout of the implementation pinned above. For example

```sh
opam exec -- python3 -u tools/report030/scope_fixed.py 1 time >1-time.log
```

From reports/032 with the four logs available

```sh
for w in 1 8
do
  for kind in time space
  do
    python3 scope_study.py "/path/to/$w-$kind.log" "$w" "$kind"
  done
done
python3 render.py
```

Time records give width, seed, rotation, build, method and cumulative
microseconds. Space records give width, seed, method, native bytes, three
Chrome heap triples and three Chrome allocation estimates. The native
fields are baseline, opening live, final live, opening allocation and
total allocation. Chrome heap triples give baseline, opening and final bytes.
