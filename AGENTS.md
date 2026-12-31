# Benchmark and report work

Read the [experiment guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md), the [reuse audit](reports/022/study/README.md) and the relevant study README before selecting or adapting a driver. Verify the actual generator, two successive edits, demanded result and baseline against current instructions. Record the contract and deviations alongside the data. Preserve historical reproduction commands. Explain each plotted line and label measured, sampled and modeled evidence separately.

For performance studies, follow [Writing a performance report](PERFORMANCE-REPORTS.md) when drafting or revising the narrative, experiment tour and evidence. Use [Derek Dreyer’s writing advice](DREYER.md) to check the narrative, paragraph coherence and sentence flow.
Keep the main story qualitative. [Join the story and the measurements in each experiment](PERFORMANCE-REPORTS.md#connect-the-story-to-the-measurements-in-each-experiment). Ask the reader’s question, show the quantitative evidence, then explain in words how the result changes the reader’s choice.
For each new batch of performance data, follow [Revising an exploratory performance report](PERF_EXPLORE_REVISIONS.md) before updating the report.

Treat each published revision as a reader’s first visit. Follow the [first-time reader check](PERF_EXPLORE_REVISIONS.md#write-each-revision-for-a-first-time-reader) for the full page, including controls and captions. Introduce experiments by their scientific purpose and keep draft chronology in reproduction notes.

## Modes and comparison labels

Use the [report terminology](TERMINOLOGY.md). **Demanded** is the demand-driven (DD) API. **Standing** retains an observation across edits. Fresh is the recomputation baseline. Identify the output, the observation schedule and the publication boundary independently. Keep Group and Region under Standing in the Anderson studies.

In the Anderson Adapton drivers, `direct` means **Demanded**. Keep raw identifiers stable for replay. Check the port before interpreting them. Describe PSAC++ with its own operations and identify our editor policies separately. Preserve local meanings in earlier reports.

Put a prominent stacked time fraction beside each ratio comparison and inside new standalone speedup plots. Name the baseline, explain 1× and say whether startup counts. Use elapsed time and units for cumulative plots. Check the [comparison guide](PERFORMANCE-REPORTS.md#making-comparisons-visible) before publishing figures, tables or PR summaries.

## Report section links

Give every report section and subsection a stable, page-unique fragment ID, a visible `#` permalink and a keyboard-accessible `copy link` chip beside the heading. Include appendices, Artwork and other back matter. Preserve existing fragments when revising a report. See [Report 037’s Artwork section](reports/037/index.html#artwork) and its [renderer](reports/037/render.py) and [controls](reports/037/controls.html).

Implement this in the report source or generator and regenerate the checked-in page. The chip copies the absolute section URL without navigating or changing an explorer’s selection. Confirm success only after copying succeeds and offer a manual copy fallback. Check the [publication checklist](PERFORMANCE-REPORTS.md#before-publication) before shipping.

## Benchmark sources and report appendices

Before drafting a comparison, read [the benchmark reuse rules](PERFORMANCE-REPORTS.md#reusing-polished-benchmarks-in-a-comparison). Run the polished computation and its driver from the implementation repository at a pinned commit. Link that code from the report. If the port lacks the client, land or stage the runnable client and checks there first. Never extract, compile or reconstruct an experiment from a report appendix, a rendered listing or an explorer. Appendices are for people reading the report. Include readable, syntax-highlighted listings with margin notes so readers can follow each benchmark without leaving the page. Data flows from the implementation to the report only.

Keep the abstract, introduction and conclusion qualitative. Reserve numerical evidence for setup and results. In cross-system comparisons, hold the polished benchmark fixed and explain its known behavior. Treat developing and polishing a new client as a distinct research question. Check claims about startup, repair and cumulative performance separately.

For performance work across language ports, consult [the optimization guide](OPTIMIZATIONS.md) for implementation examples, invariants and validation cases.

Before porting a shortcut, check the [implementation pitfalls](PITFALLS.md) and run the relevant counterexamples against the proposed change.

Keep Report 022 frozen. Maintain grades, implementation links, replay coverage and gaps in [the live dashboard](reports/benchmarks/README.md).
