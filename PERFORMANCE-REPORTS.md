# Writing a performance report

A reader should be able to describe the client, predict what one edit might save, check that prediction on a graph and say when it fails. Write the report around that sequence. Keep the report number, stable section links and original data when revising it.

## Examples in this series

- [018](reports/018/index.html) starts with the nearest disk and returns to the stopping rule in the conclusion. The discussion explains why an unchanged answer can still cost work.
- [019](reports/019/index.html) follows a scientist refreshing a weather notebook. Its results separate building the index, discovering the edit and reusing the answer. Its explorer explains each implementation before asking the reader to compare them.
- [020](reports/020/index.html) moves from agreement between queue executions to reuse inside BFS and then to larger boards. Follow its separation of discussion, related work and conclusion.
- [021](reports/021/index.html) uses the pivot stream to connect a chain of QuickHull experiments. A changed experiment gets a local setup, its own evidence and a question for the next experiment.

Use these reports for their specific strengths. For a new study use the order below. Keep source listings, secondary controls and reproduction detail accessible after the main argument.

## Reusing polished benchmarks in a comparison

Start with the [polish register](reports/022/benchmarks.json) and the [curated examples](reports/029/index.html). Record the exact row, language, source revision, entry point, build recipe, parameters, Fresh implementation and demand that earned the rating. Check the language-specific evidence. Build and run the checked-in client and driver in the corresponding implementation repository at a pinned commit. Make a changed source fail visibly. Preserve the original algorithm, names, partitioning, data structures, cutoffs, export protocol, output representation and laziness. A similarly named standard fixture or a reconstruction from a diagram cannot stand in for that client.

1. **Reproduce the reference first.** Keep its original seeds, sizes, thresholds, distribution, edits and horizon as a separate series. Verify the same answers and compare the initial cost, cumulative curve and sustained crossover against the published evidence. Investigate material differences before interpreting a new comparison. Record host and version changes. Never divide times from different runs on different machines.
2. **Vary only the outer driver.** A documented experiment may choose valid input programs, sizes, seeds, edit targets or order, and an existing supported demand. Use the same choices for every participant. Precompute indices independently of timings and implementation state. Give the selection rule and retain the ordinary distribution alongside a stress selection. Report a changed demand separately. A new inner computation needs its own validation and polishing before entering a comparison.
3. **One edit, one demand.** Count construction and the initial root demand at edit zero. Then perform one indexed, constant-time logical edit followed immediately by one constant-time request at the designated root. Removal and restoration are two edits with two answers. Include all work needed to make each answer current, including any required stabilization passes. No batching, extra probes, deferred repairs, timed output scans or free precomputed solutions. Use the same observable result and extent of demand as the original client.
4. **Adapt the peer.** Share the ordinary computation where possible. Explain differences in dependency representation, preparation, memory retained and update protocol. Validate every demanded answer against an independent oracle outside timing, including identity, order and errors when observable. A stale or partial answer is a correctness result. Omit its speed ratio. If a matched port is missing, mark the gap and link the original evidence.
5. **Audit the report.** Trace every plotted series back to a source, driver, revision, check and sample file. Keep synthetic diagnostics outside a polished comparison. A rating for one driver does not automatically extend to a new workload or another port.

For example, use [Report 026](reports/026/multi.ml) for General and Bespoke. Selecting binders whose uses extend across chunks changes the edit schedule. Replacing scope lookup with a chain of arithmetic definitions changes the benchmark.

## Code ownership and the reader’s appendix

Each implementation repository (for example, adapton-ml or adapton-rs) owns its executable benchmarks, Fresh controls, peer adapters, drivers, validation and build instructions. Link each measured series to that repository at the exact commit, including the entry point and driver. A checkout of the port must be enough to reproduce its computation with the documented dependencies. Keep samples, aggregation, plots, narrative and publication code in the reports repository. A historical sample can support a labeled reference curve.

If a client exists only in an earlier study, establish its runnable source in the port first. Verify provenance against the original executable sources and reference behavior. Run the comparison there. When the executable source is missing, document the gap. Never mine an appendix, code block, explorer, rendered page or generated listing to supply an experiment. This applies equally to automated agents and human authors.

Give each benchmark an appendix subsection. Show syntax-highlighted code and margin notes explaining the computation, edit, root demand and observable result. Show the important differences between variants. Readers should be able to understand the report without opening GitHub. Generate excerpts from pinned port sources or maintain checked, clearly labeled excerpts. The dependency goes one way, from runnable port source to readable report. A listing can omit boilerplate and is never an experimental input.

## Manuscript outline

1. **Abstract.** Tell the whole story in a short paragraph. Name the client, the choice it faces, the experiment, a quantitative answer and a limit. Make sense without the interactive plots.
2. **Introduction.** Walk through one concrete input, edit and demand. Explain why two plausible choices might trade places. End by stating the questions the experiments will answer. Save detailed mechanisms, caveats and interpretations for Discussion.
3. **Techniques and experimental setup.** Explain the contract before the first plot. Give enough detail to reconstruct a run. A reader should know what an answer contains, how much work is still deferred and whether the contenders answer the same question.
4. **Results.** Lead a tour, one question per subsection. Give the answer first. Point at a particular plot selection or table row and quantify the effect with units, denominator and horizon. Describe an exception or close race when it affects the answer. Use the next question to motivate a change of scale, control, edit or demand. Give any new setup before its results. Place a revision comparison in one subsection and use the chosen current version consistently elsewhere.
5. **Discussion.** Explain plausible mechanisms, what the evidence rules out, threats to validity and the next discriminating test. Distinguish a timing observation from a causal explanation. Address negative results and any change in semantics explicitly.
6. **Related work.** Link primary papers, implementation documentation and prior reports where relevant. Say which idea or baseline each supplies and how the new experiment differs. A list of links alone leaves that work to the reader.
7. **Conclusion.** Return to the opening client. Answer its decision with concrete conditions and evidence. State what remains unresolved. Introduce no new result here.
8. **Reproduction and appendices.** Link exact revisions, jobs, commands, raw data, checks and historical editions. Put extended listings, controls, histories and derivations here when they would interrupt the tour.

## Experimental setup checklist

- Record the client, plain control and variants. Under each exact legend name, link the implementation and explain what it receives, builds, retains, invalidates and repeats. Specify what Fresh can reuse. State which revisions actually appear on each graph.
- Describe distribution, seed, units, sizes, chunking policy and observed chunk sizes. Give the first two edits, their addresses, reversals, edit horizon and demanded output. Identify static specialization, packed outputs and any preparation done outside the timer.
- Define demand zero and later timestamps, timing mode, setup costs, exclusions, host and toolchain, run order, repetitions, aggregation and uncertainty. Label measurements, models, history probes and imported data separately. Explain the independent oracle and number of answers checked.
- Identify the numerator and denominator for every ratio. Distinguish speedup over Fresh from a win over an incremental peer. Report first and sustained strict leads through a named horizon and say explicitly when neither occurs. For cumulative medians sum each run before taking medians. Include typical individual repair costs separately. Never infer cumulative time from a median edit.
- Attach a polish rating to the particular workload, implementation, demand and baseline that earned it. A short agreement fixture does not inherit a rating from another client with a similar name.

## Before publication

Regenerate from the checked-in sources. Recompute headline values from raw samples. Check the first, crossing and final points, controls and deep links at phone and desktop widths. Verify the report index, build and deployment. Follow the [publication instructions](README.md), [benchmark guide](BENCHMARKS.md) and [experiment guide](https://github.com/Adapton/adapton-consensus/blob/main/EXPERIMENTS.md).
