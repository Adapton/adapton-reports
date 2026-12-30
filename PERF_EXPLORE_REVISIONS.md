# Revising an exploratory performance report

Apply this process whenever a new set of measurements arrives. Read [Dreyer’s writing advice](DREYER.md) again and use the [performance report template](PERFORMANCE-REPORTS.md). A revision usually requires rewriting or substantially revising the whole report.

## Decide what the evidence supports

Write down the client’s decision, the question the old evidence left open, what the new experiment resolves and where the answer changes. Check the workload, demanded output, oracle, baseline, timing boundary, implementation revisions and machine before comparing runs.

Review every series, table, default selection and numerical claim.

- Keep unaffected observations with their provenance. Preserve valid controls and negative results even when they complicate the story.
- Replace every result that stands for a current implementation but measures a superseded approach. Rerun affected comparisons with matched controls. Recompute summaries, ratios and crossovers from those samples. If the replacement is pending, withdraw the claim and name the gap.
- Keep historical raw data and replay instructions accessible by revision. Label any old design retained for a specific comparison as a historical control. Never silently combine different machines, workloads or timing boundaries.

## Rewrite around one question

Start with a concrete edit. Plan the abstract around context, gap and contribution. Expand that argument in the introduction. Follow the same example through the sections below.

1. **Introduction.** Give the reader a decision and explain why either choice might win.
2. **Implementation.** Gather all improvements that make up the current state of the art for each measured client. Explain how they work together, which invariant each preserves and what work remains after the example edit. Identify the source revision and distinguish shared policies from client-specific choices.
3. **Experimental Setup.** Specify the inputs, edits, demands, checks, controls, timing boundaries and repetitions.
4. **Experimental Results.** Answer the opening questions in order. Separate startup, repair and cumulative cost. Explain how to read every figure and where the conclusion changes.
5. **Discussion.** Explore the implementation space here. Explain options tried and set aside, evidence for those decisions, confounds, remaining uncertainties and useful follow-up experiments. Distinguish observed costs from proposed causes.
6. **Conclusion.** Return to the client’s decision and give a conditional answer in words.

Keep related work and reproduction material as in the template. Read the abstract, introduction and conclusion together. Then read every section in sequence, checking paragraph transitions, headings, captions, interactive defaults, code listings, links and the series blurb against the revised argument. A reader who stops at the abstract should get the same answer as one who inspects the raw runs.
