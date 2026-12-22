# Report 030 scaling workload card

Keep the original study intact. Run the same pinned release drivers on three
larger synthetic sizes per family, 120 edit steps with full demand after each.
Check every output against the Python references before timing. Rotate method
order across 12 fresh-process rounds. Time setup and initial demand together,
then input writes plus root demand. Exclude plan construction, input chunk
preparation, parsing and serialization. Keep fresh evaluation as a control.

- List and tree, unsorted and sorted, use 1024, 4096 and 8192 seeded items.
  Keep level cuts at K=6 and check K=4 and K=8 at 4096. Alternate a removal
  and a replacement at distinct original slots. Keep flat intermediate results.
- Type checking uses 64, 256 and 1024 pairs. Change an integer to a sum,
  then a float, then restore. Rename at seeds 27 and 2026 keeps binding edges
  and changes spelling at 128, 512 and 2048 definitions.
- Scope repeats the manifest's six-slot block 16, 64 and 256 times. Walk ten
  transitions in one block, then move to another. One transition changes two slots. Demand all blocks.
- Key sort uses 256, 1024 and 4096 records with stable ID tie breaks.
  Move one key and undo. Demand four ordered partitions covering all keys.
- QuickHull uses 256, 1024 and 4096 intervals of the concave parabola
  (i, -i²). Every active index belongs on the upper hull. Each dyadic interval
  splits at its midpoint by maximal vertical gap. Only odd leaf pivots are
  removed and restored. Keep all higher pivots fixed and concatenate the
  half-open segments plus the final endpoint. Check against active IDs.
  This measures gate repair, excluding pivot search, publication and readback.

The separate publication probe runs outside the timing harness.
