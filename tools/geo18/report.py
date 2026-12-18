"""Rebuild from trials.csv using Python 3 and Pygments."""
from pathlib import Path
from pygments import highlight
from pygments.lexers import OcamlLexer
from pygments.formatters import HtmlFormatter
from study import read,marks,methods,updates
import json,re
here=Path(__file__).parent
data=read()
assert len(data)==63
data.update(read('double.csv'))
assert len(data)==75
data.update(read('miss.csv'))
assert len(data)==87
data.update(read('gap.csv'))
data.update(read('head.csv'))
assert len(data)==108
data.update(read('buckets.csv'))
assert len(data)==129
data.update(read('membership.csv'))
assert len(data)==150
data.update(read('scale.csv'))
assert len(data)==166
write_costs={**updates(),**updates('scale-updates.csv')}
assert len(write_costs)==21
notes={
'geometry':('One distance for three shapes','A point is a disk of radius zero. Expand the core box by r only for placement. The squared distance between cores and the sum of radii give the exact distance without rounding. Constant work.','geometry'),
'compare':('Which object comes first?','Swap the two arguments at most once. With d = r − s, the comparison is between a − b − d² and 2d√b. Check the sign before squaring. Products fit the 63-bit OCaml integers for this world.','geometry'),
'address':('A stable address','Start at 1. Each quadrant appends an x bit and a y bit as one base-four digit. A point exactly on a split goes to the high side. The list comes back deepest first. At most eight subdivisions per object.','placement'),
'seams':('Index a straddler along its other axis','A vertical crossing fixes x and lets y keep splitting. The negative ID encodes the host quadrant, axis and binary prefix. The 512 slots per namespace accommodate a leading 1 and eight more bits. In this baseline, objects crossing both axes stay local.','seam'),
'reach':('Separate objects that cross both seams','Cycle through west, south, east and north twice. The current upper bound minus half the bin width gives its midpoint. A zero bit shrinks the envelope. A one bit keeps its outer face. Child envelopes can overlap, but each ID has one home. The offset clears all quadrant IDs at depth eight. The work is bounded by eight decisions.','double'),
'storage':('What changes together?','The ordinary index uses mutable references. Tracked variants use named Adapton cells. Each region cell contains local groups and links. Reading a group here observes the whole cell. A sibling membership change can signal the query.','placement'),
'gap':('Bound the distance from the probe','The set orders exact distances and breaks ties by ID so two equal gaps remain separately removable. For a shape probe, bound its furthest point using the farthest corner of its core box plus its radius. Round the offset up to keep the lower bound conservative. Axis-aligned point offsets are exact.','gap-design'),
'nodes':('Separate region and distance cells','Each augmented node has one summary slot. The writer alone uses the local ordered set. Queries read the slot, so they observe a changed minimum even when bucket membership stays fixed.','gap-design'),
'insert':('Materialize only occupied paths','The address of the containing cell is the first multiple of width encountered on the way back up. Missing ancestors are created once. Packed nodes keep the logical bucket and its box. The list walk in change costs up to the number of groups in one cell.','placement'),
'minimum':('Propagate a changed minimum','Each ranked node combines the IDs stored here with one cached minimum per child. The empty value is max_int. Refresh the parent link only if the minimum changed. Each visited level scans its local IDs and child links. The ranked layout uses one logical level per cell, so each ancestor in the path is materialized.','min-id'),
'links':('Expose the next key as a dependency','Find the predecessor and successor in the ordered set before changing it. Two logarithmic searches in a bucket of b objects give the links to update. Each insertion writes at most two links, each removal one. The first key lives in a cell named by the bucket. A successor cell is named by the preceding object ID.','bucket-design'),
'membership':('Represent occupancy without a second copy of the IDs','In the new layout one region holds at most one local bucket. An empty groups list means vacant. A single descriptor with an empty ID list means occupied. Writing the descriptor costs constant work. For all intersections, follow the head and successor cells in O(b) time for b local objects.','membership-design'),
'refresh':('Repair the path to the root','Updating the local ordered set costs O(log(b + 1)) for a bucket of b objects. At each affected level combine its minimum with one value per child, stopping when the stored pair is unchanged. None marks an empty subtree. lower_bound takes the larger of the two safe bounds.','gap-design'),
'move':('One shape write, sometimes two membership changes','The comparison layout uses List.filter to scan the old bucket on a crossing. With set_only enabled we skip both list operations. The ordered set and its links handle membership, including moves within a bucket. The caller demands results only after the move is complete. Empty branches remain available.','seam'),
'intersections':('Geometry is itself a dependency','An Object query reads its subject’s cell and skips its ID. A hypothetical Probe does neither. Test every local candidate and every intersected child. For h answers, sorting adds O(h log h) to the traversal.','queries'),
'queue':('The remaining search is a value','This persistent pairing heap holds lower bounds and exact hits. The baseline uses −1 for unresolved work. The ranked queue uses the smallest possible ID at the same distance. Meld is constant work. Removing the minimum pairs its children, which can be linear in the queue size.','nearest'),
'cursor':('Queue one candidate per opened bucket','The floor passed down the chain is a lower bound for the unread suffix. Combine it with the next key’s own gap bound. At the origin this key is exact and its ID breaks ties. Away from the origin use −1 so possible ties are checked before exact hits.','bucket-design'),
'expand':('What one demand pays for','Opening a region reads one node. In ranked mode its links already carry child minima. Finding the minimum of a local group scans its IDs without reading their shape cells. Group is the eager baseline. Candidate holds one object and Follow delays reading its successor. Away from the origin a candidate requires an exact geometry check before it can become a hit. A single first hit can require visiting every object in the worst case.','nearest'),
'stream':('A thunk for the next hit','The tail captures the query geometry, excluded ID and remaining heap. Rank names a position within this single active query. The arguments determine whether a cached body is reusable. Taking k hits makes at most k forces when enough objects exist.','nearest')}
notes['scan']=('Stop at the first unbeatable prefix','The sorted buffer holds up to k exact hits. Insertion costs up to O(k). In early-stop mode, a full buffer ending at distance zero is final because all remaining IDs are larger. The loop can still visit every object. Full Scan sets stop to false.','stop')
code=(here/'geo.ml').read_text()
code=re.sub(r'\(\* @omit \*\).*?(?=\(\* @scan)', '', code, flags=re.S)
notes['miss']=('Generate a strict miss','Each offset is strictly smaller in magnitude than the radius, so the disk crosses both axes. Reject centers inside or on the circle of radius r about the origin. Keep the radius fixed through retries. The number of draws is unbounded, with constant expected work per disk. Timing excludes generation and validation.','miss')
code=code.split('(* @end *)')[0]+('(* @miss *)'+(here/'bench.ml').read_text().split('(* @miss *)')[1])
parts=re.split(r'\(\* @(\w+) \*\)\n',code)
assert parts[1::2]==list(notes)+['end']
appendix=[]
for ident,src in zip(parts[1::2],parts[2::2]):
    if ident=='end':break
    title,desc,back=notes[ident]
    rendered=highlight(src.strip(),OcamlLexer(),HtmlFormatter(nowrap=True))
    appendix.append(f'<article id="code-{ident}"><h3>{title}</h3><div class="listing"><pre tabindex="0"><code>{rendered}</code></pre><aside>{desc}<p><a href="#{back}">Return to the design ↑</a></p></aside></div></article>')
reads={}
for line in (here/'bucket-reads.csv').read_text().splitlines():
    x,y,w,k,n=map(int,line.split(','))
    reads[x,y,w,k]=n
counts=[[[reads[x,y,w,k] for k in [1,2,3,4,8,32,128]] for w in [-3,-4]]
        for x,y in [(512,512),(513,512),(520,512),(896,896)]]
scale_rows=[]
for n in (10000,50000,100000,1000000):
    key=f'{n}-scale-ties'
    plain,tracked=(data[key][m] for m in ('plainSet','setOnly'))
    cells=''.join(f'<td>{x:,.2f}</td>' for x in (plain[0][0],tracked[0][0],plain[4],tracked[4]))
    scale_rows.append(f'<tr><th><button data-load="{key}">{n:,}</button></th>{cells}</tr>')
html=(here/'body.html').read_text().replace('SCALE_ROWS',''.join(scale_rows)).replace('LISTINGS',''.join(appendix)).replace('SCRIPT_JS',(here/'explorer.js').read_text()).replace('UPDATE_DATA',json.dumps(write_costs,separators=(',',':'))).replace('READ_COUNTS',json.dumps(counts)).replace('TRIAL_DATA',json.dumps(data,separators=(',',':'))).replace('CHECKPOINTS',json.dumps(marks))
(here.parents[1]/'reports/018/index.html').write_text(html)
