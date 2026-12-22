"""One-way export from pinned port checkouts to the human-readable appendix."""
import sys, subprocess, html
from pathlib import Path
from pygments import highlight
from pygments.lexers import OcamlLexer, RustLexer
from pygments.formatters import HtmlFormatter
ml='7bcc1088bfa0c0fdfca3dd7dee7b0adeecf154b3'
rs='22c19dc2f966f899c62b5c03eb09ff5897b0aedd'
out=[]
def excerpt(name,a,b,note):
    rust=name.endswith('.rs')
    lang,path,rev,lexer=('rs',sys.argv[2],rs,RustLexer()) if rust else ('ml',sys.argv[1],ml,OcamlLexer())
    filename='tools/report030/'+('src/bin/' if rust else 'polished/')+name
    if name in ('matrix.ml','quad.ml','replay.ml'):
        rev='fd1a6ea505ddde31fae6cf5d6d115984b4020e6a'
        filename='tools/report030/blocks/'+name
    if name=='control.ml':
        rev='c7b10430498c541a76360009e567571951d8725b'
        name='quad.ml'
        filename='tools/report030/blocks/quad.ml'
    if name in ('demand.ml','sorts.ml'):
        rev='d68dfbc9025539b70416fc0179488b913f0c59b8'
        filename='tools/report030/demand/'+name
    if name in ('main.rs','first.rs','rank.rs'):
        rev='c0bebb13f526c65ea728abffdc7b043e873a69ff'
        filename='tools/report030/src/bin/demand/'+name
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
out.append('<h3 id="scope-code">Eight-name scope · General and Bespoke</h3>')
excerpt('scope.ml',22,32,'Look up an incoming binding only on the first unresolved use of a spelling. The mask records local definitions.')
excerpt('scope.ml',34,43,'The mask tells Bespoke exactly which exports to publish. Unchanged spellings keep their cells.')
excerpt('scope.ml',45,63,'General batches all writes to a leaf, preserving untouched leaves and their existing readers.')
excerpt('scope.ml',66,72,'Edit the indexed source chunk, then force the loop root once. Inspection belongs to the check pass.')
excerpt('scope.ml',87,97,'The stress driver ranks candidate removals by uses beyond the defining chunk. The computation above stays fixed.')
out.append('<h4 id="map-code">Wiring the OCaml scope checker</h4>')
excerpt('scope.ml',103,117,'Incremental watches each chunk and passes forward the latest binding per spelling. The observed tree retains every answer.')
excerpt('scope.rs',104,115,'Rust reads through either direct cells or trie lookup. Both feed the same scan.')
excerpt('scope.rs',407,413,'The range query retains every result chunk in a single root. The oracle traverses that root after each check.')
excerpt('scope.rs',382,394,'Salsa caches the answer and exposes an environment query so later chunks can reuse their results.')
excerpt('scope.rs',229,239,'The Rust Incremental port runs the same scanner. It passes the environment forward separately so the next chunk can stop when its incoming bindings agree.')
excerpt('scope.rs',244,253,'The driver sets one chunk and stabilizes once. The observed root retains the entire answer.')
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
out.append('<h3>Merge sort · One indexed replacement, one prefix</h3>')
excerpt('demand.ml',5,13,'Separate random streams choose the slots and replacement keys. Cuts are determined from the original symbols and keys.')
excerpt('demand.ml',19,32,'The initial demand has no edit. In check mode, sort the whole current input and extend the answer through the next original boundary.')
excerpt('sorts.ml',152,158,'First chunk · filter at the smallest cut. Only an empty run needs the second cut.')
excerpt('sorts.ml',187,193,'Fractional demand · a higher-level cut bounds the stream. Fall back to an unbounded stream if the requested rank is missing.')
excerpt('sorts.ml',201,210,'Full demand · when a boundary item moves, its old key remains a separator. Publication removes the separator.')
excerpt('demand.ml',97,106,'These cases share the patch and force driver. A direct handle selects the source leaf.')
excerpt('demand.ml',114,120,'The second OCaml line lets a newly allocated array count as unchanged if it contains the same items. The default cutoff uses identity.')
excerpt('demand.ml',128,139,'Incremental combines child arrays using maps. It observes a complete answer through the boundary, with a second graph available on demand.')
excerpt('first.rs',46,54,'The Rust first-chunk client also delays the wider pass until the first run is empty.')
excerpt('rank.rs',118,124,'The guarded Rust client counts live keys and retries in another namespace if the bound was too narrow.')
excerpt('main.rs',107,119,'Salsa caches sorted subtrees by bound. Its root chooses the prefix containing the requested rank.')
excerpt('main.rs',232,247,'The Rust Incremental adapter watches leaf inputs and maps the same merge over each fork. A second graph is built only if needed.')
out.append('<h3>Dense matrix multiplication</h3>')
excerpt('matrix.ml',21,33,'Level cuts define both dimensions of the tile tree. An A edit selects a row strip. A B edit selects a column strip.')
excerpt('matrix.ml',52,64,'Skip a missing factor during the multiply. All three clients use this loop.')
excerpt('matrix.ml',74,83,'Split at a high-level boundary. A leaf depends only on its row and column strips.')
excerpt('matrix.ml',120,134,'Each map2 combines either the corresponding strips or the results of two subtrees.')
excerpt('matrix.ml',143,152,'One omission and its restoration share the same indices. Only the checking pass inspects every entry.')
out.append('<h3>Quadtree construction</h3>')
excerpt('quad.ml',15,33,'A bucket splits when it contains enough marked points. A vacant child lets the join return the other side directly.')
excerpt('quad.ml',47,65,'The final join publishes cells as it descends. Empty quadrants have no output cell.')
excerpt('quad.ml',112,119,'The peer keeps the last two immutable operands at each path within a join. Reusing those operands avoids descending into unchanged regions.')
excerpt('control.ml',112,121,'The matched run changes the reuse test. The structural variant can accept different objects with equal contents. This is safe for these immutable operands.')
excerpt('quad.ml',143,156,'A watched omission index controls one block. The last merge produces the sparse output directly.')
excerpt('quad.ml',158,172,'All clients receive the same point IDs. Inspection compares the entire tree with a direct classification.')
excerpt('replay.ml',9,21,'Both studies use this clock. The initial demand precedes any edit. Each subsequent demand follows a single omission or restoration.')
out.append('<h3>Archived QuickHull replay · the reader and driver</h3>')
excerpt('semantic.ml',58,63,'The publisher stays fixed. The ordered reader waits for it and reads the latest stored list. The watch follows the value visible at the start of stabilization.')
excerpt('semantic.ml',67,72,'The caller makes a single request. In twice mode the driver performs another stabilization before it returns the observed answer.')
Path(__file__).with_name('listings.html').write_text('\n'.join(out)+'\n')
