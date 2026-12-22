# Writing a performance report

A reader should be able to describe the client, predict what one edit might save, check that prediction on a graph and say when it fails. Write the report around that sequence. Keep the report number, stable section links and original data when revising it.

## Examples in this series

- [018](reports/018/index.html) starts with the nearest disk and returns to the stopping rule in the conclusion. The discussion explains why an unchanged answer can still cost work.
- [019](reports/019/index.html) follows a scientist refreshing a weather notebook. Its results separate building the index, discovering the edit and reusing the answer. Its explorer explains each implementation before asking the reader to compare them.
- [020](reports/020/index.html) moves from agreement between queue executions to reuse inside BFS and then to larger boards. Follow its separation of discussion, related work and conclusion.
- [021](reports/021/index.html) uses the pivot stream to connect a chain of QuickHull experiments. A changed experiment gets a local setup, its own evidence and a question for the next experiment.

Use these reports for their specific strengths. For a new study use the order below. Keep source listings, secondary controls and reproduction detail accessible after the main argument.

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
