"""Illustrative dependency slices for the discussion. No benchmark imports."""
from pygments import highlight
from pygments.lexers import OcamlLexer
from pygments.formatters import HtmlFormatter

def diagram(engine, after):
    fixed=engine=='Incremental'
    old=fixed or after
    new=after and not fixed
    name='outer' if after else 'local'
    stage='After deletion' if after else 'Before deletion'
    color='var(--b)' if fixed else 'var(--a)'
    status='fixed input' if fixed else 'new read' if after else 'no read'
    description=f'{engine}, {stage.lower()}. The check depends on the source'
    description+=(' and the earlier binding' if old else ' alone')
    description+=f' and returns the {name} binding.'
    def node(x,y,title,value,stroke,fill='var(--bg)'):
        return f"""<rect x="{x-90}" y="{y}" width="180" height="60" rx="8" stroke="{stroke}" stroke-width="1.8" fill="{fill}"/>
        <text x="{x}" y="{y+22}">{title}</text><text class="value" x="{x}" y="{y+44}">{value}</text>"""
    def arrow(x,c):
        return f'<path d="M{x} 134V99" stroke="{c}" stroke-width="2.5"/><path d="M{x-5} 101l5 -9 5 9Z" fill="{c}"/>'
    return f"""<svg viewBox="0 0 420 224" role="img" aria-label="{description}">
      <text class="stage" x="210" y="19">{stage}</text>
      {node(108,32,'Source','use x' if after else 'let x · use x','var(--muted)')}
      {node(312,32,'Earlier binding','outer',color if new else 'var(--muted)' if old else 'var(--line)')}
      {arrow(146,'var(--muted)')}
{arrow(274,color if new else 'var(--muted)') if old else ''}
      <text x="100" y="118">source</text><text x="332" y="118" style="fill:{color if new else 'var(--muted)'}">{status}</text>
      {node(210,134,'Check returns',name,color,'var(--tint)')}
    </svg>"""

def panel(engine,code,caption):
    src=highlight(code,OcamlLexer(),HtmlFormatter(nowrap=True))
    return f"""<figure class="binding"><h4>{engine}</h4>
    <pre><code>{src}</code></pre>
    <div class="pair">{diagram(engine,False)}{diagram(engine,True)}</div>
    <figcaption>{caption}</figcaption></figure>"""

def render():
    a=panel('Adapton','''let check () =
  match get local with
  | Some id -> id
  | None -> get outer''',
    'The thunk always reads the source. Before deletion that read supplies the answer. On the next demand the thunk runs again, reaches <code>get outer</code> and records a new dependency. Undo removes that read from the current trace.')
    b=panel('Incremental','''let checked =
  I.map2 local outer ~f:(fun here earlier ->
    match here with
    | Some id -> id
    | None -> earlier)''',
    'The client connects both inputs when it builds <code>map2</code>. Stabilization runs the function with their current values. Deletion changes which value the function returns. Both edges stay in place.')
    switch=highlight('''I.bind local ~f:(function
  | Some id -> I.const id
  | None -> outer)''',OcamlLexer(),HtmlFormatter(nowrap=True))
    return f"""<h3 id="binding">One deleted declaration · Which dependencies change?</h3>
<p>An earlier chunk defines <code>x</code>. The next chunk defines <code>x</code> again, then uses it. Delete the nearer declaration. The use now refers to the outer binding, even if the two declarations have the same type.</p>
<p>Here is the decision in isolation. <code>local</code> holds <code>Some id</code> while the nearer declaration exists and <code>None</code> after deletion. <code>outer</code> supplies the earlier identity. In the OCaml sketches the first function runs inside an Adapton thunk and reads cells. The second builds an Incremental node from incremental values. Arrows point from a computation to its dependencies. Each picture shows the graph after the answer is current.</p>
{a}{b}
<p><strong>Why might this matter?</strong> Imagine editing the outer binding while the local one still hides it. In the first picture there is no direct read of the outer value to signal. In the fixed graph a changed outer input can cause the check to run and return the same local identity. A cutoff can spare downstream work. In exchange, the fixed graph already has the connection it will need if the local declaration disappears.</p>
<p><strong>Back to the polished checker.</strong> These are explanatory sketches, separate from the timings. The <a href="#scope-code">Bespoke chunk</a> scans many slots. It reads a handle to the incoming environment in either case, then reads a particular binding cell only on the first unresolved use of that spelling. The diagrams omit the handle, other spellings, writes and the output tree. General routes lookup through a trie. The <a href="#map-code">OCaml Incremental adapter</a> gathers incoming bindings with <code>I.all</code> and maps the full scanner over that collection and the source. The tiny <code>map2</code> shows that same choice for a single spelling.</p>
<details><summary>Could Incremental also change this dependency?</summary>
<p>Yes. This alternative connects the result to the earlier binding only when the local one is absent. Incremental tracks the choice through a separate <code>bind</code> node.</p>
<pre><code>{switch}</code></pre>
<p>The scope measurement uses the fixed graph above. The polished QuickHull adapter uses <code>bind</code> where a pivot choice can replace entire subtrees.</p></details>"""
