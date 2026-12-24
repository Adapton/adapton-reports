# Reversal with identical splits

[Experiment](https://github.com/Adapton/adapton-ml/pull/67) ·
[Chrome and native job](https://github.com/Adapton/adapton-ml/actions/runs/51492375232) ·
[Driver](https://github.com/Adapton/adapton-ml/blob/b326879c5ca6956466c5a9f663a7d7c79cd3bf39/tools/report030/browser_matched.py)

The two Incremental clients share leaf, join and observer code. Balanced
splits at the midpoint. Level uses the same Cartesian tree constructor as
Adapton. A recursive oracle checks the rightmost maximum in every interval.
The tree shape stays fixed. Each client builds its own graph inside the clock.
The answer must have the correct reversed items, chunk identities and lengths
after every demand in the separate correctness run.

## Results

All times are median milliseconds at edit 128 for 50,000 items and K10.
Both Incremental shapes led eager Adapton on each of three seeds.
Their relative order varied by seed on each backend.

| Runtime | Client | Cumulative | Repairs | Opening |
|---|---|---:|---:|---:|
| Chrome | Incremental level | 16.30 | 7.60 | 8.80 |
| Chrome | Incremental balanced | 16.90 | 7.15 | 9.45 |
| Chrome | Adapton eager | 31.35 | 18.85 | 10.65 |
| Native | Incremental level | 7.59 | 5.00 | 2.59 |
| Native | Incremental balanced | 7.61 | 4.98 | 2.61 |
| Native | Adapton eager | 9.25 | 6.59 | 2.68 |

The native OCaml 5.3 diagnostic below uses the exact schedules from the
OCaml 5.4.1 timing runs. Both backends agreed on the schedules.
All three seeds have 54 chunks because the chunk symbols depend on position.

| Seed | Balanced depth | Level depth | Adapton chunk reversals | Positions written | Edited chunks only |
|---|---:|---:|---:|---:|---:|
| 12345 | 5.797 | 6.219 | 222 | 314,882 | 225,512 |
| 12346 | 5.781 | 6.141 | 222 | 311,174 | 233,502 |
| 12347 | 5.766 | 6.312 | 236 | 335,990 | 242,716 |

Adapton memoizes gaps. Re-evaluating a gap with two leaf children reverses
both chunks. Incremental has a separate map at each leaf. The replay
counted 296 extra calls over 384 edits. The edited-only count is a
calculated reference. The next experiment could cache each reversed
chunk at the leaf and charge the extra storage. These counts alone do
not establish the cause of the timing difference.

## Reproduction

Use the linked workflow at the pinned revision. Keep the Chrome, CHECK,
WEB, NATIVE_CHECK and NATIVE lines from reversal.log in samples.txt.
Each run records cumulative nanoseconds from opening through edit 128.
Compute repairs by subtracting opening within each run. Take the median
of six rotations per seed and then the median over three seeds separately
for each statistic. The medians need not add up. Compare within a backend.

The optional native diagnostic replays the recorded schedules outside timing.
It counts calls to the chunk reversal function and array positions written
after opening, checking the edited chunk by physical identity. The last
column gives the number of positions needed to reverse only the edited
chunks. Depth counts the number of joins above each edited leaf.

From this directory, set ML to the absolute path of the pinned adapton-ml checkout.

```sh
work=$(mktemp -d)
cp "$ML"/src/*.ml "$ML"/tools/report030/polished/eager.ml probe.ml "$work/"
(cd "$work" && ocamlopt -o probe $(ocamldep -sort *.ml))
python3 reduce.py "$work/probe"
(cd .. && python3 reduce.py)
```

Run the reducer without an argument to skip the diagnostic.
