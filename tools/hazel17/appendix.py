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
           'A use of <code>a0</code> can compute <code>export-a0</code> directly. Equal spellings would collide under shadowing.' if d else
           'The syntax ID names the environment after that definition. A version holds handles, so constructing it need not read the root’s contents.',True),
          ('read','Resolve the inputs',
           ('<code>cell_at</code> constructs a handle. Only <code>get</code> records the read. An unresolved name has no producer in this model.' if d else
            '<code>H.find</code> follows the name’s hash through the preceding version. A missing name adds nothing to the context.')+
           ' Both branches collect distinct names, extend the builtins, call Hazel and extract the new entries.',True),
          ('demand','Name and demand',
           'The chunk reads <code>before</code>. Its <code>memo</code> names and forces the analysis by syntax ID. Only variable entries become exports. The local information map remains in the memoized result.',False),
          ('write','Publish bindings',
           'Write each exported entry to its own named cell. Return <code>prev</code> unchanged to satisfy the loop interface. The new type travels through the cell.' if d else
           'Each addition copies one trie path. Multiple bindings get intermediate version names. An empty pattern still needs a root for this step. The loop passes the final version onward.',True),
          ('start','Build and demand',
           ('K0 gives each definition its own chunk. The empty trie keeps the same calling convention but carries no bindings.' if d else
            '<code>k</code> sets loop granularity. <code>bucket</code> is the B exponent. Increasing it reduces depth and collects more keys in each leaf.')+
           ' <code>items</code> pairs each stable step name with its input.',True),
          ('edit','Repair one edit','Replace the input at index <code>j</code> with its original ID and a changed expression. Demanding the root lets the graph determine which other work to repeat.',False)]
    return [
      ('modules','Choose the state',
       'The unit value <code>()</code> fills the loop’s state slot. The bindings live in named cells.' if d else
       'The loop carries a version of a map from symbols to types. Both modules use the same expression and type definitions from <code>T</code>.',True),
      *([('lookup','Direct address','The backtick introduces a symbol. Applying <code>`export</code> to a key names a cell. <code>@</code> reads it and <code>?</code> wraps the type for the checker. This assumes a binding exists.',True)] if d else []),
      ('name','Enter a step','The loop provides the previous state through a pointer. Both versions derive the same key from the variable name. The example uses unique names throughout.',False),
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

def graph(lang,d,anchor):
    fum=lang=='fumola'
    left='defs(def(a0)-step)' if fum else 'defs(def-A-step)'
    right='defs(def(b0)-step)' if fum else 'defs(def-B-step)'
    check='check(b0)' if fum else 'analyze-B'
    targets=(['export(a0)' if fum else 'export-a0'] if d else
             ['ctx(a0)(/)','ctx(a0)(/0)'] if fum else ['ctx-A(/)','ctx-A(/0)'])
    p=anchor+'-graph'
    chunks=[f'<svg viewBox="0 0 800 226" role="img" aria-label="{left} writes {", ".join(targets)}. {right} demands {check}, which reads those cells.">',defs(p)]
    def label(x,y,s,code=False):
        chunks.append(f'<text x="{x}" y="{y}" text-anchor="middle" style="fill:var(--{"ink" if code else "muted"});font:{"bold 15px monospace" if code else "15px system-ui"}">{s}</text>')
    for x,s,t in [(103,left,'Producer · a0'),(521,check,'Reader · b0'),(704,right,'Step · b0')]:
        chunks.append(thunk(x,107,r=15))
        label(x,42,t)
        label(x,149,s,True)
    chunks.append(edge(p,688,107,537,107,'putForce'))
    label(613,92,'putForce')
    for i,t in enumerate(targets):
        y=107 if d else [64,168][i]
        dy=0 if d else [-5,5][i]
        chunks.extend([cell(311,y,s=13),edge(p,118,107+dy,297,y,'put'),edge(p,506,107+dy,325,y,'get')])
        label(311,y+36,t,True)
        label(205,86+dy*5,'put')
        label(415,86+dy*5,'get')
    chunks.append('</svg>')
    return ''.join(chunks)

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
        target='read' if tag=='lookup' else tag
        out.append(f'<div id="{anchor}-{tag}" class="pair {"different" if different else "shared"}"><pre><code>{code}</code></pre><div class="margin"><b>{title}</b> {note} <a href="#{prefix}-{other}-{target}">See {other} ↗</a></div></div>')
        line+=len(block.splitlines())+1
    detail=('Fumola names from the recorded first demand.' if lang=='fumola' else
            'A and B stand for the two syntax IDs. The drawing uses illustrative IDs and depth 1 for the general case.')
    out.extend(['</div>',f'<figure class="fragment"><div class="scroll">{graph(lang,d,anchor)}</div>',
                f'<figcaption>DCG {key}. {detail} The <a href="#{anchor}-write">producer writes</a> '+('one export cell' if d else 'a root and a leaf')+f'. The <a href="#{anchor}-read">reader depends on</a> '+('that cell' if d else 'both cells through projected reads')+'.</figcaption></figure></section>'])
    return ''.join(out)

def render(lang):
    return ''.join(listing(lang,d) for d in (False,True))
