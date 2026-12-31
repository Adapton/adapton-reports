# Derek Dreyer’s writing advice for research papers

Derek Dreyer presented [*How to Write Papers So People Can Read Them*](https://people.mpi-sws.org/~dreyer/talks/talk-plmw20popl.pdf) at PLMW, POPL 2020. He credits Rose Hoberman of MPI-SWS as co-developer of the talk. These notes paraphrase their advice. The examples and the section-by-section application to Adapton are ours.

## Give the reader one question to follow

Dreyer asks authors to explain their contribution at several levels of detail. A reader who stops after the abstract should still understand the main finding. A reader who continues should learn why it holds, how to check it and where it breaks down. See [slides 55–65](https://people.mpi-sws.org/~dreyer/talks/talk-plmw20popl.pdf#page=55).

Use **Context, Gap, Innovation (CGI)** to plan the abstract. Expand the same argument in the introduction. For an empirical paper, the contribution can be a comparison that resolves an uncertainty. Consider [Report 040](https://adapton.github.io/adapton-reports/040/).

- **Context.** After a branch moves, a forest browser must find the root of each selected leaf.
- **Gap.** Measuring how much repair saves over rebuilding a contraction leaves a practical question open. Does the browser need a contraction to find those roots?
- **Innovation.** Replay the same moves and queries against two alternatives. Comparing repair with rebuilding reveals how much work survives. Comparing it with walking to the root reveals whether the browser benefits.

Give readers a concrete example before the general machinery. In [the swap diagram](https://adapton.github.io/adapton-reports/040/#key-idea), readers can follow one leaf to its new root before learning how contraction rounds work. Dreyer explains when to give the whole intuition first and when to develop one idea before introducing the next in [slides 70–84](https://people.mpi-sws.org/~dreyer/talks/talk-plmw20popl.pdf#page=70).

## Establish common ground on the page

A first-time reader shares the example you just gave them. They may know nothing about the previous draft. State the uncertainty that motivated the experiment in terms of that example. For instance, ask whether grouping values into arrays explains a tree’s speed advantage. Introduce the two leaf policies before comparing them. If a published result supplies essential context, cite it and explain the result locally. Apply the same test to the words inside a figure or a menu.

## Give each section a job

Here is how we apply those principles to the [Adapton performance report template](PERFORMANCE-REPORTS.md).

| Section | Job in the argument |
| --- | --- |
| Abstract | Give the context, missing comparison and qualitative finding. Say when the answer changes. |
| Introduction | Put the reader in the client’s position. Walk through one edit and explain why the obvious experiment leaves a question open. |
| Implementation | Trace the example through the current design and explain how its improvements work together. Save alternatives for Discussion. |
| Experiments · Experimental Setup | Define every term, policy, baseline, unit and plot label used in Results. Show what changes, what stays fixed and what the clock includes. |
| Experiments · Experimental Results | Answer one question at a time. State the finding, show the evidence and explain which uncertainty motivates the next comparison. |
| Discussion | Explain the result, test plausible alternatives and identify limits. Compare related work on the specific question it answers. |
| Conclusion | Return to the opening decision. What should the client do, and under which conditions would the choice change? |
| Appendix | Let readers audit the argument through code, data, reproduction instructions and secondary controls. |

Introduce background when the reader needs it. Put definitions close to the experiment they support. A new experiment with substantial new vocabulary can have its own setup before its results. Save detailed comparisons with prior work until the reader understands the contribution, as Dreyer recommends on [slide 86](https://people.mpi-sws.org/~dreyer/talks/talk-plmw20popl.pdf#page=86).

## Let experiments join the two narratives

For our performance reports, apply the point-sentence test at two levels. Read the story without the measurements. Can you explain the surprising result and say when you would choose differently? Then read each experiment on its own. Can you tell why the author measured this quantity and how it bears on the choice?

In Report 044 the opening question is whether cheap edits repay the cost of keeping a tree. Inside the experiment, show the reader the typical edit and the total time for the same workload. When those comparisons favor different clients, ask which edits consumed the time. This gives the next trace a job. In the conclusion, return to the risk of missing a costly change in tree shape. The reader already knows where to check the numbers.

See [how to connect the story to the measurements](PERFORMANCE-REPORTS.md#connect-the-story-to-the-measurements-in-each-experiment) for the house practice.

## Give each paragraph one point

**Flow** connects neighboring sentences. **Coherence** connects each sentence to the paragraph’s purpose. A paragraph can flow smoothly while drifting away from the paper’s question. Dreyer illustrates the difference on [slides 36–49](https://people.mpi-sws.org/~dreyer/talks/talk-plmw20popl.pdf#page=36).

Write a sentence that states the point, usually near the beginning. Use the rest of the paragraph to explain, support or qualify it. Then read just the point sentences in order. If they form a catalog of experiments, revise them until they explain how the evidence changes the reader’s answer.

## Make each sentence easy to follow

- **Move from familiar to new.** Begin with something the reader can recognize. Put the new information near the end, where it receives emphasis and can anchor the next sentence. See [slides 22–35](https://people.mpi-sws.org/~dreyer/talks/talk-plmw20popl.pdf#page=22).
- **Keep subjects short.** Dreyer credits Hoberman with the eight-word guideline for grammatical subjects. Use it to find sentences that make readers wait for the verb. It applies to the subject alone.
- **Keep names stable.** Give distinct concepts distinct names. Once readers learn *Demanded*, keep using it. Explain the raw label `direct` where readers encounter the data. See [slides 50–51](https://people.mpi-sws.org/~dreyer/talks/talk-plmw20popl.pdf#page=50) and our [terminology guide](TERMINOLOGY.md).

Consider this draft sentence.

> The cost of repairing the shortcuts affected by a move between trees can exceed the cost of a walk.

Start with the move the reader just saw.

> A move between trees can invalidate several shortcuts. Repairing those shortcuts can cost more than walking to the root.

The first sentence introduces the shortcuts. The second picks them up and ends on the alternative the next experiment will test.

## Original sources and further reading

- Derek Dreyer, [2020 slides and summary](https://people.mpi-sws.org/~dreyer/talks/talk-plmw20popl.pdf#page=87) and [2025 PLMW recording](https://www.youtube.com/watch?v=r9iQES8C2VA). The slide references above use the 2020 PDF.
- [Slide 20](https://people.mpi-sws.org/~dreyer/talks/talk-plmw20popl.pdf#page=20) credits Rose Hoberman and identifies three influences on the talk.
  - Joseph M. Williams, *Style: Toward Clarity and Grace* (University of Chicago Press, 1990).
  - Norman Ramsey, [*Learn Technical Writing in Two Hours per Week*](https://www.cs.tufts.edu/~nr/pubs/learn-two.pdf) and the [teaching notes linked from the slides](https://www.cs.tufts.edu/~nr/pubs/two.pdf).
  - Simon Peyton Jones, [*How to Write a Great Research Paper*](https://simon.peytonjones.org/great-research-paper/).
