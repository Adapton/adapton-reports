## Proposed scope

Compare ordinary DefStatics with a graph-backed checker on the same visible program. Start with a test harness on top of Modular editors. Keep DefStatics as the default.

## Why

The [visible-cell comparison in Report 037](https://adapton.github.io/adapton-reports/037/#how-does-ordinary-defstatics-do) measures an editor answer. A count of rechecked definitions misses work such as preparing completion data. The graph and DefStatics can also agree on the location of an unused-variable warning while storing its details differently.

## Review questions

- Which warning fields do the editor and its consumers require? Can we compare the actual rendered diagnostic, its location and severity alongside the stored result?
- Can the policies consume the same prepared term and completion snapshot?
- When a reader changes binders, which dependencies must the graph retire?

## Proposed checks

- [ ] Match diagnostics, unused names, ranges, elaboration and completion on first demand, edit, undo and redo.
- [ ] Time the checker separately, then record which requests reuse evaluator pieces and how many bytes each path encodes.
- [ ] Include a distant sum with two inputs, an unused binder, a shadow and a renamed binder.
- [ ] Preserve the ordinary path for unsupported inputs.
- [ ] Record setup, per-class repair, cumulative visible-cell time and frame latency with interleaved orders.
- [ ] Keep experimental nested DefStatics separate from the ordinary checker.
