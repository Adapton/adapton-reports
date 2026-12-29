# Reproduce the inner-binding and point-query experiments

From experiments-037 in the study archive use Bash and Python 3.12 with assertions enabled. For the archived measurements run the following commands without a browser.

    sha256sum --quiet -c SHARED.sha256
    (cd study/pilot/recorded97 && python3 ../refresh97/results.py && python3 ../refresh97/controls.py && python3 ../ablate97/adaptive.py)
    python3 study/render.py

To collect new data on Linux, follow SHARED.md for the browser setup. Start with a fresh extraction, with no system google-chrome in PATH. Ports 8501 through 8509 and 8512 should be free. The original machine used AC power and the balanced profile. Use REPORT_PORTABLE=1 on hosts without those controls. Keep browser jobs sequential.

    cp -r study/pilot/{fine97,sweep97,ablate97,refresh97,view97,profile97} .
    python3 reproduce.py setup
    python3 first/prepare.py
    python3 shared37/build.py
    python3 replay37/build.py
    python3 sweep97/build.py
    python3 fine97/build.py
    python3 ablate97/build.py
    python3 ablate97/positions.py
    python3 refresh97/build.py
    for n in 5 50 200; do bash refresh97/run.sh "$n" deep 0 current || exit 1; done
    for n in 200 50 5; do bash refresh97/run.sh "$n" deep 0 repeat || exit 1; done
    python3 refresh97/results.py
    for n in 5 50 200; do bash fine97/run.sh "$n" deep 0 control60 || exit 1; done
    for pos in 10 40; do bash ablate97/pos.sh 50 "$pos" 1 0 real || exit 1; done
    python3 ablate97/adaptive.py
    python3 view97/prepare.py
    python3 view97/build.py
    for n in 200 6400 1600 800 50; do bash view97/run.sh "$n" stable || exit 1; done
    python3 profile97/build.py
    python3 profile97/cache.py
    for n in 50 200 800 1600 6400; do bash profile97/run.sh "$n" a || exit 1; done
    for n in 50 200 800 1600 6400; do bash profile97/cache.sh "$n" a || exit 1; done
    for n in 6400 1600 800 200 50; do bash profile97/cache.sh "$n" b && bash profile97/run.sh "$n" b || exit 1; done
    python3 -c "from pathlib import Path; from refresh97.components import plot; print(plot(Path(),Path('binding-demand.svg')))"
    python3 profile97/cpu.py
    bash profile97/cpu.sh 6400 a
    python3 profile97/stacks.py

Keep new records separate from the archive. Review raw per-action medians and actual trace totals before updating the report. Repeating a projected digit cost is a model. Each measured main pilot trace contains a single digit action.

## Measurement boundaries

The six-way editor replay uses the pinned compiled bundle and measurement protocol described in fine97/README.md. The added Reads policy turns off both literal-index construction and the digit shortcut. Fine is the same graph with the index. Each run uses a separate audit then twelve rotations, with every engine in every position twice. The second run reverses size order. Combine equal numbers of samples from the two sessions. Control60 replays ten orders in the original five-policy harness on the same machine. Neither controls nor counted runs enter the plots.

The annotated-function test uses 50 bindings. The zero-based positions 10 and 40 become positions 11 and 41 in the text. Each of ten balanced trials includes two digit edits and four type actions. Compare sums within a complete trial before taking their median. Lazy constructs the graph on first use of the designated helper. This does not discover hot spots.

The isolated workload uses the seed editor only for settings and a syntax template. view97/view.js generates the helper. Each mode includes the substitution and a literal read. The point mode also resolves a name, the enclosing mode asks for the outer local let, and the complete local mode rebuilds a map and elaboration. Use the median of eight rotating batch means after warmup. Batches are 100 edits for point mode and max(5, floor(2000/n)) and max(2, floor(1000/n)) for enclosing and complete local modes. The local JS stack limit is 16000 KiB and the process stack is 32768 KiB.

The independent cache comparison uses 200 edits per batch. Only the point mode without internal timers enters the comparison. The two per-session medians are reported separately. The plotted value is their midpoint. Internal split timers and CPU profiling are diagnostic runs only. The WeakMap cache is keyed by immutable scope object, with a Map per name including misses. The scratch oracle runs with this cache disabled. Check two retained snapshots against fresh checking, including source, elaboration, contexts, types, diagnostics and exports. These checks do not establish correctness for other edits or lifetime and memory behavior.
