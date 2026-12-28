# Benchmark and report work

Read the [experiment guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md), the [reuse audit](reports/022/study/README.md) and the relevant study README before selecting or adapting a driver. Verify the actual generator, two successive edits, demanded result and baseline against current instructions. Record the contract and deviations alongside the data. Preserve historical reproduction commands. Explain each plotted line and label measured, sampled and modeled evidence separately.

For performance studies, follow [Writing a performance report](PERFORMANCE-REPORTS.md) when drafting or revising the narrative, experiment tour and evidence.

## Report section links

Give every report section and subsection a stable, page-unique fragment ID, a visible `#` permalink and a keyboard-accessible `copy link` chip beside the heading. Include appendices, Artwork and other back matter. Preserve existing fragments when revising a report. See [Report 037’s Artwork section](reports/037/index.html#artwork) and its [renderer](reports/037/render.py) and [controls](reports/037/controls.html).

Implement this in the report source or generator and regenerate the checked-in page. The chip copies the absolute section URL without navigating or changing an explorer’s selection. Confirm success only after copying succeeds and offer a manual copy fallback. Check the [publication checklist](PERFORMANCE-REPORTS.md#before-publication) before shipping.

## Benchmark sources and report appendices

Before drafting a comparison, read [the benchmark reuse rules](PERFORMANCE-REPORTS.md#reusing-polished-benchmarks-in-a-comparison). Run the polished computation and its driver from the implementation repository at a pinned commit. Link that code from the report. If the port lacks the client, land or stage the runnable client and checks there first. Never extract, compile or reconstruct an experiment from a report appendix, a rendered listing or an explorer. Appendices are for people reading the report. Include readable, syntax-highlighted listings with margin notes so readers can follow each benchmark without leaving the page. Data flows from the implementation to the report only.

Keep the abstract, introduction and conclusion qualitative. Reserve numerical evidence for setup and results. In cross-system comparisons, hold the polished benchmark fixed and explain its known behavior. Treat developing and polishing a new client as a distinct research question. Check claims about startup, repair and cumulative performance separately.

For performance work across language ports, consult [the optimization guide](OPTIMIZATIONS.md) for implementation examples, invariants and validation cases.

Before porting a shortcut, check the [implementation pitfalls](PITFALLS.md) and run the relevant counterexamples against the proposed change.
