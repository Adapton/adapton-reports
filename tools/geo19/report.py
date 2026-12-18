import json,re,textwrap
from html import escape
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
'construction':('Build the quadtree by a balanced fold','Initial setup visits all input blocks. Each leaf reads up to 64 blocks and inserts their rectangles. A merge visits 8,192 bucket slots regardless of occupancy. Joining two occupied buckets takes constant time and shares both children. A one-chunk edit rebuilds one leaf and O(log c) merges for c chunks. The search walks the joins only for buckets it opens. The materialize function flattens every bucket for validation outside the timer.'),
'edit':('Change the input','Each operation copies one or two blocks. Insert and remove change the length of the first block. Swap returns an empty spatial edit. Only Explicit maintenance receives the returned patch as input to its index update.')}
parts=re.split(r'\(\* @(\w+) \*\)\n',(here/'bench.ml').read_text())
assert parts[1::2]==list(notes)+['driver']
raw=dict(zip(parts[1::2],parts[2::2]))
driver=raw['driver']
def excerpt(start,end):
    a=driver.index(start)
    return textwrap.dedent(driver[a:driver.index(end,a)]).strip()
fum=re.split(r'  // @(\w+)\n',(here/'example.fumola').read_text())
examples={k:textwrap.dedent(v.rstrip().removesuffix('}').rstrip() if k=='demo' else v).strip()
          for k,v in zip(fum[1::2],fum[2::2])}
def paint(src):
    def token(m):
        word=m[0]
        if word.startswith('//'): css='cm'
        elif word.startswith('"') or word.isdigit(): css='s'
        elif word[0] in '#`' or word in ('Loop','A'): css='nf'
        elif word in 'let func if else switch case type public force thunk assert and or prim'.split() or word in ('@',':='): css='k'
        else: return word
        return f'<span class="{css}">{word}</span>'
    return re.sub(r'//[^\n]*|"[^"]*"|[`#]?\w+|:=|@',token,escape(src,quote=False))
def listing(code,note,peer,lang):
    src=paint(code) if lang=='OCaml' else highlight(code,OcamlLexer(),HtmlFormatter(nowrap=True))
    return f'<div class="listing"><pre tabindex="0"><code>{src}</code></pre><aside>{note}<p><a href="#{peer}">Compare {lang}</a> · <a href="#code">All listings</a></p></aside></div>'
methods=[
 ('scan','Scan',excerpt('| "scan"','| "rebuild"'),
  'The <a href="#input">input walk</a> feeds all n rectangles to the <a href="#query">answer buffer</a>. No index survives a request.',
  'The best candidate from block A seeds the scan of B. Both blocks are read on every call.'),
 ('rebuild','Rebuild',excerpt('let build ()','let traced')+'\n\n'+excerpt('| "rebuild"','| "direct"'),
  'Allocate a fresh index. Each of n calls to <a href="#spatial">add</a> prepends one entry. Compare the resulting order with <a href="#ocaml-trace">Loop</a>.',
  'Concatenate both input blocks and partition them again. The four passes in <a href="#fumola-shared">build</a> make the bucket order easy to check.'),
 ('direct','Explicit maintenance',excerpt('let apply i v','let before_query')+'\n\n'+excerpt('else if m="direct"','else ('),
  'After the initial build, the editor supplies the patch. The untracked branch calls <a href="#spatial">change</a>. No comparison of snapshots is needed.',
  'The patch here is the inserted point. Update one quadrant and run a fresh search. The example copies a small array, whereas OCaml updates links in place.'),
 ('derived','Adapton · edits',excerpt('let next = observe','before_query:='),
  'The <a href="#shadow">view</a> and <a href="#diff">ID comparison</a> produce the patch for the same writer. The final search is fresh.',
  'Two thunks stand in for the input reduction. For this front-insertion example the old block must equal the new tail. The full ID comparison also handles removals, swaps and replacements.'),
 ('reuse','Adapton · edits + query',excerpt('if m="reuse" then tracked','else if m="direct"')+'\n\n'+excerpt('(match !tracked with None -> query','elapsed:='),
  'The writer signals <a href="#reuse">bucket stamps</a>. The saved search depends on the buckets it actually opened. Inspect the <a href="#strip">query strip</a> after an edit.',
  'A cell holds each bucket directly. The first insertion changes the northeast cell, which the answer never read. The next changes the southwest cell and invalidates the answer.'),
 ('trace','Adapton · build trace',excerpt('| "trace"','| "scan"'),
  'Demand the <a href="#construction">Loop plan</a> and then search its result. The leaf and merge steps cache construction work. No query result is cached.',
  'The tasks are the left leaf, the right leaf and their merge. Only the merge reads the previous destination. It joins the right bucket before the left one, matching head insertion. OCaml shares both lists to avoid copying.')]
articles=['<p>'+' · '.join(f'<a href="#ocaml-{k}">{title}</a>' for k,title,*_ in methods)+' · <a href="#fumola-demo">Check the edits</a></p>']
for k,title,code,mlnote,fnote in methods:
    articles.append(f'<article id="ocaml-{k}"><h3>{title}</h3><h4>OCaml · measured driver</h4>'+
        listing(code,mlnote+f' <a href="#method-{k}">Technique ↑</a>',f'fumola-{k}','Fumola')+
        f'<h4 id="fumola-{k}">Fumola · example</h4>'+
        listing(examples[k],fnote+' <a href="#fumola-demo">Run both edits ↓</a>',f'ocaml-{k}','OCaml')+'</article>')
for k,title,peer,note in [
    ('shared','Fumola · geometry and search','query','The probe is (0, 0). Outside the southwest quadrant the squared distance is at least 64. A strictly better local candidate ends the search. An equal distance can still change the winning ID.'),
    ('demo','Fumola · check both insertions','editor','The distant point leaves ID 1 nearest. The origin makes ID 4 nearest. After each edit all six answers must agree. The last assertion also compares every bucket in order.')]:
    articles.append(f'<article id="fumola-{k}"><h3>{title}</h3>'+listing(examples[k],note,peer,'OCaml')+'</article>')
articles.append('<h3>OCaml · shared implementation</h3>')
for name,code in zip(parts[1::2],parts[2::2]):
    if name=='driver':break
    title,note=notes[name]
    peer={'input':'shared','shadow':'derived','diff':'derived','spatial':'direct','query':'shared','reuse':'reuse','construction':'trace','edit':'demo'}[name]
    note+=f' <a href="#fumola-{peer}">Fumola counterpart ↑</a>'
    source=highlight(code.strip(),OcamlLexer(),HtmlFormatter(nowrap=True))
    articles.append(f'<article id="{"editor" if name=="edit" else name}"><h3>{title}</h3><div class="listing"><pre tabindex="0"><code>{source}</code></pre><aside>{note}<p><a href="#techniques">Techniques ↑</a> · <a href="#explorer">Explorer ↑</a></p></aside></div></article>')
css=(here.parent/'geo18/body.html').read_text().split('<style>')[1].split('</style>')[0]
js=(here/'explorer.js').read_text().replace('TRIAL_DATA',json.dumps(data,separators=(',',':')))
html=(here/'body.html').read_text().replace('STYLE',css).replace('LISTINGS',''.join(articles)).replace('JS_CODE',js)
(here.parents[1]/'reports/019/index.html').write_text(html)
