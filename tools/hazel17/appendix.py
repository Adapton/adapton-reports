"""Generate the appendix from the same source files that readers can copy."""
from html import escape
from pathlib import Path
import re
from dcg_style import defs, thunk, cell, edge

HERE = Path(__file__).parent / 'listings'
URL = 'https://github.com/Adapton/adapton-reports/blob/main/tools/hazel17/listings/'
TITLES = {'ml': 'OCaml', 'fumola': 'Fumola'}
TOKEN = re.compile(r'"[^"]*"|[`#]?\w+|:=|->|@|\?')
KEYS = set('open module let in match with if then else type import func public thunk force assert'.split())
OPS = set('memo find add get cell cell_at make replace run check checkDef lookup slot check_step analyze_trie step analyze repair start demo'.split())

def paint(line):
    def token(m):
        word=m.group()
        kind=('str' if word.startswith('"') else 'kw' if word in KEYS else
              'op' if word in OPS or word in ('@',':=','->','?') else
              'tag' if word[0] in '`#' or word[0].isupper() else
              'num' if word.isdigit() else '')
        return f'<span class="tok-{kind}">{word}</span>' if kind else word
    return TOKEN.sub(token,escape(line,quote=False))

# Each entry annotates one source paragraph. A shared key enables a jump to
# precisely the same operation in the other implementation.
def notes(lang,d):
    if lang=='ml':
        return [
          ('modules','Shared libraries','Both branches use the same loop and Hazel checker. <code>S</code> constructs stable names. <code>H</code> is the hash trie.',False),
          ('name','Name the export' if d else 'Name a version',
           'The export namespace reuses variable symbols. Both producer and reader compute <code>export-a0</code> from the spelling. Shadowed names collide.' if d else
           'A version names the context after a syntax site. <code>ctx-A</code> survives an edit at A. The slash names its root, with no hash bits yet.',True),
          ('read','Resolve the inputs',
           ('<code>cell_at</code> constructs a handle. Only <code>get</code> records the read. An unresolved name has no producer in this model.' if d else
            '<code>H.find</code> follows the name’s hash through the preceding version. A missing name adds nothing to the context.')+
           ' Both branches collect distinct names, extend the builtins, call Hazel and extract the new entries.',True),
          ('demand','Name and demand',
           'The chunk reads <code>before</code>. Its <code>memo</code> names and forces the analysis by syntax ID. Only variable entries become exports. The local information map remains in the memoized result.',False),
          ('write','Publish bindings',
           'Write each exported entry to its own named cell. Return <code>prev</code> unchanged to satisfy the loop interface. The new type travels through the cell.' if d else
           'Each addition copies one trie path. For multiple exports, intermediate versions append the binding name to the site name. An empty pattern still needs a root for this step. The loop passes the final version onward.',True),
          ('start','Build and demand',
           ('K0 gives each definition its own chunk. The empty trie keeps the same calling convention but carries no bindings.' if d else
            '<code>k</code> sets loop granularity. <code>bucket</code> is the B exponent. Increasing it reduces depth and collects more keys in each leaf.')+
           ' <code>items</code> pairs each stable step name with its input.',True),
          ('edit','Repair one edit','<code>j</code> locates the replacement. The input carries the original syntax ID for reuse. An insertion can shift <a href="#site-identity">every later index</a>.',False)]
    return [
      ('modules','Choose the state',
       'The unit value <code>()</code> fills the loop’s state slot. The bindings live in named cells.' if d else
       'The loop carries a version of a map from symbols to types. Both modules use the same expression and type definitions from <code>T</code>.',True),
      *([('lookup','Direct address','The backtick introduces a symbol. Applying <code>`export</code> to a key names a cell. <code>@</code> reads it and <code>?</code> wraps the type for the checker. This assumes a binding exists.',True)] if d else []),
      ('name','Enter a step','The loop provides the previous state through a pointer. Both versions derive the same key from the variable name. Unique spellings stand in for site IDs here. The demos only edit literals.',False),
      ('read','Name and demand',
       ('<code>T.check</code> calls <code>lookup</code> on variable uses. It captures no environment version.' if d else
        '<code>T.checkDef</code> looks up the distinct free names with <code>H.find</code> in <code>prev</code> before calling the expression checker.')+
       ' <code>:= thunk</code> followed by <code>force</code> plays the role of OCaml’s <code>memo</code>.',True),
      ('write','Publish bindings',
       'Assign the type to <code>export(key)</code>. The loop state stays unchanged. Both examples also publish the error count in its own cell.' if d else
       'Both examples save errors separately. <code>H.add</code> returns the next version, sharing untouched branches with <code>prev</code>.',True),
      ('start','Build two steps',
       'The program and K0 loop are identical. No trie is allocated for the direct version, unlike the empty compatibility handle in Hazel.' if d else
       'Start with <code>a0 = 0</code> and <code>b0 = a0</code>. Depth 1 makes the root and leaf visible in the graph. K0 gives each definition its own step thunk.',True),
      ('same','Keep the type',
       'Demand the loop before reading the result. The replacement changes the literal but still exports Int. '+('Read the output through its named cell.' if d else 'Read the output from the returned map.'),False),
      ('edit','Change the type','Keep the same name and replace the literal with a float. The assertions require the dependent binding to become Float with zero errors. Both modules test the same outcomes.',False)]

def iterations(lang,d,tag):
    if lang=='ml':
        return {
          'name':'O(1) handle constructions per call.',
          'read':'O(1) list iterations per definition here. The fold visits 0–2 names. Each length scans the fixed builtins plus at most 3 entries. The take copies one entry.',
          'demand':'O(1) here. Reverse and filter each visit one new entry per step.',
          'write':('O(1) here. One iteration writes one export.' if d else
                   'O(1) here. Length and fold each visit one export. The trie update follows one path of depth D and processes a leaf.'),
          'start':'N initial steps. Setup also indexes all N inputs and scans chunk ranges recursively to build the tree.',
          'edit':'O(1) index access. Rebuilding a chunk visits its C inputs. Repair can reach O(N) steps in a cascade.'
        }.get(tag)
    return {
      'lookup':'O(1) cell reads per use. One use in b0.',
      'name':'O(1) state reads per step.',
      'read':('One lookup per occurrence. Here a0 has zero and b0 has one.' if d else
              'One trie lookup per distinct name. Here b0 reads two path cells at D = 1.'),
      'write':('O(1) here. Two cell writes per step.' if d else
               'One error write and one trie update. At D = 1 the update writes a leaf and a root.'),
      'start':'N initial steps, here just two.',
      'same':'O(N) iterations. Fumola rebuilds the input array even when the reader can reuse its answer.',
      'edit':'O(N) input visits again, plus demand. Both definitions run this time.'
    }.get(tag)

def graph(lang,d,anchor):
    fum=lang=='fumola'
    left='defs(def(a0)-step)' if fum else 'defs(def-A-step)'
    right='defs(def(b0)-step)' if fum else 'defs(def-B-step)'
    check='check(b0)' if fum else 'analyze-B'
    targets=(['export(a0)' if fum else 'export-a0'] if d else
             ['ctx(a0)(/)','ctx(a0)(/0)'] if fum else ['ctx-A(/)','ctx-A(/0)'])
    p=anchor+'-graph'
    chunks=[f'<svg viewBox="0 0 800 310" role="img" aria-label="{left} writes {", ".join(targets)}. {right} demands {check}, which reads those cells.">',defs(p)]
    def label(x,y,s,code=False,field=''):
        attr=f' data-value="{field}"' if field else ''
        chunks.append(f'<text{attr} x="{x}" y="{y}" text-anchor="middle" style="fill:var(--{"ink" if code else "muted"});font:{"bold 15px monospace" if code else "15px system-ui"}">{s}</text>')
    def route(key,kind,*coords):
        for signaled in (False,True):
            flag='hot' if signaled else 'cold'
            chunks.append(f'<g class="{flag}" data-edge="{key}">'+edge(p,*coords,kind,state='signaled' if signaled else None)+'</g>')
    for x,title,key in [(103,'Loop · a0','a'),(704,'Loop · b0','b')]:
        label(x,24,title)
        chunks.append(thunk(x,52,r=13))
        route(key,'force',x,66,x,154)
        label(x+37,112,'force')
    route('b','force',117,52,690,52)
    label(403,40,'force')
    for x,s,t in [(103,left,'Producer · a0'),(521,check,'Reader · b0'),(704,right,'Step · b0')]:
        chunks.append(thunk(x,170,r=15))
        label(x,214,s,True)
        label(x,237,t)
    chunks.append('<circle class="ring" cx="521" cy="170" r="20" stroke="#e6b775" stroke-width="3" fill="none"/>')
    label(103,266,'0',True,'input')
    label(521,266,'Int',True,'result')
    label(704,266,'Int',True,'output')
    # Only force is signaled on the consumer. Keep the parallel put visible.
    chunks.append(edge(p,690,162,535,162,'put'))
    route('b','force',690,178,535,178)
    label(613,147,'put')
    label(613,199,'force')
    for i,t in enumerate(targets):
        y=170 if d else [115,230][i]
        dy=0 if d else [-5,5][i]
        chunks.extend([cell(311,y,s=13),edge(p,118,170+dy,297,y,'put')])
        route('b' if d or i else 'root','get',506,170+dy,325,y)
        label(311,y+36,t,True)
        if d or i:
            label(311,y+58,'Int',True,'binding')
        label(205,150+dy*6,'put')
        label(415,150+dy*6,'get')
    chunks.append('</svg>')
    return ''.join(chunks)

def replay(lang,d,anchor,key,other):
    phases=['Initial','Edit 1','Reuse','Edit 2','Signal','Repair','Result']
    buttons=''.join(f'<button data-frame="{i}" aria-pressed="{str(i==0).lower()}">{title}</button>' for i,title in enumerate(phases))
    peer=anchor.split('-')[0]+'-'+other+'-graph'
    return f"""<figure id="{anchor}-graph" class="fragment" data-method="{'bespoke' if d else 'general'}">
    <div class="dcgbar"><strong>DCG {key} · {TITLES[lang]} · {'Bespoke' if d else 'General'}</strong><a href="#{peer}">Compare {other} ↗</a></div>
    <div class="controls replay" role="group" aria-label="Replay {key}">
    <button data-move="-1" aria-label="Previous step" disabled>←</button>{buttons}<button data-move="1" aria-label="Next step">→</button></div>
    <div class="dcgbar"><code>a0 = <span data-value="input">0</span> &nbsp; b0 = a0</code><small>Pink edges carry signals</small></div>
    <div class="scroll">{graph(lang,d,anchor)}</div>
    <div class="story" role="status" aria-atomic="true"></div>"""

def listing(lang,d):
    name='bespoke' if d else 'general'
    other='general' if d else 'bespoke'
    prefix='ocaml' if lang=='ml' else 'fumola'
    peer='fumola' if lang=='ml' else 'ocaml'
    anchor=prefix+'-'+name
    filename=name+'.'+lang
    source=(HERE/filename).read_text().strip()
    parts=source.split('\n\n')
    annotations=notes(lang,d)
    assert len(parts)==len(annotations),filename
    key='A'+str(1+2*(lang=='fumola')+d)
    out=[f'<section id="{anchor}" class="listing"><h4>{key} · {TITLES[lang]} · {name.title()}</h4>',
         f'<div class="jump"><a href="#{prefix}-{other}">{other.title()} in {TITLES[lang]}</a><a href="#{peer}-{name}">Same approach in {peer.title() if peer=="fumola" else "OCaml"}</a><a href="{URL}{filename}">{filename} ↗</a></div>',
         '<div class="codegrid">']
    line=1
    for block,(tag,title,note,different) in zip(parts,annotations):
        code='\n'.join(f'<span data-line="{line+i}">{paint(x)}</span>' for i,x in enumerate(block.splitlines()))
        cost=iterations(lang,d,tag)
        if cost:
            note+=f'<span class="cost">{cost}</span>'
        target='read' if tag=='lookup' else tag
        out.append(f'<div id="{anchor}-{tag}" class="pair {"different" if different else "shared"}"><pre><code>{code}</code></pre><div class="margin"><b>{title}</b> {note} <a href="#{prefix}-{other}-{target}">See {other} ↗</a></div></div>')
        line+=len(block.splitlines())+1
    detail=('Fumola names from the recorded first demand.' if lang=='fumola' else
            'A and B stand for the two syntax IDs. The drawing uses illustrative IDs and depth 1 for the general case.')
    out.extend(['</div>',replay(lang,d,anchor,key,other),
                f'<figcaption>DCG {key}. {detail} The <a href="#{anchor}-write">producer writes</a> '+('one export cell' if d else 'a root and a leaf')+f'. The <a href="#{anchor}-read">reader depends on</a> '+('that cell' if d else 'both cells through projected reads')+'.</figcaption></figure></section>'])
    return ''.join(out)

def render(lang):
    return ''.join(listing(lang,d) for d in (False,True))
