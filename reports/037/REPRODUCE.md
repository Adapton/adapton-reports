# Report 037 reproduction guide

## Current browser experiments

Download [browser-037.tar.gz](browser-037.tar.gz) into a fresh directory. It includes the original kit, the breadth study, and the follow-up. The original embedded guide covers the reference series. Verify before regenerating.

```sh
tar xzf browser-037.tar.gz
cd experiments-037
python3 reproduce.py verify
sha256sum -c breadth/SHA256SUMS
sha256sum -c next/SHA256SUMS
python3 breadth/render.py --repeat
python3 breadth/check_models.py
python3 next/analyze.py
bash next/native.sh
```

Compare breadth/models.json, breadth/index.html and next/summary.json with models.json, comparisons.html and followup.json here. The native check uses OCaml 5.4.1 and Dune 3.25.0 with default native flags and the bundled adapton-ml source at ba8203c49494a1d951591e90600656729bf23876. It asserts every result and diffs next/root.csv. The work counts carry no timing claims.

For live runs use Linux, Python 3.12, Playwright 1.55.0 and Chromium 140.0.7339.16. See breadth/README.md for the original stripped-timer runs. Run the following from the extracted root for the follow-up, using a fresh destination. Record CPU, power, browser, compiler and any differences. The scripts serve the bundle locally. Keep ports 8386 through 8391 and 8394 free. The largest paste can time out and is diagnostic only.

```sh
python3 reproduce.py setup
python3 next/clean.py ../new-run
export REPORT_PYTHON="$PWD/.pw/bin/python" PLAYWRIGHT_BROWSERS_PATH="$PWD/browsers"
cd ../new-run
REPORT_PORTABLE=1 bash next/replay.sh
```

The checker expects the recorded high-fanout failure and excludes it. A change to this failure requires inspection. The short scaling traces use a paste and undo. The timing ranks exclude trial zero. From this report directory use Python 3 and Pandoc 2.19.2 to run `python3 test_phase_cost.py` and `python3 render.py`.

## Reference experiments

Before interpreting or extending timings, read [the measurement protocol](MEASUREMENT.md). After the phase replay run `python3 cross/test_phase_cost.py` in the kit.

Run from the extracted experiments-037 directory. Read this before starting
a replay. No Git checkout, GitHub account, secrets, Actions artifact or Hazel
installation is needed for the browser experiments. The compressed session
bundle is inside this kit. There are three distinct tasks.

1. To check the published arithmetic, stay in the report directory. Run
   `python3 render.py` in a disposable copy with Pandoc 2.19.2 on PATH.
   That rebuilds the Markdown, HTML and SVGs from the recorded data. Run
   `python3 crossover.py` for the model inputs. Neither reruns the browser.
2. To collect new samples, use the commands below. Do not overwrite the
   recorded measurements. Work in a new extraction for a new campaign.
3. To rebuild Hazel from source, see historical/81084cc0/workflow.yml.
   That route needs external source repositories and a toolchain. It is
   unnecessary for replaying the included compiled release.

## Browser setup and smoke test

Use Linux x86-64, Bash, tar, sha256sum and Python 3.12 with venv. Install
the usual Chromium shared libraries through your normal machine setup.
Choose a shell without google-chrome on PATH so the historical harness
cannot silently choose it. No privileged commands are in this kit.

```sh
python3 reproduce.py verify
python3 reproduce.py list
python3 reproduce.py setup
python3 reproduce.py smoke
```

Setup uses the network once to install Playwright 1.55.0 and its Chromium
headless shell into .pw and browsers. Alternatively set REPORT_PYTHON to
an absolute path to an existing interpreter with this Playwright version
and PLAYWRIGHT_BROWSERS_PATH to its browser cache. Skip setup in that case.
Smoke expects Chromium 140.0.7339.16. It checks the parser path, exact
7,964-character program, undo, redo, diagnostics and hash. Each invocation
uses a fresh output directory. The inner script starts a temporary loopback
server. See browser.log and serve.log in the printed directory if it fails.

## Experiments

Run sessions serially. Allow several minutes per group and substantial disk
space. Use AC power, a balanced profile and a quiet machine. If the Linux
power files differ, first check your power source manually, record it and
set REPORT_PORTABLE=1 to allow a different machine. Its actual readings
or "unavailable" will appear in browser.log. Keep these observations
separate from the loaner timings.

- `python3 reproduce.py crossover` runs the two measurement orders followed
  by validation for each input. The fixed-name trie and the name discovery
  adapter have separate drivers. The second-use and rename cases test for missing
  unused-binding warnings in nested DefStatics. The shadowing driver updates
  a reader only when the saved binding identity matches. The checker flags invalid answers. The plots keep the starred
  timings but withhold a rating for a mismatch. Keep all negative controls, and investigate incomplete runs.
- `python3 reproduce.py sweep --tag sweep` uses the two-input graph and
  recorded K0, K1, K3 and K5 partitions. See cross/bounds.json. Both
  schedules receive the same partition for a given pass and K.
- `python3 reproduce.py families --tag family` runs 30 sessions across two browser experiments. It checks initial and repaired answers against Fresh, helper counts, input hashes, evaluator paths and timing boundaries before writing cross/family-cost.json.gz. Reprint results with `python3 cross/family_cost.py`. For the separate native allocation test (client 87018e6, included under native/tools/symbol37), use `cd native` then `dune exec --profile release tools/symbol37/symbol37.exe > symbol37.csv` with OCaml 5.4.1. This test exercises symbol construction only.
- `python3 reproduce.py startup --tag cold` runs 42 more sessions on the same two-input program. Run phases first for the K0 reference. This replays level 3, two K0 instrumentation passes and a fixed partition with four singleton definitions at either end and groups of eight inside. It then times Symbol.make separately and compares the original schedules against versions sharing the three constant tag texts per visible update. The fixed partition overrides the level for this 400-item visible loop. Its entry in the log carries LEVEL=3. Use `python3 cross/startup_cost.py` for the summaries. Timers inside each step perturb the profile, so use the unprofiled K0 measurements from phases in startup comparisons.
- `python3 reproduce.py phases --tag scope` replays the two-input phase study. The first nine sessions trace the normal evaluator request. The next twelve force whole-program requests in the visible cell and time the static answer separately. The analysis checks all input hashes, static audits and request paths. It writes `cross/phase-cost.json.gz`. Run `python3 cross/phase_cost.py` to print the medians again. The columns matched, cell, c9$, answer, djn and b4r mean the common answer timer (second study only), total visible cell, term preparation, inner checker entry, result update and encoding. Nested timers overlap.
- `python3 reproduce.py four-way --tag compare` runs the visible-cell
  comparison across the eight programs. Allow time for 144 main editor sessions and six warning probes.
  It runs six fixed-name cases in one browser and two rename cases in a
  second. For each case the two timing orders precede a separate answer
  audit. The original four methods are followed by the two shared
  variants in separate browsers. All keep the hidden answer in Fresh mode. The name
  Cold in the log denotes visible Fresh, and Ordinary denotes visible
  DefStatics. The summary is in cross/face.json.gz. The warning probes write cross/warning-detail.json.gz. Run
  `python3 cross/face_cost.py` and `python3 cross/warning_detail.py` to check and print the results again.
  The capture includes input hashes, power and browser markers, times,
  action counts and validation results. To inspect a partial run, see
  browser.log and rows.jsonl in the chain400-* directory for that job.
  The completion timer covers the visible graph path, so never subtract
  it from just one method to rank the engines.
- `python3 reproduce.py visible --tag visible` compares ordinary visible
  DefStatics to the same cell with its history cleared. Run crossover first
  so visible_cost.py can verify all actions against the independent audit.
- `python3 reproduce.py layout --tag layout` fixes K0. It tests D3, D6 and D9
  with binary branches and D9 with widths 3 and 6. Read layout_cost.py for
  the paired totals and per-order slopes. Compare layouts within this run.
- `python3 reproduce.py hybrid` repeats the fast-paste 31-edit session.
  Use seven and long for the original seven and 31-edit traces, timer
  and empty for separate marker replays, original and smoke for matched
  whole-selection paste. For the four-pair series run `bash paste/pairs.sh acPaste`
  on the documented Linux power layout then `python3 paste/summary.py acPaste`.
- For partial selection, run partial-original and partial-selected with
  `--tag partA` and `--tag partB`. Run
  `python3 paste/compare.py chain400-partA chain400-partB`. Two shared
  literal-splice differences are expected. Any baseline divergence is new.
  Run whitespace with `--tag traceA`, then
  `python3 paste/check_trace.py chain400-traceA` for the separator checks.
- cells, scheduler-forward, scheduler-reverse, last-use-forward,
  last-use-reverse, later, sparse-forward, sparse-reverse, twoinputs-forward,
  twoinputs-reverse and shadow run earlier repair policies. scan99, scan199,
  index99 and index199 use the two reader positions. For the chunk controls
  run chunks3 with `--tag level3` before stable3. Repeat for K0, K1 and K5.
  These are count probes. Do not treat their audit times as benchmark times.
- For the original hosted experiments run a revision-size-order name from
  list, e.g. `python3 reproduce.py d953a1a-400-forward`. The original
  workflows and Python drivers are included under historical/. This replays
  their workload on a local browser. It cannot reconstruct hosted CPU load
  or Chrome versions. Keep new rows separate from published artifacts.
- For the native counter experiment, use OCaml 5.2 and Dune 3 or later on
  PATH and run `python3 reproduce.py native`. The supplied Adapton ML
  sources are f9d9d542 with the tools/report037 client from 9805981.
  See native/tools/report037/README.md. No browser is needed.

## Provenance and interpretation

Hazel 6103a927 and experiment 81084cc0 built session-build 52132792769
with OCaml 5.2.0, js_of_ocaml 5.9.1 and dune build src --profile release.
The input check pins the exact compressed bytes. Local adapters patch
only the extracted site in each run directory. The kit allows a Python
interpreter and browser-cache override, plus explicit portability mode for
machine-specific AC checks. SHA256SUMS covers the shipped files. Preserve
logs, browser version, host conditions, run order and the actual driver
when comparing a new result. Compare checks, engine identities, edit
sequence and path first. Wall-clock numbers will vary. The package has
no uploader and does not replace the report's existing observations.
