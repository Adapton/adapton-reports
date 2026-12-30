# Adapton report terminology

## Demanded and Standing

**Adapton has two modes, Demanded and Standing.** The distinction is how the caller asks for a result across edits.

| Mode | What the caller does | Example after an edit |
|---|---|---|
| **Demanded** | Use the demand-driven (DD) API, the most direct use of Adapton. Ask for the result when needed. | Update the inputs, then force the root. The dynamic computation graph (DCG) repairs dependencies needed by that request. |
| **Standing** | Register an observation that remains in demand across edits. | Update the inputs, stabilize at the chosen boundary, then read the observed value. |

Use **Demanded** opposite **Standing** and in compact legends. Use **Demand driven** where two words fit, and **demand-driven API (DD)** in prose. Expand DD on first use. Reserve **DCG** for the graph. Both modes can use an ordinary DCG.

**Fresh** is a recomputation baseline. Specify what it rebuilds, copies, scans and can reuse. A demand is an observation request in either mode. Asking for a value does not by itself identify the mode.

### Reading the Anderson benchmarks

| Label | Meaning in [Report 041](https://adapton.github.io/adapton-reports/041/#standing) |
|---|---|
| Group | Standing registers the ordinary DCG root. Compare Group with Demanded to study registration and stabilization. |
| Region | Standing uses a fixed graph. Storage, scheduling and equality checks can change together. |
| Bundled | A Region output carries the whole result and the left summary together. |
| Pair | The OCaml experiment lets the caller request the two outputs separately. |

These are study-specific policies. Describe the actual implementation when applying the mode names to another client. For example, reading a cached subtree on request alongside a registered root gives the two outputs different observation contracts.

**Primary and secondary demand** name the results being read. In the [two-view experiment](https://adapton.github.io/adapton-reports/041/#next), the primary result is the fingerprint of the whole sequence. The secondary result is the fingerprint of its left half. Say how often each is read and whether the two can be forced independently.

**Batching** describes how writes are grouped. Specify when writes become visible, when the graph is repaired and when a result is read. One stabilization per batch and one publication per touched block are separate choices. Either mode can receive several input changes before the next observation.

## Interpreting raw names

Read the repository, driver, port and revision before translating a label. Keep identifiers intact in commands, code, CSVs and historical artifacts.

| Context | Raw name | Reader-facing description |
|---|---|---|
| Anderson block drivers in [adapton-rs](https://github.com/Adapton/adapton-rs/tree/1473097364a8ce079609e16df4dff650529855f1/docs/anderson/blocks) and [adapton-ml](https://github.com/Adapton/adapton-ml/tree/3b34bc536ffba828fabf70e7a57989d9807275c4/docs/anderson/blocks) | `direct` | Demanded (DD) |
| [One-worker driver](https://github.com/Adapton/adapton-rs/tree/1473097364a8ce079609e16df4dff650529855f1/docs/anderson/psac), port `rs` | `direct` | Demanded (DD) |
| Same driver, port `cpp` | `direct` | Our PSAC++ client publishes each write and propagates once per batch. |

Use each system’s own terminology for its API. [PSAC++](https://github.com/cmuparlay/psac/blob/2bb497ff29c227867228d4bedc7864af0fe06f52/README.md#L73-L83) writes modifiables with `psac_write` and propagates updates with `psac_propagate`. The per-write and buffered editors are benchmark choices. The raw key belongs to our driver. A direct traversal, direct static answer or older tool’s Direct mode keeps its local meaning.

## Invariant maintenance and trace repair

These terms describe what the computation preserves. They answer a different question from Demanded versus Standing.

- **Invariant maintenance** uses an update/query API to maintain a property. A balanced search tree can maintain key order as elements change.
- **Trace repair** retains dependencies from running a program. An incremental merge sort can reuse demanded merges when the input changes.

A client can maintain an index and repair a computation over its queries. State which layer the experiment measures. When translating a paper, distinguish reproducing an input/output workload from implementing its data structure, algorithm or work bound. See [Report 039](https://adapton.github.io/adapton-reports/039/#distinction).
