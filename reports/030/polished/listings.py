"""One-way export from pinned port checkouts to the human-readable appendix."""
import sys, subprocess, html
from pathlib import Path
from pygments import highlight
from pygments.lexers import OcamlLexer, RustLexer
from pygments.formatters import HtmlFormatter
ml='7bcc1088bfa0c0fdfca3dd7dee7b0adeecf154b3'
rs='0e8087b06ef1e3b7f6b0099bf02c3348fde71e1e'
out=[]
def excerpt(name,a,b,note):
    rust=name.endswith('.rs')
    lang,path,rev,lexer=('rs',sys.argv[2],rs,RustLexer()) if rust else ('ml',sys.argv[1],ml,OcamlLexer())
    filename='tools/report030/'+('src/bin/' if rust else 'polished/')+name
    if name=='hull.ml':
        rev='5798806787bed066f1ef819b3d5094ba339388c4'
        filename='tools/report030/quickhull/hull.ml'
    if name=='semantic.ml':
        lang,path,rev='reports',Path(__file__).resolve().parent,'4316da29b88f4982c7e21b694393e1c9e25efb9c'
        filename='reports/030/study/semantic.ml'
    src=subprocess.check_output(['git','-C',path,'show',rev+':'+filename],text=True)
    frag='\n'.join(src.splitlines()[a-1:b])
    code=highlight(frag,lexer,HtmlFormatter(nowrap=True))
    url=f'https://github.com/Adapton/adapton-{lang}/blob/{rev}/{filename}#L{a}-L{b}'
    out.append(f'<div class="listing"><pre><code>{code}</code></pre><aside>{note}<br><a href="{url}">{name} · {a}–{b}</a></aside></div>')
out.append('<h3>Single-name scope · General and Bespoke</h3>')
excerpt('single.ml',21,29,'A use inherits the latest binding. The sign gives the type and the magnitude gives the identity. An omitted binder exports nothing.')
excerpt('single.ml',32,40,'Both variants write the result chunk. General updates a trie and Bespoke writes a named cell.')
out.append('<h3>Eight-name scope · General and Bespoke</h3>')
excerpt('scope.ml',22,32,'Look up an incoming binding only on the first unresolved use of a spelling. The mask records local definitions.')
excerpt('scope.ml',34,43,'The mask tells Bespoke exactly which exports to publish. Unchanged spellings keep their cells.')
excerpt('scope.ml',45,63,'General batches all writes to a leaf, preserving untouched leaves and their existing readers.')
excerpt('scope.ml',66,72,'Edit the indexed source chunk, then force the loop root once. Inspection belongs to the check pass.')
excerpt('scope.ml',87,97,'The stress driver ranks candidate removals by uses beyond the defining chunk. The computation above stays fixed.')
excerpt('scope.ml',103,117,'Incremental watches each chunk and passes forward the latest binding per spelling. The observed tree retains every answer.')
excerpt('scope.rs',104,115,'Rust reads through either direct cells or trie lookup. Both feed the same scan.')
excerpt('scope.rs',359,365,'The range query retains every result chunk in a single root. The oracle traverses that root after each check.')
excerpt('scope.rs',334,346,'Salsa caches the answer and exposes an environment query so later chunks can reuse their results.')
out.append('<h3>Chunked reversal</h3>')
excerpt('reversal.ml',8,19,'Skip the missing slot while reversing a block. Swapping the two streams reverses the block order.')
excerpt('reversal.ml',54,66,'Incremental uses the same local reversal and combines the children in reverse order. An empty block disappears.')
excerpt('reversal.ml',89,98,'Each pair edits the same slot twice. The expensive traversal checks the complete answer outside timing.')
out.append('<h3>QuickHull · isolated pivots and editor demands</h3>')
excerpt('hull.ml',121,131,'The geometric plan keeps the winning pivot, runner-up and partition. Adapton isolates the omission check from this plan.')
excerpt('hull.ml',180,189,'The Incremental adapter uses the same geometric plan. A change in the winner’s presence can replace the dependent subtrees.')
excerpt('hull.ml',220,237,'All Incremental variations call the same hull function. The driver chooses what to observe and when to return the result.')
excerpt('hull.ml',239,251,'The ordinary demand returns the hull. With readback, the outer thunk forces the publisher before forcing the reader of the named cell.')
excerpt('hull.ml',285,287,'In the targeted schedule the driver substitutes the neighbor for alternate selections. The QuickHull computation stays fixed.')
out.append('<h3>Archived QuickHull replay · the reader and driver</h3>')
excerpt('semantic.ml',58,63,'The publisher stays fixed. The ordered reader waits for it and reads the latest stored list. The watch follows the value visible at the start of stabilization.')
excerpt('semantic.ml',67,72,'The caller makes a single request. In twice mode the driver performs another stabilization before it returns the observed answer.')
Path(__file__).with_name('listings.html').write_text('\n'.join(out)+'\n')
