# Replaying Report 037

The current experiment uses one DefStatics entry point. The [study kit](shared-037.tar.gz) contains the pinned browser bundle, source overlay, drivers, hash manifest, measurements, checks and report generator. [Read the study](index.html) or inspect the [experimental implementation at 1522a83e0](https://github.com/hazelgrove/hazel/tree/1522a83e073fa9c38620bd54b763d331d17617f5/.browser17/report037/replay37).

## Verify without rerunning Chromium

Use Python 3.12 with assertions enabled. Rendering additionally needs Pandoc. The measured rows can be checked without Pandoc.

```sh
tar xzf shared-037.tar.gz
cd experiments-037
sha256sum -c SHARED.sha256
python3 reproduce.py verify
python3 study/item_models.py
python3 study/test_items.py
(cd study/pilot/recorded97 && python3 ../refresh97/results.py && python3 ../refresh97/controls.py && python3 ../ablate97/adaptive.py)
python3 study/render.py
```

The expected primary sparse repair medians are 17.45 ms and 13.10 ms for ordinary and graph reuse on the recorded type changes. The negative control must detect missing diagnostics on steps 2 and 4 only in the mutated runs. The report prose describes the recorded samples. Keep new runs separate until their numerical claims have been revised.

## Inner binding pilot

The [separate pilot](index.html#inside-one-helper) uses the same compiled bundle and a separate set of measured rows. Follow [the pilot instructions](pilot/refresh97/README.md) from a fresh extraction. The runs in `study/pilot/recorded97` are never pooled with the original item traces.

## Capture new samples

Use Linux, Python 3.12 with venv, network access for setup and a working Chromium runtime. Setup installs Playwright 1.55.0 and its Chromium headless shell in the extracted directory. The compiled Hazel program is included. No OCaml build or GitHub credentials are needed. Use an empty extraction per run. Ports 8419 and 8420 must be free. Avoid system google-chrome on PATH because the driver requires the pinned browser.

```sh
python3 reproduce.py setup
bash replay37/sweep.sh
bash replay37/mutation.sh
python3 replay37/collect.py
python3 -c 'from pathlib import Path; from study.item_models import load; print(sorted(load(Path("shared-items.json.gz"))))'
```

Run the smaller smoke test below **instead of** a sweep for a quick check in a separate extraction. The final argument requests a single pass through all six policy orders.

```sh
python3 first/prepare.py
python3 shared37/build.py
python3 replay37/build.py
bash replay37/run.sh 400 smoke two 6
grep REPLAY chain400-smoke/browser.log
```

The sweep prints a line for any failed case and keeps other cases independent. Inspect browser.log and rows.jsonl for each job. The collector checks completed rows and skips empty jobs. Compare the set of completed fixtures with the report before citing new timings. The 6,400 stress target has a 300-second initial refresh timeout. Input syntax, expected source hashes after each key and replay order are enforced by the generated driver. A new host can set REPORT_PORTABLE=1 for an exploratory run when AC or profile files are unavailable. The strict saved-evidence checks still require the recorded power profile and browser version.

## Contract

* The release build combines Hazel modular-editors 6103a927 and experiment 81084cc0 from session-build 52132792769. It used OCaml 5.2.0, js_of_ocaml 5.9.1 and `dune build src --profile release`. The SHA-256 of bundle.tgz is `4a81c95e1027288f0b75c9fe6f4d1637498ffd25d6f16afab591aac1fc04f9cf`.
* The recorded host used an Intel Core i7-1165G7, Linux, AC power, balanced platform profile, Chromium 140.0.7339.16 and a 16,000 KB JavaScript stack flag. One browser context captures the program per fixture. Each timed run has a fresh history, a warm browser and the same prepared inputs. The graph initializes its engine and creates its nodes on the first timed call. The WebAssembly symbol hash helper was loaded and compared against the original in the verification pass.
* The ordinary editor captures the visible settings, probe map, semantic term and editor source. Replays time `b0e` with performance.now at entry and return, including the graph reset for Adapton. The caller clears history outside the clock. The original input scan, ordinary result assembly, checks of exports, context rethreading and graph bookkeeping remain inside the clock. No hidden cell, term preparation, evaluator preparation, rendering, separate validation or heap sampling enters these times.
* Every fixture starts with a separate three-policy audit. Scratch and summary sites are indexed by zero-based position. Counts cover all sites. The audit compares ordered error and warning IDs, diagnostic payloads and elaboration to a history-cleared run. It compares six name projections on incoming contexts and on all reported expression entries against the recalculated map. The context probe is directional and omits non-expression entries. It does not test every consumer or every name. The recorded stale counts remain failures of the stronger context contract.
* Timing uses every permutation once. A model pools each selected class of repairs and takes its median separately from the six starts. Type samples include paste, undo, redo and undo. Rename and final-expression samples include each action. Whole-trace totals include startup and every edit in actual order. Audit, mutation and failed jobs supply no ranked samples.
* The graph lookup hook handles value-name queries in these fixtures. It increments signals for names reported changed by the original export comparison. A name shared by multiple binders may wake an unrelated reader. The checker resolves actual bindings in ordinary scope. The scheduler mutates item slots and delivers the list to ordinary summary assembly. It assumes fixed identities, settings and probe sets. This branch does not support arbitrary moves, modules or live probe changes.

The [older timer protocol](MEASUREMENT.md) and [earlier reproduction guide](REPRODUCE.md) are retained for historical experiments. Their timings belong to separate series.

## Regenerate the study archive

From the reports repository, run `python3 reports/037/pack_items.py /path/to/hazel` with GNU tar and Git. The packer verifies the base artifact from report revision da55f79, takes the overlay from Hazel 1522a83e0 and adds the current measured rows and report sources. Readers using the downloadable kit do not need either Git checkout.

After setup and rendering, verify the shared Fresh controls at desktop and mobile widths with `PLAYWRIGHT_BROWSERS_PATH="$PWD/browsers" .pw/bin/python study/check_zoom.py`. This tests synchronized visibility, rescaling, navigation by edit link, legend changes and restoration of each chart’s selected edit.
