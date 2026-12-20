# Replay prototype

Serve the reports directory over HTTP and open /023/ with WebGL 2 enabled. The viewer loads local assets, including Three.js r170 from the npm three package under the [MIT license](vendor/LICENSE.txt). It does not invoke Fumola.

For the 24-point fixture, follow [Report 021’s build instructions](../021/study/scaling/README.md) through single.sh. With d set to that absolute build directory and the current directory here, run

```bash
bash ../021/study/scaling/fixture.sh "$d" >history.json
bash coordinates.sh "$d" >points.csv
bash capture-output.sh "$d"
bash expanded.sh "$d"
python3 derive.py
python3 layers.py
```

The fixture uses K2 on both ends, seed 12345. The history records a complete initial demand, removal of point 6 and restoration with a demand after each. The outer input generator exports x and y separately. No reflected code runs inside a thunk. The prototype replays events from an archived history. It does not implement a runtime snapshot API.

derive.py uses the fixture’s name conventions and stable first occurrence of each site. Coordinates are whole units with z an integer multiple of 10¹². The viewer uses an orthographic projection and rotates the camera. It draws the domain outline by sorting this circle by angle. No computed hull is inferred from the guide. Node versions share their site. The action map retains IDs even when several arrows are grouped. Full values and intermediate events stay in history.json. The default scope hides Here. The three completed frames use a root traversal. Between checkpoints the player displays sites observed up to the cursor and is not a graph liveness or reachability oracle.

The default recursive view uses a separate teaching implementation in expanded.ml. It exposes the input tree, recursive calls and cons destinations at finer granularity. expanded.sh checks the post-demand chunks and output tree against the K2 snapshots. layers.py follows each current node trace from demand at completed events 657, 816 and 981. The shared frame keys refer to the corresponding K2 checkpoints. Pivot playback orders active cons puts by edge ID. Pointer links, membership and geometry guides are separate from actions.

## mergeSort

Run `bash merge.sh "$d"` with the same absolute OCaml build directory as above. The
23 occurrence symbols are chosen by whole level for a small deterministic layout.
The program checks both complete stable output orders, writes history to merge.json
and exports links and occurrence labels to merge.txt via outer peeks. Each stream
line names a producer, its chunk and its next thunk. The viewer associates the two
snapshots with completed demands on either side of the write to head. It projects
3D positions with Three.js and uses SVG for the glyphs and picking.

The mergeSort movie folds the edit suffix of merge.json in event order.
Each step retains the layout of the initial answer. The display tracks current
site versions, installed actions, signal state and nested repair intervals.
It uses the two outer snapshots for values only once the corresponding version
is published. It checks the reconstructed final edge IDs, versions and result
times against the independently extracted final frame. Playback delays are for
inspection and have no performance interpretation.

Run `bash values.sh "$d"` after both fixture scripts. It recompiles each fixture
with observe.ml and checks that the JSON histories remain byte-identical. The
two *-values.txt files contain names whose stored values changed, one row per
edit. The comparisons include diagnostic counters, which are outside the
rendered graph. The fixture uses immutable values and distinct space-free names.
The observer is specific to these fixtures and uses internal engine access.
The two viewers share settled.js. Each edit ends with a derived display frame
after matched force and repair ends. QuickHull preserves detached traces so a
subsequent edit can reach a previously detached thunk.
