# Adapton implementation pitfalls

Use these counterexamples when porting [optimizations](OPTIMIZATIONS.md). For each proposed shortcut, identify what a caller can observe, then test that observation after an edit.

## Coalescing writes across an observation

Start with a byte equal to 3. Write 9, read the answer, restore 3 and read again. A buffer that keeps only the final assignment across both reads loses the first observation. Test the same writes with only the final read as a separate history. Check every requested output against Fresh. Preserve the observation boundaries for both [Demanded and Standing](TERMINOLOGY.md) and record which writes the editor publishes. See [Report 042](https://adapton.github.io/adapton-reports/042/#batching).

## Treating cutoff equality as permission to return an old value

A cutoff decides whether a particular dependency needs more work. Returning an earlier result to every caller makes a stronger claim. The caller can distinguish values that the cutoff considers equal.

Run this example in a fresh OCaml engine.

```ocaml
open Adapton

let sign negative = if negative then -0. else 0.

let () =
  let name = Symbol.text "signed" in
  let first = force (thunk name sign false) in
  let second = force (thunk name sign true) in
  assert (1. /. first = infinity);
  assert (1. /. second = neg_infinity)
```

The history should show a put and force, then a changed definition at the same name and another force. The second evaluation computes negative zero. OCaml's polymorphic comparison equates the two zeros. Returning the old positive zero flips the sign of the reciprocal. Check the answer directly even when the event sequence agrees.

The [general substitution in #10](https://github.com/Adapton/adapton-ml/pull/10) failed this test. Keep the newly computed result. Where a client can establish identity, share individual immutable components as in [mergeSort](OPTIMIZATIONS.md#sharing-pairs-after-a-leaf-deletion).

## Mistaking a shorter leaf for a single deletion

Start with occurrences A, B and C. Remove A and replace B with a distinct reference holding the same contents. The new array is one element shorter, but reusing the old B would expose the wrong reference. Also try reversing two surviving equal keys. Stable sorting must follow their new input order.

Require the surviving input pairs to be the identical objects in order with exactly one omission. Fall back to the ordinary sort if this check fails. Keep a snapshot of the old result and check it again after repair. See the [executable regression cases](https://github.com/Adapton/adapton-ml/blob/b49501a14567ec2bbb9b601a0231d32606a35a6f/test/sort_sharing.ml).

## Accepting a prefix when full output was requested

For an expected order of `[1, 2, 3]`, the truncated answer `[1, 2]` passes a prefix check. At full demand compare the exact length and every element with a fresh stable sort after every kept edit. For partial demand check the stopping rule as well as the returned values. Check occurrence symbols separately when duplicate values can hide a permutation.
