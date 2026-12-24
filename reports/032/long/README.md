# Do private leaves stay ahead as edits accumulate?

[Session times, final leads and paired differences](results.md)

The [private slot study](../slots/README.md) found that a cheaper graph
could finish ahead even when its repairs cost more. We extend the same
streams and test a second optimization. If a leaf has one permanent
edge to a row with no readers, can a write signal that edge directly?

## What lasted?

At batch 8,192 direct signaling improved both private clients over
their ordinary signaling controls on every paired seed for all eight
configurations on both targets. The best representation still depends
on width and how many leaves change at once.

### Chrome after js_of_ocaml

SoleBits led Incremental in all eight session medians through batch
1,024. Six leads lasted through batch 8,192. In the other two jobs,
eight edits per row at widths 128 and 512, Incremental took its final
lead at batches 2,522 and 2,209 respectively. At width 512 the session
ended at 433.9 ms for Incremental and 498.8 ms for SoleBits. At the
same width with one edit per row, SoleBits led throughout and finished
at 197.3 ms versus 273.2 ms. All three paired seeds agreed on the
winner in each of the eight final comparisons.

Scanning without an index is a different trade-off. Slots beat
Incremental in two of eight final Chrome medians. Direct signaling
raised that to four for Sole. With eight edits per row at width 8,
Sole took 65.7 ms versus 87.0 for SoleBits and 104.9 for Incremental.
The same fan-out restriction justified both direct implementations.
It could not decide whether the index was worth maintaining.

### Native OCaml

SoleBits finished ahead of Incremental in four of eight configurations.
With one edit per row at width 128, Incremental took the final lead at
batch 6,362 and finished narrowly ahead (24.976 versus 25.255 ms).
SoleBits stayed ahead throughout at width 512 with one edit per row.
Both targets favored Incremental at the two widest settings with eight
edits per row. These results describe the measured horizon only.

## Clients and restrictions

* **Slots** preallocates private leaves, uses ordinary signaling and
  scans the row for signaled edges. **SlotBits** uses the same graph
  with a two-level index for finding signaled edges on long rows.
* **Sole** and **SoleBits** respectively change just the signal path.
  A changed write invalidates the cached leaf and marks its sole row
  edge with the usual setter. This preserves alignment and mask updates.
  Repeated writes before demand coalesce. No other reader can need a
  signal, since each row is a top-level root without downstream readers.
* **Incremental** maps each watched integer to a derived integer and
  observes the same weighted sum via Jane Street Incremental's flat
  `I.all` client. Physical and structural equality agree on the integers.

All Adapton clients settle each signaled leaf and reuse saved observations
when rebuilding a sum. The direct signal shortcut requires an established,
unchanging connection. Shared leaves, nested consumers, replacement and
history require additional handling. This isolated diagnostic measures
elapsed time and engine counters. It does not measure space or Hazel.

## What the editor does

The [shared driver](https://github.com/Adapton/adapton-ml/blob/2831840d1e072dc4a6c9e430e823f5022121a093/tools/report030/wide.ml)
demands all 16 weighted sums at opening and after each of 8,192 batches.
At position j, the contribution is the integer input divided by two,
rounded down, times 1 + (j mod 17). Each batch edits one or eight
positions per row, uniformly choosing one per equal-sized stratum.
For seed 17 and one edit per row at width 512, row zero first changes
position 320 from 970 to 971 and then position 408 from 254 to 255.
Both preserve the derived integer. Every eighth batch flips the next
bit instead, changing each edited derived value. Contributions can cancel.

## Validation and reproduction

Use the [long driver](https://github.com/Adapton/adapton-ml/blob/2831840d1e072dc4a6c9e430e823f5022121a093/tools/report030/long_slots.py)
and [workflow](https://github.com/Adapton/adapton-ml/actions/runs/51476282117).
Run `opam exec -- python3 -u tools/report030/long_slots.py 512 1` for
width 512 and one edit per row. Release builds use OCaml 5.4.1,
Incremental v0.17.0 and js_of_ocaml 6.4.1.

Each job rotates five clients through all starting positions for each
seed (17, 42, 73), alternating target order. Each sample uses a fresh
page or process. Input generation precedes the timer. Construction,
first demand and all writes and demands count. Compare checkpoints of
the same long session within one job. The larger edit array, runtime
warmup, rotation order and separate runners can affect comparisons
with the previous short study.

Separate runs check every result by recomputation and match all inputs,
edits and answers across clients and targets. They check the reader
back-links, cached values and cleared signals. A final probe checks
repeated writes and restoration. Direct signaling removes the general
reader scan from the engine counter. It still accesses the sole edge.

Each text file includes the Chrome version, COUNTS (opening and the
verified repeating batch counts in [fixed-link order](../links/README.md#reproduce)),
TRACE (width, edits per row, seed, rotation, target, client, cumulative
microseconds every 128 batches from opening, then construction time)
and LEADS. Each LEADS pair gives a starting batch and the comparison
of cumulative median times at that batch. Minus one favors Adapton,
zero is a tie and one favors Incremental. The runner records every
change in this ordering using all 8,193 readings. A final lead begins
immediately after the last tie or loss. It makes no prediction beyond
the measured horizon.

The workflow archives full-resolution samples in `full.jsonl.gz`.
Run `python3 reduce.py` here to validate the matrix, check ordering
against every saved checkpoint and regenerate the tables.
