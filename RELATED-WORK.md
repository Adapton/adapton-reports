# Recent related work

[Adapton implementation notes](https://adapton.github.io/adapton-reports/) · [Repository](README.md)

This reading list follows papers that cite Adapton. We record what each paper takes from the cited work and which questions it raises for our experiments.

## 2026

### No More Engine Support Required: Turning Any PyTorch Model into Fast LLM Inference

Ting Sun, Yixuan Qiu, Yanru Li, Quzhe Huang, Miaolei Zhang, Guangrong He, Xupeng Miao and ChonLam Lao. [arXiv:2612.18018](https://arxiv.org/abs/2612.18018), 11 December 2026.

**Where Adapton appears.** [Section 10, p. 12](https://arxiv.org/pdf/2612.18018#page=12) cites [16] alongside other work on incremental computation. [Reference 16, p. 14](https://arxiv.org/pdf/2612.18018#page=14) is Matthew A. Hammer, Yit Phang Khoo, Michael Hicks and Jeffrey S. Foster, [Adapton: Composable, Demand-Driven Incremental Computation](https://doi.org/10.1145/2594291.2594324), PLDI 2014, pp. 156–166.

**How the authors use it.** InferGen derives incremental inference from a PyTorch model. In autoregressive decoding, each step appends a token. InferGen analyzes which earlier results remain valid as the sequence grows. The authors contrast this restricted edit pattern with the broader changes handled by general incremental systems such as Adapton. The citation gives context. The paper reports no benchmark against Adapton.

**A question for our experiments.** Which dependencies could we avoid recording if the caller guaranteed that every edit was an append? [Report 019](https://adapton.github.io/adapton-reports/019/#trace) explores a complementary case in which inserting at the front changes the prefixes of a computation.

## Adding a paper

Consider papers that cite any Adapton publication. Check the passage and the bibliography, then add selected papers under their year, newest first. Link to the paper and the cited Adapton work. Give the section, page and reference number where available. Distinguish background citations, uses of Adapton, extensions and experimental comparisons. Keep our own questions separate from the authors’ claims.
