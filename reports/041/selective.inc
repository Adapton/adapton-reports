<h4 id="selective">What if the reader needs only one result in a hundred?</h4>
<p><strong>Demanded wins over immediate Region repair when the view is narrow. Waiting for the read reverses that result.</strong> In the shared-view experiment the whole sequence was always visible. Here the reader never asks for a global fingerprint. It asks for a vector of independent answers. Fresh can scan just the requested parts, too.</p>
<p>Try steps 2 and 4 in the replay. Region settles the edited tree immediately. Region on read keeps the same observations registered, leaves work pending and lets the first read of a dirty tree settle it. Both build all 100 independent regions up front. The application knows which tree received the write.</p>
SELECTIVE_REPLAY
<p>With one fixed list result, narrowing registration cuts executed leaves from 32 to 4 and joins from 106 to 12. Both Demanded and Region on read also execute 4 leaves and 12 joins. That amounts to 28 input and child reads within reductions, down from 244. Internal validation and observer scans are outside these counts.</p>
<p>With one moving result, the 32 edits instead cost Demanded 17 leaf evaluations, including first visits, and Region on read 8. Region already evaluated every root at startup. Charging that work changes which policy pays off.</p>
BOTH_METRICS
<p><b>List · 1,024,000 bytes · fixed window.</b> The last column repeats the comparison with a second policy shuffle. The rows compare repair only. A value below 1× in either gain column favors Demanded.</p>
<table><tr><th>Port</th><th>Read</th><th>Policy</th><th>Over Fresh</th><th>Over Demanded</th><th>Repeat over Demanded</th></tr>
<tr><td>Rust</td><td>1%</td><td>Region</td><td>7.96×</td><td>0.32×</td><td>0.33×</td></tr>
<tr><td>Rust</td><td>1%</td><td>Region on read</td><td>32.44×</td><td>1.34×</td><td>1.34×</td></tr>
<tr><td>Rust</td><td>100%</td><td>Region</td><td>500.02×</td><td>2.20×</td><td>2.26×</td></tr>
<tr><td>OCaml</td><td>1%</td><td>Region</td><td>8.42×</td><td>0.36×</td><td>0.40×</td></tr>
<tr><td>OCaml</td><td>1%</td><td>Region on read</td><td>44.91×</td><td>1.78×</td><td>2.14×</td></tr>
<tr><td>OCaml</td><td>100%</td><td>Region</td><td>626.72×</td><td>1.80×</td><td>1.94×</td></tr></table>
<p><strong>For a short session, Fresh can still be cheapest.</strong> At 1% fixed list visibility, Fresh finished all 32 edits first in both ports and both runs. Even the fastest repairs could not recover their initial cost. At 100%, Region sustained a lead over Fresh from edit 1 in both ports in the main run. The fixed 1% list process peaked at 5.07 MiB for Demanded and 4.94 MiB for Region in Rust, versus 9.20 and 11.20 MiB in OCaml. These are median process peaks including runtime and I/O.</p>
SELECTIVE_FIGURES
<p>Each point uses five paired process trials under the performance profile on AC, CPU 2. The main run used shuffle seed 4102. The separate repeat reversed port order and replayed the largest size at 100% then 1% with seed 4103. Load varied substantially. The OCaml 1% fixed list Region gain ranged from 0.028× to 0.374× in the first run. Compare paired ratios and check their ranges. The repeat is separate from the plots.</p>
<p><a href="SELECT_rs/docs/anderson/blocks/selective.md">Rust tables and repeat</a> · <a href="SELECT_ml/docs/anderson/blocks/selective.md">OCaml tables and repeat</a> · <a href="SELECT_rs/docs/anderson/blocks/selective.py">History and oracle</a> · <a href="SELECT_rs/examples/anderson_blocks/demand.rs">Rust implementation</a> · <a href="SELECT_ml/bench/anderson/blocks/demand.ml">OCaml implementation</a>.</p>
