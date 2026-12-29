# Binding reads in Hazel • issue 97

Run from experiments-037/study/pilot for recorded results. Python 3 can check recorded results offline.

    (cd ../.. && sha256sum --quiet -c SHARED.sha256)
    (cd recorded97 && python3 ../fine97/results.py && python3 ../fine97/plots.py)

For new runs use the original Report 37 kit on Linux, Python 3.12 with venv and network access for Playwright setup. Leave loopback port 8501 free and system Chrome off PATH. Set REPORT_PORTABLE=1 on hosts without matching AC power and balanced profile controls. Start each repetition in the experiments-037 root of a fresh extraction.

    cp -r study/pilot/fine97 study/pilot/sweep97 .
    python3 reproduce.py setup
    python3 first/prepare.py
    python3 shared37/build.py
    python3 replay37/build.py
    python3 sweep97/build.py
    python3 fine97/build.py
    bash fine97/run.sh 200 deep 1 fine
    for n in 200 5 50; do bash fine97/run.sh "$n" deep 0 fine || break; done
    python3 fine97/results.py
    python3 fine97/plots.py

The measurement uses the Report 37 release bundle, Hazel 6103a927 plus 81084cc0, OCaml 5.2.0 and js_of_ocaml 5.9.1. The host used an i7-1165G7 on AC power, balanced profile, Chromium 140.0.7339.16 with a 16000 KiB JS stack. The clock covers the visible statics call with initial graph setup. Capture, validation and rendering happen separately. Each method occupies each order position twice in ten runs. The script reports the medians of ten starts, ten digit insertions and 40 type repairs including undo and redo. One digit per trace means crossover is a projection. No measured trace contains consecutive digit edits.

## Scope and controls

This compiled JavaScript prototype only supports the supplied fixed trace and settings. The 216 sites include a control literal, 214 helpers and a final expression. Only the first helper grows. The editor changes the literal bound to focus halfway through that helper from 1 to 12 and then 12.5. Each captured source is checked. The next binding adds focus to a previous value. No shadowing, moves, renames or other edits are supported.

Fresh clears history. Ordinary is DefStatics. Adapton selects whole items. Inner adds the previous pair of binding graphs with whole-context dependencies. Fine tracks variable lookups against previously registered producers within each pass. These simple helpers have unique names. A changed exported variable wakes its readers. Both passes are demanded through a common inner root under the item root. The graph records two checks for one edited binding, since the two passes enter different scopes.

For the initial integer insertion, Fine uses a precomputed index of the literal in the immutable elaboration and local map. It reconstructs the affected ancestors with a shared cache. The nested checker skips its traversal. The input still follows the prefix to the midpoint, and the adapter still scans top-level inputs and assembles the result. Copying affected ancestors also scales with depth. The digit shortcut is tied to the initial snapshot. Never apply it to arbitrary edit sequences.

On a type change, Fine uses the enclosing checker to finish both passes. It reconnects cached local context tails to the current prefix where necessary. In this fixture the direct reader's output stabilizes, but context repair still touches the suffix. Neither path meets the no-linear-work criterion.

## Correctness

Separate history-cleared runs check diagnostics, elaboration and six context projections. In both nested engines extra.js compares source, elaboration, full context and type of expression entries in the edited helper, excluding the generated hollow outer root. This is a directional comparison and does not verify every consumer. The first index implementation missed repeated references to the same literal and failed this check. All measurements here use the corrected index. The count-only run instruments the expression visitor separately. The timing builds keep per-engine work counters but omit that visitor hook.
