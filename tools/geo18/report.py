"""Rebuild from trials.csv using Python 3 and Pygments."""
from pathlib import Path
from pygments import highlight
from pygments.lexers import OcamlLexer
from pygments.formatters import HtmlFormatter
from study import read,marks,methods
import json,re
here=Path(__file__).parent
data=read()
assert len(data)==63
data.update(read('double.csv'))
assert len(data)==75
notes={
'geometry':('One distance for three shapes','A point is a disk of radius zero. Expand the core box by r only for placement. The squared distance between cores and the sum of radii give the exact distance without rounding. Constant work.','geometry'),
'compare':('Which object comes first?','Swap the two arguments at most once. With d = r − s, the comparison is between a − b − d² and 2d√b. Check the sign before squaring. Products fit the 63-bit OCaml integers for this world.','geometry'),
'address':('A stable address','Start at 1. Each quadrant appends an x bit and a y bit as one base-four digit. A point exactly on a split goes to the high side. The list comes back deepest first. At most eight subdivisions per object.','placement'),
'seams':('Index a straddler along its other axis','A vertical crossing fixes x and lets y keep splitting. The negative ID encodes the host quadrant, axis and binary prefix. The 512 slots per namespace accommodate a leading 1 and eight more bits. In this baseline, objects crossing both axes stay local.','seam'),
'reach':('Separate objects that cross both seams','Cycle through west, south, east and north twice. The current upper bound minus half the bin width gives its midpoint. A zero bit shrinks the envelope. A one bit keeps its outer face. Child envelopes can overlap, but each ID has one home. The offset clears all quadrant IDs at depth eight. The work is bounded by eight decisions.','double'),
'storage':('What changes together?','The ordinary index uses mutable references. Tracked variants use named Adapton cells. Each region cell contains local groups and links. Reading a group here observes the whole cell. A sibling membership change can signal the query.','placement'),
'insert':('Materialize only occupied paths','The address of the containing cell is the first multiple of width encountered on the way back up. Missing ancestors are created once. Packed nodes keep the logical bucket and its box. The list walk in change costs up to the number of groups in one cell.','placement'),
'move':('One shape write, sometimes two membership changes','Only a change of logical home edits the lists. Removing an ID scans its old bucket, up to all n objects on a bad seam. The caller demands results only after the move is complete. Empty branches remain available.','seam'),
'intersections':('Geometry is itself a dependency','An Object query reads its subject’s cell and skips its ID. A hypothetical Probe does neither. Test every local candidate and every intersected child. For h answers, sorting adds O(h log h) to the traversal.','queries'),
'queue':('The remaining search is a value','This persistent pairing heap holds lower bounds and exact hits. A tied region or group comes before any hit, forcing unseen ties to be resolved. Meld is constant work. Removing the minimum pairs its children, which can be linear in the queue size.','nearest'),
'expand':('What one demand pays for','Opening a region reads one node. Opening a group reads its objects, including any that ultimately lose. Groups are unsorted. A single first hit can require visiting every object in the worst case.','nearest'),
'stream':('A thunk for the next hit','The tail captures the query geometry, excluded ID and remaining heap. Rank names a position within this single active query. The arguments determine whether a cached body is reusable. Taking k hits makes at most k forces when enough objects exist.','nearest')}
code=(here/'geo.ml').read_text()
parts=re.split(r'\(\* @(\w+) \*\)\n',code)
assert parts[1::2]==list(notes)+['end']
appendix=[]
for ident,src in zip(parts[1::2],parts[2::2]):
    if ident=='end':break
    title,desc,back=notes[ident]
    rendered=highlight(src.strip(),OcamlLexer(),HtmlFormatter(nowrap=True))
    appendix.append(f'<article id="code-{ident}"><h3>{title}</h3><div class="listing"><pre tabindex="0"><code>{rendered}</code></pre><aside>{desc}<p><a href="#{back}">Return to the design ↑</a></p></aside></div></article>')
html=(here/'body.html').read_text().replace('LISTINGS',''.join(appendix)).replace('SCRIPT_JS',(here/'explorer.js').read_text()).replace('TRIAL_DATA',json.dumps(data,separators=(',',':'))).replace('CHECKPOINTS',json.dumps(marks))
(here.parents[1]/'reports/018/index.html').write_text(html)
