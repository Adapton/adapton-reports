# Report 020 · Named FIFO replay

The driver runs independently of the game. Use OCaml 5.3.0 and the same adapton-ml engine as [the search pilot](../README.md). With that engine built in ../engine, run from this directory in Bash.

```sh
ocamlopt -I +unix unix.cmxa -I ../engine ../engine/{siphash,symbol,proj,history,engine}.cmx fifo.ml -o fifo
./fifo check
python3 figures.py
./fifo > results.csv
python3 summarize.py
```

The pinned engine revision is 2c62f8f766c1a0fae20022a06c857676d2e9dc0f. The check runs randomized insertion and deletion, undo, empty pops, repeated payloads, and drains retained versions against OCaml Queue. It compares the exposed paths with the plain Cartesian tree after every test command. The miniature history is generated twice in History mode and compared byte for byte. The figure generator checks selected events in that history against the captions. Keep the repository layout so it can import the shared DCG markers.

Each command has a distinct natural-number name in a stream. IDs in this driver index a precomputed table for 0 through 199999. A pop carries an opaque request payload. Its result pairs that request with either the oldest named item or None. Each run uses a fresh engine and external tables. The two open lists are persistent values passed between spans. The newest value comes first in the rear list. Sealed lists are in FIFO order. A span version is interned by exact reversed content, including push names. Each distinct version ending at a given push receives the next revision under that push. Handles and lazy suspensions are local to an engine run and retained until reset. Interleaving independent sessions would require separate namespaces and tables. The code is a study, with no reclamation policy.

The steady state begins with 256 pushes followed by 8192 pop/push pairs, then 256 pops. Insertions occur after the first pair. Each repetition alternates eight new edits with undo. A changed payload keeps its command name. A paired edit inserts push then pop. A shift inserts push alone and leaves a final item. Stream partition, level precomputation and reference generation precede timing. Timed replay names the command cells, visits every command span and collects one result list per span. Fresh Queue consumes the same partition. Repetition zero uses Performance counters and checks final queues. Repetitions 1 through 5 use Timing mode and check all pop answers outside timing. Allocation deltas include counters and result construction. Measurements are single-host observations.

The summaries report per-column medians. Total time takes the median across five sums, each containing the initial run, eight edits and eight undos. A negative item level means no item chunking. A command starts a new span when its whole level reaches the command threshold. A push closes a chunk when it reaches the item threshold. The two thresholds are independent. The largest reversal counts reversed middle-queue entries per reversal, excluding transfers of the open chunks. Lazy bodies count actually evaluated OCaml suspensions. The eager comparison uses strict front append and rear reversal. The lazy implementation also pays for interning descriptors and retaining promises, so their difference cannot be attributed to laziness alone.
