# Revising an exploratory performance report

Apply this process whenever a new set of measurements arrives. Read [Dreyer’s writing advice](DREYER.md) again and use the [performance report template](PERFORMANCE-REPORTS.md). A revision usually requires rewriting or substantially revising the whole report.

## Write each revision for a first-time reader

Assume the reader has never seen this report, its data or the conversation that prompted a revision. Introduce the problem, the available choices and the missing comparison using the reader’s example. Explain why the comparison matters even if the reader never learns how the study developed.

For example, “Our earlier comparison gave only the level tree a choice of leaf sizes” asks the reader to reconstruct a previous draft. Start from the scientific question instead. “A tree can store one value per leaf or group several values in an array. If only the level tree uses arrays, a faster run could reflect either the tree shape or the leaf size. We give both trees the same arrays so we can compare how they group them.”

Name each experiment by the question it answers or the condition it tests. In prose, plots and menus, replace labels such as “earlier,” “new,” “original” and “as before” with the relevant distinction, such as “one value per leaf” or “matched chunk boundaries.” When history matters to the argument, identify the work, explain its relevant design and cite it. Keep build chronology and superseded runs in the reproduction notes.

### Check before publication

- Read the opening with the previous draft and change log closed. Can a newcomer describe the client’s decision, the competing explanations and the observation that separates them?
- Read each caption, control group and table in place. Can the reader identify each comparison, baseline and unit using only what the report has introduced so far?
- Search the whole page, including generated text, for references to prior versions and unexplained words such as “still,” “again” and “now.” Resolve the missing context wherever the words require knowledge of the revision process.
- Read the conclusion against the opening example. It should answer the same question without relying on what changed between drafts.

## Check the story against each experiment

- Read the blurb, abstract, introduction, discussion and conclusion together. Move benchmark numbers into the experiments. Replace each removed number with its meaning for the client, including the condition that limits the claim.
- Read the opening and closing sentences around each figure. The opening should make a prediction or pose a question. The closing should explain what the measured comparison settles and what remains open.
- Trace each qualitative claim back to a particular trial, panel or control. Verify that the displayed baseline, time boundary and default selection support it. Keep contrary cases visible. If the interpretation changes, revise the opening and ending together.
- Follow the [report guide](PERFORMANCE-REPORTS.md#connect-the-story-to-the-measurements-in-each-experiment) when deciding where exact examples, formulas and replay details belong.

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
