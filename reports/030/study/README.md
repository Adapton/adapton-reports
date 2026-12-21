# Report 030 · workload card

Compare equivalent small dependency graphs within one language. For each method
use a fresh process per complete trace. Feed the v8 manifest from commit
984fe05325cd39cdd5da3b569775e38335e546a7 to plans.py. Standard Python
oracles check every output before timing. Repeat 21 times rotating the three
methods. Record monotonic nanoseconds per step. Exclude executable startup,
plan compilation, text parsing, process shutdown and answer formatting.
Charge graph construction at zero, writes and full root demand afterward.
Fresh reruns every operator from the edited inputs. See the workflow for pins.

- 300 seeded items (seed 10), with original slot IDs. Remove slot 0 then
  replace slot 107 by 753 on the sorting traces. Rebuild the affected input
  chunk outside timing and send its replacement. Cut before IDs whose upper
  hash limb has at least K trailing zeros. Preserve original boundaries after
  deletion. List plans right-fold chunk outputs. Tree plans bisect chunk ranks.
  Each internal node concatenates or stably merges ordered values. One eager
  flat answer per node. No lazy prefix demand or dynamic rechunking.
- Eight pairs of definitions. Change a0 to an integer sum then a float.
  The input tag determines the literal type. Addition checks both operand
  types. These direct edges specialize the program, bypassing trie lookup.
- Rename uses seeded terms and target slots. Derive operand spellings from
  the referenced binder records, keeping duplicate reads. Scope starts with
  104006 then 124006 then 104206. Carry the visible binder and its type.
  Both return full witness records. No text parsing or source rewriting.
- The two checkpoint plans remove and restore pivot 6 and change and restore
  the second key. Reuse the fixed partitions and range cuts. Omit publisher
  side effects and reader probes. Check hull order and stable sorted keys.
  These runs measure output computation only. No trace agreement is claimed.
