# Writing a performance report

A reader should be able to describe the client, predict what one edit might save, check that prediction on a graph and say when it fails. Write the report around that sequence. Keep the report number, stable section links and original data when revising it.

See [Derek Dreyer’s writing advice](DREYER.md) for a worked example of carrying one question from the abstract down to individual sentences.

## Tell a qualitative story

Keep the abstract, introduction and conclusion qualitative. Explain what work the client can reuse, when that matters and where the comparison changes. Put specific sizes, timings, ratios, counts and crossover points in the setup and results. The reader should understand the finding without memorizing a number. Keep navigation and the series blurb consistent with that story.

Use the benchmark to explain the result. For example, a later declaration can end the effect of a changed binding. A fresh scan still visits the rest of the program. Explain why this is a promising case for reuse before comparing systems.

Verify every claim against all relevant curves. Separate the first answer, the cost of repairs and the whole session. A brief lead does not establish a sustained advantage. If the same implementation always finishes ahead, say so. Distinguish a measured source of time savings from a proposed explanation inside a library. Give a mechanism as a cause only when the experiment isolates it. Otherwise label the hypothesis and explain what remains unknown.

### Connect the story to the measurements in each experiment

Write the qualitative argument first. Give the reader a choice, explain why either option might win, then describe the condition that changes the answer. Carry that argument through the title, blurb, abstract, introduction, discussion and conclusion. Explain the implementation through what the edit changes and what it leaves intact. A reader should be able to retell the story without quoting a measurement.

Put the quantitative argument in the experiments. Setup defines what varies, what stays fixed, the units, the observation and what the clock includes. Results connect the arguments where the reader can inspect the evidence.

- **Ask** a question in the language of the example. Say what observation would distinguish the competing explanations.
- **Measure** the relevant difference. Choose a small set of values that lets the reader check the claim. Name the baseline, units, scope and uncertainty. Put the full comparison in the figure, table or explorer and point to the revealing selection.
- **Interpret** the evidence in words. Say how it changes the client’s choice, where the result might reverse and what question remains. If the evidence changes the story, revise the story everywhere.

Keep the quantitative detail needed for audit. A worked example can show literal values in a diagram, an algorithm can require an exact bound, and an appendix can give complete replay parameters. Keep these details beside the object they explain. Moving a speedup from digits to words still leaves a speedup in the story.

For example, [Report 044](reports/044/index.html#width) asks whether a cheap typical edit makes a tree worth building. The experiment compares a median edit with a complete session, then locates the expensive edits in a trace. The conclusion gives the reader a test they can apply to their own workload. Follow the sequence long enough to see what happens when the tree grows a leaf.

### Make the report stand on its own

Write for someone opening this page directly. Motivate each experiment with a question about the workload. Introduce any control by what it holds fixed, and label runs by the actual differences a reader can interpret. Reserve revision history for reproduction notes. Apply the [first-time reader check](PERF_EXPLORE_REVISIONS.md#write-each-revision-for-a-first-time-reader) to the complete rendered page, including explorer options and captions.

## Examples in this series

- [018](reports/018/index.html) starts with the nearest disk and returns to the stopping rule in the conclusion. The discussion explains why an unchanged answer can still cost work.
- [019](reports/019/index.html) follows a scientist refreshing a weather notebook. Its results separate building the index, discovering the edit and reusing the answer. Its explorer explains each implementation before asking the reader to compare them.
- [020](reports/020/index.html) moves from agreement between queue executions to reuse inside BFS and then to larger boards. Follow its separation of discussion, related work and conclusion.
- [021](reports/021/index.html) uses the pivot stream to connect a chain of QuickHull experiments. A changed experiment gets a local setup, its own evidence and a question for the next experiment.

Use these reports for their specific strengths. For a new study use the order below. Keep source listings, secondary controls and reproduction detail accessible after the main argument.

## Reusing polished benchmarks in a comparison

**For cross-system comparisons, hold the benchmark fixed and vary the system.** Choose established, polished workloads whose performance we understand. Before comparing peers, explain what survives an edit, what typically gets recomputed, what setup costs and when reuse has paid off against Fresh. State that the suite was selected for known performance and limit conclusions to the tested clients. Keep negative results even when they challenge the earlier evidence.

Developing a new benchmark can be the purpose of a separate, self-contained report. Say so explicitly when that is the research question. Establish correctness, characterize performance and document the conditions under which the client earns its rating before using it in a cross-system comparison. When a comparison lacks an established client, report the gap or narrow the study.

Start with the [polish register](reports/benchmarks/catalog.json) and the [curated examples](reports/029/index.html). Record the exact row, language, source revision, entry point, build recipe, parameters, Fresh implementation and demand that earned the rating. Check the language-specific evidence. Build and run the checked-in client and driver in the corresponding implementation repository at a pinned commit. Make a changed source fail visibly. Preserve the original algorithm, names, partitioning, data structures, cutoffs, export protocol, output representation and laziness. A similarly named standard fixture or a reconstruction from a diagram cannot stand in for that client.

1. **Reproduce the reference first.** Keep its original seeds, sizes, thresholds, distribution, edits and horizon as a separate series. Verify the same answers and compare the initial cost, cumulative curve and sustained crossover against the published evidence. Investigate material differences before interpreting a new comparison. Record host and version changes. Never divide times from different runs on different machines.
2. **Vary only the outer driver.** A documented experiment may choose valid input programs, sizes, seeds, edit targets or order, and an existing supported demand. Use the same choices for every participant. Precompute indices independently of timings and implementation state. Give the selection rule and retain the ordinary distribution alongside a stress selection. Report a changed demand separately. A new inner computation needs its own validation and polishing before entering a comparison.
   When studying a semantic difference, hold the inner computation fixed. Specify what the caller must observe, vary the reader or stopping rule in the driver, and check the result against Fresh. Explain when direct forwarding would satisfy a weaker contract. Distinguish a translation that violates the requested contract from a failure under a library’s documented semantics. Keep historical diagnostics separate from polished performance results.
3. **One edit, one demand.** Count construction and the initial root demand at edit zero. Then perform one indexed, constant-time logical edit followed immediately by one constant-time request at the designated root. Removal and restoration are two edits with two answers. Include all work needed to make each answer current, including any required stabilization passes. No batching, extra probes, deferred repairs, timed output scans or free precomputed solutions. Use the same observable result and extent of demand as the original client.
4. **Adapt the peer.** Share the ordinary computation where possible. Explain differences in dependency representation, preparation, memory retained and update protocol. Validate every demanded answer against an independent oracle outside timing, including identity, order and errors when observable. A stale or partial answer is a correctness result. Omit its speed ratio. If a matched port is missing, mark the gap and link the original evidence.
5. **Audit the report.** Trace every plotted series back to a source, driver, revision, check and sample file. Keep synthetic diagnostics outside a polished comparison. A rating for one driver does not automatically extend to a new workload or another port.

For example, run the [port-owned General and Bespoke checkers](https://github.com/Adapton/adapton-ml/tree/7bcc1088bfa0c0fdfca3dd7dee7b0adeecf154b3/tools/report030/polished) and consult [Report 026](reports/026/index.html) for the original measurements. Selecting binders whose uses extend across chunks changes the edit schedule. Replacing scope lookup with a chain of arithmetic definitions changes the benchmark.

## Code ownership and the reader’s appendix

Each implementation repository (for example, adapton-ml or adapton-rs) owns its executable benchmarks, Fresh controls, peer adapters, drivers, validation and build instructions. Link each measured series to that repository at the exact commit, including the entry point and driver. A checkout of the port must be enough to reproduce its computation with the documented dependencies. Keep samples, aggregation, plots, narrative and publication code in the reports repository. A historical sample can support a labeled reference curve.

If a client exists only in an earlier study, establish its runnable source in the port first. Verify provenance against the original executable sources and reference behavior. Run the comparison there. When the executable source is missing, document the gap. Never mine an appendix, code block, explorer, rendered page or generated listing to supply an experiment. This applies equally to automated agents and human authors.

Give each benchmark an appendix subsection. Show syntax-highlighted code and margin notes explaining the computation, edit, root demand and observable result. Show the important differences between variants. Readers should be able to understand the report without opening GitHub. Generate excerpts from pinned port sources or maintain checked, clearly labeled excerpts. The dependency goes one way, from runnable port source to readable report. A listing can omit boilerplate and is never an experimental input.

## Manuscript outline

For each new batch of results, follow [Revising an exploratory performance report](PERF_EXPLORE_REVISIONS.md).

1. **Abstract.** Tell the whole story in a short paragraph. Name the client, the choice it faces, the experiment, the qualitative finding and a limit. Make sense without the interactive plots.
2. **Introduction.** Walk through one concrete input, edit and demand. Explain why two plausible choices might trade places. End by stating the questions the experiments will answer. Save detailed mechanisms, caveats and interpretations for Discussion.
3. **Implementation.** Gather the improvements used by the current clients. Follow one edit through their data structures and explain what each optimization preserves. Put alternatives and discarded designs in Discussion.
4. **Experimental setup.** Explain the contract before the first plot. Give enough detail to reconstruct a run. A reader should know what an answer contains, how much work is still deferred and whether the contenders answer the same question.
5. **Experimental results.** Lead a tour, one question per subsection. Give the answer first. Point at a particular plot selection or table row and quantify the effect with units, denominator and horizon. Describe an exception or close race when it affects the answer. Use the next question to motivate a change of scale, control, edit or demand. Give any new setup before its results. Place a revision comparison in one subsection and use the chosen current version consistently elsewhere.
6. **Discussion.** Explain plausible mechanisms, what the evidence rules out, threats to validity and the next discriminating test. Distinguish a timing observation from a causal explanation. Address negative results and any change in semantics explicitly.
7. **Related work.** Link primary papers, implementation documentation and prior reports where relevant. Say which idea or baseline each supplies and how the new experiment differs. A list of links alone leaves that work to the reader.
8. **Conclusion.** Return to the opening client. Answer its decision in words and explain which conditions change the answer. State what remains unresolved. Introduce no new result here.
9. **Reproduction and appendices.** Link exact revisions, jobs, commands, raw data, checks and historical editions. Put extended listings, controls, histories and derivations here when they would interrupt the tour.

## Experimental setup checklist

- Record the client, plain control and variants. Under each exact legend name, link the implementation and explain what it receives, builds, retains, invalidates and repeats. Specify what Fresh can reuse. State which revisions actually appear on each graph.
- Describe distribution, seed, units, sizes, chunking policy and observed chunk sizes. Give the first two edits, their addresses, reversals, edit horizon and demanded output. Identify static specialization, packed outputs and any preparation done outside the timer.
- Define demand zero and later timestamps, timing mode, setup costs, exclusions, host and toolchain, run order, repetitions, aggregation and uncertainty. Label measurements, models, history probes and imported data separately. Explain the independent oracle and number of answers checked.
- Identify the numerator and denominator for every ratio. Distinguish speedup over Fresh from a win over an incremental peer. Report first and sustained strict leads through a named horizon and say explicitly when neither occurs. For cumulative medians sum each run before taking medians. Include typical individual repair costs separately. Never infer cumulative time from a median edit.
- Attach a polish rating to the particular workload, implementation, demand and baseline that earned it. A short agreement fixture does not inherit a rating from another client with a similar name.

## Making comparisons visible

Define [Demanded and Standing](TERMINOLOGY.md) before comparing them. Name the actual policy on each curve. Separate the mode from the number of results, how often the caller requests them and how many assignments precede an observation.

**Put a stacked fraction where the reader sees the comparison.** Use readable words above and below the bar. Include it above the relevant table or figure and in new standalone ratio plots so a PR image is self-contained. Repeat it when the baseline changes. Give an accessible text equivalent. See [Report 041](https://adapton.github.io/adapton-reports/041/#next) and its [fraction renderer](reports/039/comparisons.py).

| Question | Numerator | Denominator |
|---|---|---|
| How much does repair save over recomputation? | Fresh recomputation time | Named policy’s repair time |
| What does this Standing policy add over DD? | Demanded repair time | Named Standing policy’s repair time |
| What does buffering save? | Region repair time with publication on every write | API repair time with one publication per touched block |
| How close is the API to hand buffering? | Hand-buffered repair time | API repair time |

Above 1× favors the denominator. Below 1× favors the numerator. At 1× the times match. For example, a 0.18× gain over Demanded means Demanded takes about 18% of the other policy’s time. That policy may still beat Fresh. Show both baselines on matched trials when both questions matter.

- **Speedup** plots vary input size. Fix the edit and observation contract within a curve. Label chunk widths and units. For the Anderson repair plots, sum elapsed time over the same repairs in each trial, exclude initial construction, divide within each pair and report the median of those ratios. Keep the range available. Explain any different estimator.
- **Cross-over** plots vary completed edits or batches. Show cumulative elapsed time from initial demand, including setup. Lower is faster. Give the first strict lead and the first lead sustained through the stated horizon. Show when neither occurs. Distinguish a cold build, a primed build and a session charged for priming.
- **Tuning** can yield two useful widths. Report the width minimizing total elapsed time through a named horizon and the width reaching the earliest sustained cross-over against Fresh. Preserve ties, the tested range and cases with no crossing.
- **Across implementations**, show absolute time alongside speedup relative to each implementation’s own Fresh. A larger speedup can accompany a slower repair. Keep ratios separate from paired values in tables. Use distinct columns for two durations or two crossing points.

Record power source, selected profile, CPU affinity, governor and energy preference where available. Keep original runs alongside replays. A profile change between sessions with different load does not isolate a power effect. Collect execution counts and history separately from timings. Explain work outside the counters.

## Illustrations and explorers

Show the mechanism behind a result. Let readers follow an edit, identify shared work and inspect the answer. A small interactive model can use sums to make a fingerprint example checkable by hand. Label the simplification and distinguish it from a recorded trace. Provide a text explanation, keyboard controls, readable mobile layout and reduced-motion behavior.

Use stylized botanical illustrations where they help explain dependencies at different scales. Link the full illustration from an Artwork section, credit its provenance and explain the analogy. Keep the [artwork archive](https://adapton.org/art/) curated for stylized work. Ordinary diagrams, plots and explorer screenshots belong in the reports. See the [gallery maintenance notes](https://github.com/Adapton/adapton-homepage/blob/gh-pages/art/_README.md).

## Before publication

Check every section and subsection in the rendered page, including appendices and Artwork. Each heading needs a unique, stable ID, a visible `#` link and a `copy link` chip. On phone and desktop widths, test the controls by keyboard as well as pointer. From a different fragment, copy a section link and open it in a fresh tab. Verify it lands at that heading and that copying left the original page in place.

Regenerate from the checked-in sources. Recompute headline values from raw samples. Check the first, crossing and final points, controls and deep links at phone and desktop widths. Verify the report index, build and deployment. Follow the [publication instructions](README.md), [benchmark guide](BENCHMARKS.md) and [experiment guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md).
