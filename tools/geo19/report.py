import json,re
from pygments import highlight
from pygments.lexers import OcamlLexer
from pygments.formatters import HtmlFormatter
from study import data,here
notes={
'input':('Name blocks independently of position','A block keeps its symbol through all 32 edits. The highest level among interior boundaries determines each split. Construction scans each interval, taking O(B log B) work for a balanced tree of B blocks. This happens before timing.'),
'shadow':('Remember the view','The first reduction visits all B blocks, keeping references to immutable arrays. Later reductions can reuse cached branches. Each leaf wrapper costs constant work. Recreating it can cost us a block comparison later.'),
'diff':('Find changes by ID','Physical identity lets both passes skip a shared branch. The first pass records old entries. The second cancels unchanged IDs and applies replacements and insertions. The remaining IDs are removals. Expected work is proportional to visited nodes and compared entries with ordinary hash-table costs.'),
'spatial':('One home per rectangle','Up to six decisions locate a bucket. A direct ID lookup finds the old rectangle. Doubly linked membership makes unlinking constant time after locating the bucket. Rebuild repeats insertion for all n objects.'),
'query':('Find the requested prefix','The nearest child goes first. A region at the current cutoff distance may contain a smaller ID, so equality keeps it in play. Each candidate costs up to O(k) for k requested hits. In the worst case every rectangle is a candidate.'),
'reuse':('Track a nearest-neighbor request','The thunk reads one cell per visited bucket, including empty buckets. Its name stays fixed. Each counter is local to one bucket and changes only when the writer touches that bucket. A move within a bucket also signals its readers. The dependency check covers a whole nearest-k result. An invalidation reruns the search.'),
'construction':('Trace the ordered build','Each Loop step reads one previous tree and up to 64 input cells. It copies 8,192 bucket heads and prepends the new rectangles. Earlier lists remain shared. The reverse list of immutable input blocks records the prefix and lets equality checks detect a changed input before comparing the bucket lists. The counters count only executed steps and insertions. The initial grouping walks the fixed input tree once.'),
'edit':('Change the input','Each operation copies one or two blocks. Insert and remove change the length of the first block. Swap returns an empty spatial edit. Only Explicit maintenance receives the returned patch as input to its index update.')}
parts=re.split(r'\(\* @(\w+) \*\)\n',(here/'bench.ml').read_text())
assert parts[1::2]==list(notes)+['driver']
articles=[]
for name,code in zip(parts[1::2],parts[2::2]):
    if name=='driver':break
    title,note=notes[name]
    source=highlight(code.strip(),OcamlLexer(),HtmlFormatter(nowrap=True))
    articles.append(f'<article id="{"editor" if name=="edit" else name}"><h3>{title}</h3><div class="listing"><pre tabindex="0"><code>{source}</code></pre><aside>{note}<p><a href="#techniques">Techniques ↑</a> · <a href="#explorer">Explorer ↑</a></p></aside></div></article>')
css=(here.parent/'geo18/body.html').read_text().split('<style>')[1].split('</style>')[0]
js=(here/'explorer.js').read_text().replace('TRIAL_DATA',json.dumps(data,separators=(',',':')))
html=(here/'body.html').read_text().replace('STYLE',css).replace('LISTINGS',''.join(articles)).replace('JS_CODE',js)
(here.parents[1]/'reports/019/index.html').write_text(html)
